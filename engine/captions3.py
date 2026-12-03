import json, subprocess, sys, os, numpy as np
from PIL import Image, ImageDraw, ImageFont
src, out, align = sys.argv[1], sys.argv[2], sys.argv[3]
LEAD = 0.35; W, H = 1080, 1920; BAND_Y, BAND_H = 1200, 330
A = json.load(open(align, encoding="utf-8"))["sentences"]
font = ImageFont.truetype("/usr/share/fonts/truetype/freefont/FreeSansBold.ttf", 104)
chunks = []
for s in A:
    words = s["text"].replace("।", " ").replace("?", " ").replace(",", " ").split()
    if not words: continue
    wts = [len(w) + 2 for w in words]; tot = sum(wts); t = s["start"]; dur = s["end"] - s["start"]; pos = []; acc = 0
    for w, k in zip(words, wts): pos.append((t + dur * acc / tot, t + dur * (acc + k) / tot, w)); acc += k
    for i in range(0, len(pos), 2):
        g = pos[i:i + 2]; chunks.append((g[0][0] + LEAD, g[-1][1] + LEAD, " ".join(x[2] for x in g)))
for k in range(len(chunks) - 1):
    if chunks[k + 1][0] - chunks[k][1] < 0.35: chunks[k] = (chunks[k][0], chunks[k + 1][0], chunks[k][2])
def render(text):
    im = Image.new("RGBA", (W, BAND_H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); f = font
    bb = d.textbbox((0, 0), text, font=f, stroke_width=11)
    if bb[2] - bb[0] > W - 80: f = ImageFont.truetype("/usr/share/fonts/truetype/freefont/FreeSansBold.ttf", int(104 * (W - 80) / (bb[2] - bb[0]))); bb = d.textbbox((0, 0), text, font=f, stroke_width=11)
    x = (W - (bb[2] - bb[0])) / 2 - bb[0]; y = (BAND_H - (bb[3] - bb[1])) / 2 - bb[1]
    d.text((x + 4, y + 7), text, font=f, fill=(0, 0, 0, 120), stroke_width=11, stroke_fill=(0, 0, 0, 120))
    d.text((x, y), text, font=f, fill=(255, 255, 255, 255), stroke_width=11, stroke_fill=(10, 8, 14, 255)); return im
os.makedirs("capimg", exist_ok=True); inputs = []; filt = []; last = "[0:v]"
for i, (t0, t1, tx) in enumerate(chunks):
    render(tx).save(f"capimg/c{i:03d}.png"); inputs += ["-i", f"capimg/c{i:03d}.png"]; nxt = f"[v{i}]"
    filt.append(f"{last}[{i+1}:v]overlay=0:{BAND_Y}:enable='between(t,{t0:.3f},{t1:.3f})'{nxt}"); last = nxt
cmd = ["ffmpeg", "-v", "error", "-y", "-i", src] + inputs + ["-filter_complex", ";".join(filt), "-map", last, "-map", "0:a", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", out]
subprocess.run(cmd, check=True); print("chunks", len(chunks))
