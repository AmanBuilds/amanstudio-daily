#!/usr/bin/env python3
"""amanstudio build pipeline.
  python build_video.py --script script.txt --director director.json --audio voice.mp3 --format shorts|long --out out.mp4
                        [--shots_module topic_shots.py] [--tempo 1.15] [--max_seconds N] [--check]
Steps: prepare voice -> align sentences -> place shots on the timeline -> render frames -> mix music/SFX -> mux."""
import argparse, json, os, sys, subprocess, importlib.util, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2
from studio import core, kit, align, audio
from studio.core import C

def load_module(path):
    spec = importlib.util.spec_from_file_location("topic_shots", path); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m

def whip_in(f, q):
    if q > 0:
        f = core.whip_blur(f, 4 + q * 70); M = np.float32([[1, 0, q * q * 160], [0, 1, 0]]); f = cv2.warpAffine(f, M, (C.W, C.H), borderMode=cv2.BORDER_REPLICATE)
    return f

def report(shots, starts, ends, total, a):
    """Quality gate against the reference video (see references/story_structure.md). Prints WARN lines to fix BEFORE the long render."""
    L = [e - s for s, e in zip(starts, ends)]; warns = []
    text_only = sum(l for sh, l in zip(shots, L) if sh["shot"] in ("card", "title")) / total
    cpm = len(shots) / total * 60; fast = sum(1 for l in L if l < 1.5) / len(L)
    if cpm < 17: warns.append(f"cuts/min {cpm:.1f} < 17 (reference 22-25): add shots")
    if text_only > 0.17: warns.append(f"black text-card time {text_only:.0%} > 17% (reference 11-14%): replace cards with scenes")
    closeups = sum(l for sh, l in zip(shots, L) if sh["shot"] == "zoom_into" or (sh["shot"] == "actor" and sh.get("params", {}).get("s", 1.85) >= 2.0)) / total
    if closeups > 0.2: warns.append(f"close-up time {closeups:.0%} > 20% (reference ~10%): use wider/medium shots or props")
    if max(L) < (4.5 if a.format.startswith("short") else 9): warns.append(f"longest shot {max(L):.1f}s: add one long hold before the reveal (reference holds 10-18 s)")
    if fast < 0.12: warns.append(f"only {fast:.0%} shots < 1.5 s (reference 23-38%): add a flash-cut burst")
    for sh, l in zip(shots, L):
        if sh["shot"] == "card":
            n = len(sh["params"]["text"]); need = n / 12.0 + 0.9
            if l < need - 0.01 and n / max(l - 0.9, 0.5) > 16: warns.append(f"card '{sh['params']['text'][:28]}...' needs {need:.1f}s, has {l:.1f}s: shorten text to <= {int(12 * (l - 0.9))} chars")
    print(f"PLAN: {len(shots)} shots, {cpm:.1f} cuts/min, longest {max(L):.1f}s, text-card time {text_only:.0%}, shots<1.5s {fast:.0%}")
    for w in warns: print("WARN:", w)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--script", required=True); ap.add_argument("--director", required=True); ap.add_argument("--audio", required=True)
    ap.add_argument("--format", default="long"); ap.add_argument("--out", default="out.mp4"); ap.add_argument("--shots_module")
    ap.add_argument("--tempo", type=float, default=1.15); ap.add_argument("--workdir", default="build_tmp"); ap.add_argument("--max_seconds", type=float)
    ap.add_argument("--check", action="store_true"); ap.add_argument("--max_segments", type=int); ap.add_argument("--lead", type=float, default=0.35); ap.add_argument("--tail", type=float, default=2.8)
    a = ap.parse_args(); os.makedirs(a.workdir, exist_ok=True)
    core.set_format(a.format); FPS = C.FPS
    reg = dict(kit.REGISTRY)
    if a.shots_module: reg.update(getattr(load_module(a.shots_module), "SHOTS", {}))
    D = json.load(open(a.director)); script = open(a.script, encoding="utf-8").read()
    # 1. voice
    vw = os.path.join(a.workdir, "voice.wav"); vdur = audio.prepare_voice(a.audio, vw, a.tempo)
    sents = align.split_sentences(script); timing, info = align.align(sents, vw)
    json.dump({"sentences": timing, "info": info}, open(os.path.join(a.workdir, "alignment.json"), "w"), ensure_ascii=False, indent=1)
    print(f"voice {vdur:.1f}s | sentences {len(sents)} | snapped={info['snapped']} confidence={info['confidence_sec']}")
    # 2. timeline
    shots = D["shots"]; starts = []
    for i, s in enumerate(shots):
        b = int(s.get("beat", 0)); t = 0.0 if i == 0 else a.lead + timing[min(b, len(timing) - 1)]["start"] - s.get("lead", 0.4)
        if starts and t < starts[-1] + shots[i - 1].get("min_len", 1.2): t = starts[-1] + shots[i - 1].get("min_len", 1.2)
        starts.append(t)
    total = max(a.lead + timing[-1]["end"] + a.tail, starts[-1] + 2.5)
    if a.max_seconds: total = min(total, a.max_seconds)
    ends = starts[1:] + [total]; NF = int(total * FPS)
    report(shots, starts, ends, total, a)
    json.dump([{"shot": s["shot"], "start": round(st, 2), "end": round(en, 2)} for s, st, en in zip(shots, starts, ends)], open(os.path.join(a.workdir, "timeline.json"), "w"), indent=1)
    # 3. render in resumable segments (survives sandbox restarts: re-run the same command to continue)
    SEG = 240; nseg = (NF + SEG - 1) // SEG; segs = []; budget = a.max_segments or 10 ** 9; did = 0
    for si in range(nseg):
        path = os.path.join(a.workdir, f"seg_{si:03d}.mp4"); segs.append(path); f0, f1 = si * SEG, min(NF, (si + 1) * SEG)
        if os.path.exists(path + ".ok"): continue
        if did >= budget: continue
        pr = subprocess.Popen(["ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{C.W}x{C.H}", "-r", str(FPS), "-i", "-",
                               "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", path], stdin=subprocess.PIPE)
        k = 0
        for i in range(f0, f1):
            t = i / FPS
            while k + 1 < len(starts) and t >= ends[k]: k += 1
            s_ = shots[k]; tt = t - starts[k]; dur = ends[k] - starts[k]
            f = reg[s_["shot"]](tt, dur, s_.get("params", {}))
            if s_.get("transition") == "whip": f = whip_in(f, 1 - tt * FPS / 5.0)
            pr.stdin.write(f.tobytes())
        pr.stdin.close(); pr.wait(); open(path + ".ok", "w").write("ok"); did += 1
        print(f"segment {si + 1}/{nseg} done", flush=True)
    if not all(os.path.exists(p + ".ok") for p in segs):
        print("INCOMPLETE: run the same command again to continue"); return
    lst = os.path.join(a.workdir, "segs.txt"); open(lst, "w").write("".join(f"file '{os.path.abspath(p)}'\n" for p in segs))
    sil = os.path.join(a.workdir, "silent.mp4")
    subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", sil], check=True)
    # 4. audio
    M = audio.Mixer(total); M.music(D.get("mood", "mystery")); M.ambience(D.get("ambience", []), 1.0)
    for k_, (s, st, en) in enumerate(zip(shots, starts, ends)):
        kind = s["shot"]
        if k_ > 0 and kind not in ("card",): M.sfx("whoosh", st, 0.4, 0.5)
        if k_ > 0: M.click(st, 0.3, 900); M.click(st + 0.07, 0.2, 1600); M.click(st + 0.16, 0.14, 2400)
        if kind == "paper": M.sfx("paper", st + 0.15, 0.4, 0.8); M.sfx("thud", st + 0.5, 0.4, 0.7)
        if kind in ("bigtext", "title", "stat", "grid_compare"): M.sfx("thud", st, 0.4, 0.8); M.sfx("ping", st + 0.08, 0.5, 0.7)
        if kind in ("stat", "grid_compare", "bars", "gauge"): M.sfx("ticks", st + 0.3, 1.8, 1.4)
        if kind in ("actor", "dialogue", "walk", "zoom_into"): M.sfx("ping", st + 0.05, 0.3, 0.35)
        if kind == "card":
            txt = s["params"]["text"]; cps = s["params"].get("cps") or min(16.0, max(10.0, len(txt) / max(0.8, (en - st) - 0.9))); M.typing(st + 0.3, len(txt), cps)
        if s.get("transition") == "whip": M.sfx("whoosh", st)
        for ev in s.get("sfx", []): M.sfx(ev[0], st + float(ev[1]), float(ev[2]) if len(ev) > 2 else 1.0)
    M.mix(vw, a.lead, os.path.join(a.workdir, "mix.wav"))
    subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error", "-y", "-i", sil, "-i", os.path.join(a.workdir, "mix.wav"), "-c:v", "copy",
                    "-af", "loudnorm=I=-14:TP=-3.2:LRA=7", "-c:a", "aac", "-b:a", "192k", "-shortest", a.out], check=True)
    if a.check:
        sheet = os.path.join(a.workdir, "check_sheet.jpg"); cols = 5 if not C.portrait else 8
        subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error", "-y", "-i", a.out, "-vf", f"fps=1/2.5,scale=-1:{300 if C.portrait else 144},tile={cols}x4", "-frames:v", "1", sheet], check=False)
    print("done", a.out, f"{total:.1f}s", f"{C.W}x{C.H}")

if __name__ == "__main__":
    main()
