"""Align one continuous voiceover file to the script's sentences WITHOUT speech recognition.
Method: syllable-proportional prediction of each sentence boundary, snapped (DP) to the nearest real pause."""
import re, subprocess, numpy as np
from scipy.io import wavfile

def split_sentences(script):
    s = re.sub(r"[ \t]+", " ", script.strip())
    parts = re.split(r"(?<=[।!?\.])\s+|\n+", s)
    return [p.strip() for p in parts if p and p.strip()]

def syllables(text):
    n = 0
    t = re.sub(r"[\"'“”‘’()\[\]—–-]", " ", text)
    for w in t.split():
        if re.search(r"[\u0900-\u097F]", w):
            for i, ch in enumerate(w):
                o = ord(ch)
                if 0x0904 <= o <= 0x0914 or 0x0958 <= o <= 0x095F: n += 1
                elif 0x0915 <= o <= 0x0939:
                    if not (i + 1 < len(w) and w[i + 1] == "\u094d"): n += 1
        elif re.search(r"\d", w): n += 2 * len(re.findall(r"\d+", w))
        else: n += max(1, len(re.findall(r"[aeiouyAEIOUY]+", w)))
    return max(n, 1)

def read_mono(path):
    sr, x = wavfile.read(path); x = x.astype(np.float32) / 32768.0
    if x.ndim > 1: x = x.mean(1)
    return sr, x

def pauses(x, sr, thr_db=-40, minlen=0.15):
    fl = int(0.01 * sr); n = len(x) // fl
    db = 20 * np.log10(np.sqrt((x[:n * fl].reshape(n, fl) ** 2).mean(1)) + 1e-9); sil = db < thr_db
    idx = np.where(~sil)[0]
    if len(idx) == 0: return (0, len(x) / sr), []
    s, e = idx[0], idx[-1]; out = []; c = 0; st = 0
    for k in range(s, e + 1):
        if sil[k]:
            if c == 0: st = k
            c += 1
        else:
            if c * 0.01 >= minlen: out.append((st * 0.01, c * 0.01))
            c = 0
    return (s * 0.01, (e + 1) * 0.01), out

def align(sentences, wav_path):
    sr, x = read_mono(wav_path); (s0, e0), ps = pauses(x, sr)
    w = np.array([syllables(t) + 0.6 for t in sentences], float); cum = np.cumsum(w)[:-1] / w.sum()
    pl = sum(l for _, l in ps); speech_total = (e0 - s0) - pl
    pred = []
    for f in cum:
        st = f * speech_total; t = s0 + st
        t += sum(l for (a, l) in ps if (a - s0 - sum(l2 for (a2, l2) in ps if a2 < a)) < st)
        pred.append(t)
    N = len(sentences) - 1; mids = [a + l / 2 for a, l in ps]; M = len(ps)
    # candidate options per boundary: nearby real pauses (snap) or the syllable prediction itself (no pause found)
    opts = []
    for j in range(N):
        o = [(mids[m], (ps[m][0], ps[m][0] + ps[m][1]), abs(mids[m] - pred[j]) - 0.4 * ps[m][1]) for m in range(M) if abs(mids[m] - pred[j]) < 1.5]
        o.append((pred[j], (pred[j] - 0.1, pred[j] + 0.1), 0.9)); opts.append(o)
    INF = 1e9; cost = [[INF] * len(o) for o in opts]; back = [[-1] * len(o) for o in opts]
    for k, o in enumerate(opts[0] if N else []): cost[0][k] = o[2]
    for j in range(1, N):
        for k, o in enumerate(opts[j]):
            for kp, op in enumerate(opts[j - 1]):
                if cost[j - 1][kp] < INF and o[0] > op[0] + 0.25 and cost[j - 1][kp] + o[2] < cost[j][k]:
                    cost[j][k] = cost[j - 1][kp] + o[2]; back[j][k] = kp
    bounds = []; conf = None; snapped = 0
    if N:
        k = int(np.argmin(cost[N - 1])); path = [k]
        for j in range(N - 1, 0, -1): k = back[j][k]; path.append(k)
        path = path[::-1]; ds = []
        for j, k in enumerate(path):
            t_, span, _ = opts[j][k]; bounds.append(span)
            if k < len(opts[j]) - 1: snapped += 1; ds.append(abs(t_ - pred[j]))
        conf = float(np.mean(ds)) if ds else None
    chosen = snapped
    starts = [s0] + [b[1] for b in bounds]; ends = [b[0] for b in bounds] + [e0]
    return [{"text": t, "start": round(a, 3), "end": round(b, 3)} for t, a, b in zip(sentences, starts, ends)], {"confidence_sec": conf, "snapped": snapped, "boundaries": len(bounds), "pauses": M, "speech_span": [s0, e0]}
