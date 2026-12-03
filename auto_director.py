#!/usr/bin/env python3
"""tagged.txt  ->  script.txt + director.json (+ caption.txt).
Line format:  [scene:variant] एक वाक्य।      header lines:  #mood: mystery   #ambience: room, wind   #title: ...   #source: ...
Pass 1: python auto_director.py tagged.txt           (no crossfades)
Pass 2: python auto_director.py tagged.txt --timeline engine/build_tmp/timeline.json   (adds ghost crossfades)"""
import argparse, json, re, sys

MENU = {  # tag -> (shot, params)
 "fort:crane": ("fort", {"v": "crane"}), "fort:wall": ("fort", {"v": "wall"}), "fort:dig": ("fort", {"v": "dig"}),
 "stone:orbit": ("stone", {"v": "orbit"}), "stone:bands": ("stone", {"v": "bands"}), "stone:link": ("stone", {"v": "link"}),
 "stone:dark": ("stone", {"v": "dark"}), "stone:sound": ("stone", {"v": "sound"}), "stone:finale": ("stone", {"v": "finale"}),
 "savants": ("savants", {}), "savants:champollion": ("savants", {"who": "champollion"}), "savants:coptic": ("savants", {"who": "coptic"}),
 "port:load": ("port", {"v": "load"}), "port:surrender": ("port", {"v": "surrender"}),
 "museum": ("museum", {}), "museum:race": ("museum", {"v": "race"}),
 "cartouche:two": ("cartouche", {"v": "two"}), "cartouche:young": ("cartouche", {"who": "young"}),
 "office:burst": ("office", {"v": "burst"}), "office:calendar": ("office", {"v": "calendar"}), "office:faint": ("office", {"v": "faint"}),
 "street:run": ("street", {"v": "run"}), "academie": ("academie", {}),
 "valley:day": ("valley", {"time": "day", "walkers": False}), "valley:dusk": ("valley", {"time": "dusk"}),
 "valley:night": ("valley", {"time": "night", "walkers": False}), "valley:nightwalk": ("valley", {"time": "night"}),
 "dig": ("dig", {}), "door": ("door", {}), "door:peek": ("door", {"peek": True}), "stairs": ("stairs", {}),
 "chamber:goldin": ("chamber", {"v": "gold", "dir": 1}), "chamber:goldout": ("chamber", {"v": "gold", "dir": -1}),
 "chamber:mask": ("chamber", {"v": "mask"}), "chamber:treasure": ("chamber", {"v": "treasure"}), "chamber:wall": ("chamber", {"v": "wall"}),
 "camp": ("camp", {}), "press": ("press", {}), "hotel": ("hotel", {}), "hotel:close": ("hotel", {"close": True}),
 "study:doyle": ("study", {"who": "doyle"}), "study:oldcarter": ("study", {"who": "oldcarter"}), "lab": ("lab", {}),
}
TAG = re.compile(r"^\s*\[([a-z_]+)(?::([a-z_]+))?\]\s*(.+?)\s*$")

def split_sentences(script):  # identical to studio/align.py
    s = re.sub(r"[ \t]+", " ", script.strip())
    return [p.strip() for p in re.split(r"(?<=[।!?\.])\s+|\n+", s) if p and p.strip()]

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("tagged"); ap.add_argument("--script", default="script.txt")
    ap.add_argument("--director", default="director.json"); ap.add_argument("--timeline"); ap.add_argument("--caption", default="caption.txt")
    a = ap.parse_args(); mood, amb, title, srcs, items, nsent, prev = "mystery", ["room", "wind"], "", [], [], 0, "stone:orbit"
    for raw in open(a.tagged, encoding="utf-8"):
        raw = raw.replace("*", "").replace("`", "").strip()
        if raw.startswith("#"):
            k, _, v = raw[1:].partition(":"); k, v = k.strip().lower(), v.strip()
            if k == "mood": mood = v if v in ("mystery", "tension", "sad") else "mystery"
            elif k == "ambience": amb = [x.strip() for x in v.split(",") if x.strip()]
            elif k == "title": title = v
            elif k.startswith("source"): srcs.append(v)
            continue
        m = TAG.match(raw)
        if not m: continue
        key = m.group(1) + (":" + m.group(2) if m.group(2) else "")
        if key not in MENU:
            print(f"WARN: unknown tag [{key}] -> using [{prev}]", file=sys.stderr); key = prev
        prev = key; text = m.group(3); n = len(split_sentences(text))
        items.append((key, text, nsent)); nsent += n
    if len(items) < 8: sys.exit(f"ERROR: only {len(items)} tagged lines")
    words = sum(len(t.split()) for _, t, _ in items); print(f"lines={len(items)} sentences={nsent} words={words} (target ~200)")
    if not 150 <= words <= 260: print("WARN: word count far from ~200 -> video length will differ from ~77 s", file=sys.stderr)
    open(a.script, "w", encoding="utf-8").write("\n".join(t for _, t, _ in items) + "\n")
    tl = json.load(open(a.timeline)) if a.timeline else None
    if tl and len(tl) != len(items): print("WARN: timeline length differs, skipping ghosts", file=sys.stderr); tl = None
    shots = []
    for i, (key, _, beat) in enumerate(items):
        shot, params = MENU[key]; params = dict(params)
        if tl and i > 0:
            pk = items[i - 1][0]; d = round(tl[i - 1]["end"] - tl[i - 1]["start"], 2); params["ghost"] = [MENU[pk][0], dict(MENU[pk][1]), d, d]
        shots.append({"shot": shot, "beat": beat, "params": params})
    json.dump({"mood": mood, "ambience": amb, "shots": shots}, open(a.director, "w"), ensure_ascii=False, indent=1)
    cap = (title or "AmanStudio video") + "\n\nSources:\n" + "\n".join("- " + s for s in srcs)
    open(a.caption, "w", encoding="utf-8").write(cap[:1000])

if __name__ == "__main__": main()
