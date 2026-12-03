import numpy as np, cv2, math
def rgb(img): return img[..., ::-1]
def grad(h, w, stops):      # stops [(t,(r,g,b))] top->bottom, returns BGR uint8
    ts = np.array([s[0] for s in stops]); out = np.zeros((h, 1, 3), np.float32); y = np.linspace(0, 1, h)
    for c in range(3): out[:, 0, 2 - c] = np.interp(y, ts, [s[1][c] for s in stops])
    return np.repeat(out, w, 1).astype(np.uint8)
def stone(w=256, h=256, base=(120, 96, 76), seed=1, rows=6, cols=4, line=(40, 30, 30)):
    rs = np.random.RandomState(seed); im = np.zeros((h, w, 3), np.uint8); im[:] = base[::-1]
    rh = h // rows
    for r in range(rows):
        off = (r % 2) * (w // cols // 2); bw = w // cols
        for c in range(-1, cols + 1):
            x0 = c * bw + off; v = rs.randint(-14, 14); col = tuple(int(np.clip(b + v, 0, 255)) for b in base[::-1])
            cv2.rectangle(im, (x0, r * rh), (x0 + bw, (r + 1) * rh), col, -1); cv2.rectangle(im, (x0, r * rh), (x0 + bw, (r + 1) * rh), line[::-1], 2)
    n = (rs.rand(h, w, 1) * 14 - 7).astype(np.float32); return np.clip(im.astype(np.float32) + n, 0, 255).astype(np.uint8)
def hiero(w=512, h=256, base=(200, 150, 80), ink=(60, 36, 24), seed=2, bands=3):
    rs = np.random.RandomState(seed); im = np.zeros((h, w, 3), np.uint8); im[:] = base[::-1]; bh = h // bands
    for b in range(bands):
        cv2.line(im, (0, (b + 1) * bh - 4), (w, (b + 1) * bh - 4), (60, 90, 190), 6)
        for x in range(10, w - 10, 28):
            y = b * bh + bh // 2; k = rs.randint(0, 5)
            if k == 0: cv2.circle(im, (x, y), 9, ink[::-1], 2)
            elif k == 1: cv2.line(im, (x, y - 14), (x, y + 14), ink[::-1], 3); cv2.line(im, (x, y), (x + 14, y), ink[::-1], 3)
            elif k == 2: cv2.fillConvexPoly(im, np.array([(x - 9, y + 12), (x, y - 14), (x + 9, y + 12)]), ink[::-1])
            elif k == 3: cv2.ellipse(im, (x, y), (12, 7), 0, 0, 360, ink[::-1], 2)
            else: cv2.rectangle(im, (x - 8, y - 10), (x + 8, y + 10), ink[::-1], 2)
    return im
def figures_wall(w=512, h=512, seed=3):
    rs = np.random.RandomState(seed); im = np.zeros((h, w, 3), np.uint8); im[:] = (84, 128, 190)
    cols = [(70, 110, 200), (190, 60, 50), (40, 140, 90), (30, 26, 28), (230, 190, 80)]
    for r in range(4):
        y0 = r * (h // 4); cv2.line(im, (0, y0 + h // 4 - 3), (w, y0 + h // 4 - 3), (40, 60, 130), 5); x = 20
        while x < w - 50:
            if rs.rand() < 0.55:
                c = cols[rs.randint(0, 5)]; cv2.circle(im, (x, y0 + 26), 13, (150, 120, 190)[::-1], -1); cv2.circle(im, (x, y0 + 26), 13, (30, 26, 40), 2)
                cv2.fillConvexPoly(im, np.array([(x - 13, y0 + 40), (x + 13, y0 + 40), (x + 8, y0 + 105), (x - 8, y0 + 105)]), c[::-1]); cv2.line(im, (x + 10, y0 + 56), (x + 40, y0 + 46), (30, 26, 40), 4); x += 80
            else:
                for k in range(3): cv2.rectangle(im, (x + k * 22, y0 + 40), (x + k * 22 + 14, y0 + 80), (50, 36, 30), 2)
                x += 80
    return im
def windows(w=256, h=512, wall=(40, 44, 90), seed=4, lit=0.35, litcol=(255, 196, 110), cols=4, rows=8, dark=(16, 18, 40)):
    rs = np.random.RandomState(seed); im = np.zeros((h, w, 3), np.uint8); im[:] = wall[::-1]
    cw = w // cols; rh = h // rows
    for r in range(rows):
        for c in range(cols):
            x0 = c * cw + cw // 5; y0 = r * rh + rh // 5; on = rs.rand() < lit
            cv2.rectangle(im, (x0, y0), (x0 + cw * 3 // 5, y0 + rh * 3 // 5), (litcol if on else dark)[::-1], -1); cv2.rectangle(im, (x0, y0), (x0 + cw * 3 // 5, y0 + rh * 3 // 5), (20, 14, 26), 2)
    return im
def noise(w, h, base, amp=10, seed=0):
    rs = np.random.RandomState(seed); im = np.zeros((h, w, 3), np.float32); im[:] = base[::-1]; im += rs.rand(h, w, 1) * amp * 2 - amp
    return np.clip(im, 0, 255).astype(np.uint8)
def sand(w=512, h=512, a=(226, 180, 120), b=(196, 148, 96), seed=1):
    rs = np.random.RandomState(seed); g = cv2.resize(rs.rand(12, 12).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)[..., None]
    im = np.array(a[::-1], np.float32) * (1 - g) + np.array(b[::-1], np.float32) * g; im += rs.rand(h, w, 1) * 12 - 6; return np.clip(im, 0, 255).astype(np.uint8)
def tiles(w=256, h=256, a=(120, 90, 64), b=(100, 72, 52), n=4, grout=(30, 22, 24)):
    im = np.zeros((h, w, 3), np.uint8); s = w // n
    for i in range(n):
        for j in range(n): cv2.rectangle(im, (i * s, j * s), ((i + 1) * s, (j + 1) * s), (a if (i + j) % 2 == 0 else b)[::-1], -1); cv2.rectangle(im, (i * s, j * s), ((i + 1) * s, (j + 1) * s), grout[::-1], 2)
    return im
def planks(w=256, h=256, a=(110, 74, 48), n=6, seed=2):
    rs = np.random.RandomState(seed); im = np.zeros((h, w, 3), np.uint8); s = h // n
    for i in range(n):
        v = rs.randint(-14, 14); c = tuple(int(np.clip(x + v, 0, 255)) for x in a); cv2.rectangle(im, (0, i * s), (w, (i + 1) * s), c[::-1], -1); cv2.line(im, (0, i * s), (w, i * s), (30, 20, 20), 2)
        cv2.line(im, (int(rs.rand() * w), i * s), (int(rs.rand() * w), (i + 1) * s), (30, 20, 20), 2)
    return im
def books(w=256, h=256, seed=5):
    rs = np.random.RandomState(seed); im = np.zeros((h, w, 3), np.uint8); im[:] = (40, 26, 22); rows = 5; rh = h // rows
    for r in range(rows):
        x = 4
        while x < w - 6:
            bw = 8 + rs.randint(0, 12); bh = rh - 10 - rs.randint(0, 14); c = [(150, 50, 44), (50, 90, 130), (190, 150, 70), (60, 110, 80), (120, 70, 120)][rs.randint(0, 5)]
            cv2.rectangle(im, (x, (r + 1) * rh - 4 - bh), (x + bw, (r + 1) * rh - 4), c[::-1], -1); cv2.rectangle(im, (x, (r + 1) * rh - 4 - bh), (x + bw, (r + 1) * rh - 4), (20, 14, 14), 1); x += bw + 1
        cv2.line(im, (0, (r + 1) * rh - 3), (w, (r + 1) * rh - 3), (70, 46, 32), 4)
    return im
def bake(tex, lights):     # lights: [(u,v,radius_frac,(r,g,b),k)] in 0..1 coords of the texture (v from top)
    h, w = tex.shape[:2]; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); out = tex.astype(np.float32)
    for (u, v, r, col, k) in lights:
        d = np.sqrt(((xx / w - u)) ** 2 + ((yy / h - v) * h / w) ** 2) / r; f = np.clip(1 - d, 0, 1) ** 2 * k
        out += f[..., None] * np.array(col[::-1], np.float32)
    return np.clip(out, 0, 255).astype(np.uint8)

def strata(w=256, h=256, base=(190, 140, 100), seed=3):
    rs = np.random.RandomState(seed); im = np.zeros((h, w, 3), np.uint8); y = 0
    while y < h:
        bh = 6 + rs.randint(0, 22); v = rs.randint(-26, 26); c = tuple(int(np.clip(b + v, 0, 255)) for b in base)
        cv2.rectangle(im, (0, y), (w, y + bh), c[::-1], -1); y += bh
    n = cv2.GaussianBlur(rs.rand(h, w).astype(np.float32), (0, 0), 3)[..., None] * 40 - 20; return np.clip(im.astype(np.float32) + n, 0, 255).astype(np.uint8)

def rug(w=256, h=256, base=(120, 34, 40), gold=(226, 178, 70), seed=1):
    im = np.zeros((h, w, 3), np.uint8); im[:] = base[::-1]; n = 4
    for i in range(n):
        for j in range(n):
            cx, cy = int((i + .5) * w // n), int((j + .5) * h // n); r = w // n // 2 - 4
            pts = np.array([(cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy)], np.int32); cv2.polylines(im, [pts], True, gold[::-1], 3); cv2.circle(im, (cx, cy), 4, gold[::-1], -1)
    cv2.rectangle(im, (2, 2), (w - 3, h - 3), gold[::-1], 4); return im
def wallpaper(w=256, h=256, base=(226, 214, 190), line=(190, 170, 140)):
    im = np.zeros((h, w, 3), np.uint8); im[:] = base[::-1]
    for x in range(0, w, 32): cv2.line(im, (x, 0), (x, h), line[::-1], 2)
    for y in range(8, h, 48):
        for x in range(16, w, 32): cv2.circle(im, (x, y), 4, line[::-1], -1)
    return im
def crate(w=128, h=128, base=(176, 128, 80)):
    im = np.zeros((h, w, 3), np.uint8); im[:] = base[::-1]; cv2.rectangle(im, (3, 3), (w - 4, h - 4), (60, 40, 28), 4); cv2.line(im, (3, 3), (w - 4, h - 4), (70, 46, 30), 4); cv2.line(im, (w - 4, 3), (3, h - 4), (70, 46, 30), 4)
    n = np.random.RandomState(2).rand(h, w, 1) * 20 - 10; return np.clip(im.astype(np.float32) + n, 0, 255).astype(np.uint8)


from PIL import Image as _I, ImageDraw as _D, ImageFont as _F
def rosetta(w=1024, h=768, seed=3):
    rs = np.random.RandomState(seed); base = np.zeros((h, w, 3), np.float32); base[:] = (78, 74, 80)
    n = cv2.GaussianBlur(rs.rand(h // 4, w // 4).astype(np.float32), (0, 0), 2); n = cv2.resize(n, (w, h)); base += (n[..., None] - .5) * 60
    v = cv2.GaussianBlur(rs.rand(h // 16, w // 16).astype(np.float32), (0, 0), 1.2); v = cv2.resize(v, (w, h)); base[..., 2] += np.clip(v - .55, 0, 1)[...] * 160; base[..., 0] += np.clip(v - .55, 0, 1) * 40
    im = np.clip(base, 0, 255).astype(np.uint8); pil = _I.fromarray(im[..., ::-1]); d = _D.Draw(pil)
    ink = (30, 28, 34); f = _F.truetype("/usr/share/fonts/truetype/freefont/FreeSerifBold.ttf", 34)
    glyph = ["O", "|", "~", "A", "D", "Q", "I", "=", "#", "V"]
    # band 1 hieroglyph rows
    for r in range(4):
        y = 34 + r * 54; cv2.line(im, (30, y + 44), (w - 30, y + 44), (50, 48, 54), 2)
        x = 40
        while x < w - 70:
            k = rs.randint(0, 5); c = (x + 14, y + 20)
            if k == 0: cv2.circle(im, c, 14, ink, 3)
            elif k == 1: cv2.line(im, (c[0], y), (c[0], y + 42), ink, 4); cv2.line(im, (c[0], y + 20), (c[0] + 18, y + 20), ink, 4)
            elif k == 2: cv2.fillConvexPoly(im, np.array([(c[0] - 12, y + 40), (c[0], y + 2), (c[0] + 12, y + 40)], np.int32), ink)
            elif k == 3: cv2.ellipse(im, c, (16, 9), 0, 0, 360, ink, 3)
            else: cv2.rectangle(im, (c[0] - 11, y + 4), (c[0] + 11, y + 38), ink, 3)
            x += 46
    cv2.line(im, (20, 262), (w - 20, 262), (40, 38, 46), 4)
    # band 2 demotic squiggles
    for r in range(6):
        y = 282 + r * 36; x = 40
        while x < w - 70:
            pts = np.array([(x + i * 6, y + int(8 * math.sin(i * 1.7 + rs.rand() * 3))) for i in range(rs.randint(3, 7))], np.int32); cv2.polylines(im, [pts], False, ink, 3, cv2.LINE_AA); x += 14 + len(pts) * 6 + rs.randint(4, 12)
    cv2.line(im, (20, 514), (w - 20, 514), (40, 38, 46), 4)
    pil = _I.fromarray(im[..., ::-1]); d = _D.Draw(pil); gr = "ΑΒΓΔΕΖΗΘΙΚΛΜΝΞΟΠΡΣΤΥΦΧΨΩ"
    for r in range(6):
        line = " ".join("".join(gr[rs.randint(0, len(gr))] for _ in range(rs.randint(3, 8))) for _ in range(6)); d.text((34, 524 + r * 38), line[:44], font=f, fill=(34, 30, 38))
    out = np.array(pil)[..., ::-1].copy()
    for _ in range(40): cv2.line(out, (rs.randint(0, w), rs.randint(0, h)), (rs.randint(0, w), rs.randint(0, h)), (60, 58, 64), 1)
    return out
def cartouche(w=512, h=320, name="P", bg=(232, 220, 184)):
    im = np.zeros((h, w, 3), np.uint8); im[:] = bg[::-1]; ink = (36, 30, 40)
    cv2.rectangle(im, (6, 6), (w - 7, h - 7), (140, 110, 70), 4); cv2.ellipse(im, (w // 2, h // 2), (w // 2 - 36, h // 2 - 36), 0, 0, 360, ink, 8, cv2.LINE_AA); cv2.line(im, (w - 54, 40), (w - 54, h - 40), ink, 8)
    rs = np.random.RandomState(len(name) * 7)
    for i in range(5 if name == "P" else 6):
        x = 70 + i * 66; y = h // 2; k = (i * 2 + len(name)) % 5
        if k == 0: cv2.circle(im, (x, y), 24, ink, 5)
        elif k == 1: cv2.line(im, (x, y - 40), (x, y + 40), ink, 7); cv2.line(im, (x, y), (x + 26, y), ink, 7)
        elif k == 2: cv2.fillConvexPoly(im, np.array([(x - 20, y + 40), (x, y - 40), (x + 20, y + 40)], np.int32), ink)
        elif k == 3: cv2.ellipse(im, (x, y), (26, 14), 0, 0, 360, ink, 5)
        else: cv2.rectangle(im, (x - 18, y - 30), (x + 18, y + 30), ink, 5)
    return im
def calendar(txt1="SEPTEMBER", txt2="14", txt3="1822"):
    im = np.zeros((512, 384, 3), np.uint8); im[:] = (214, 232, 240); cv2.rectangle(im, (0, 0), (383, 120), (190, 50, 50), -1); cv2.rectangle(im, (2, 2), (381, 509), (50, 50, 60), 5)
    pil = _I.fromarray(im[..., ::-1]); d = _D.Draw(pil); fb = _F.truetype("/usr/share/fonts/truetype/freefont/FreeSansBold.ttf", 54); fh = _F.truetype("/usr/share/fonts/truetype/freefont/FreeSansBold.ttf", 230); ft = _F.truetype("/usr/share/fonts/truetype/freefont/FreeSansBold.ttf", 60)
    d.text((192, 60), txt1, font=fb, fill=(255, 255, 255), anchor="mm"); d.text((192, 280), txt2, font=fh, fill=(40, 30, 40), anchor="mm"); d.text((192, 440), txt3, font=ft, fill=(60, 50, 60), anchor="mm")
    return np.array(pil)[..., ::-1].copy()
def flag(w=256, h=160):
    im = np.zeros((h, w, 3), np.uint8); im[:, :w // 3] = (160, 70, 20); im[:, w // 3:2 * w // 3] = (240, 240, 240); im[:, 2 * w // 3:] = (50, 40, 210); return im
def coptic(w=512, h=384):
    im = np.zeros((h, w, 3), np.uint8); im[:] = (170, 210, 226); cv2.rectangle(im, (4, 4), (w - 5, h - 5), (50, 80, 110), 5)
    pil = _I.fromarray(im[..., ::-1]); d = _D.Draw(pil); f = _F.truetype("/usr/share/fonts/truetype/freefont/FreeSerifBold.ttf", 44); gr = "ⲀⲂⲄⲆⲈⲊⲌⲎⲒⲔⲖⲘⲚⲜⲞⲠⲢⲤⲦⲨⲪⲬⲮⲰ"; rs = np.random.RandomState(4)
    for r in range(7): d.text((24, 22 + r * 50), "".join(gr[rs.randint(0, len(gr))] + " " for _ in range(14)), font=f, fill=(50, 34, 28))
    return np.array(pil)[..., ::-1].copy()
