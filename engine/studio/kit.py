"""Ready-made shots. Every shot is fn(tt, dur, p) -> BGR frame of size (C.H, C.W).
tt = seconds since shot start, dur = shot length, p = params dict from the director sheet.
Portrait support: backdrops are drawn on a 1536x864 canvas; p['fx'] (canvas x) sets the camera focus for 9:16."""
from .core import *

rs = np.random.RandomState(11)
_cache = {}
def cached(key, fn):
    if key not in _cache: _cache[key] = fn()
    return _cache[key]

# ------------------------------------------------------------------ backdrops
def stars(img, n, ymax):
    for _ in range(n):
        x = rs.randint(0, C.BW); y = rs.randint(0, ymax); r = rs.choice([0.9, 1.2, 1.6, 2.1], p=[.45, .3, .18, .07]); a = rs.uniform(.4, 1)
        circle(img, (x, y), r, (int(215 * a + 20), int(225 * a + 20), int(245 * a + 10)), -1)

def moon(img, cx, cy, r):
    add_glow(img, cx, cy, int(r * 9), (140, 170, 225), 0.55); circle(img, (cx, cy), r, (238, 242, 250), -1)
    for (dx, dy, rr) in ((-.3, -.2, .22), (.25, .15, .3), (-.1, .4, .15)): circle(img, (cx + dx * r, cy + dy * r), rr * r, (214, 222, 238), -1)
    circle(img, (cx, cy), r, (180, 196, 224), 2)

def sky_sea(hor, moonpos=(1150, 170, 46), nstars=170, day=False):
    img = np.zeros((C.BH, C.BW, 3), np.float32)
    if day:
        img[:hor] = grad_v(hor, C.BW, [(0, (92, 146, 204)), (0.7, (190, 214, 236)), (1, (252, 216, 164))])
        img[hor:] = grad_v(C.BH - hor, C.BW, [(0, (74, 122, 152)), (1, (26, 58, 84))]); img = img.astype(np.uint8)
        add_glow(img, 1220, 300, 430, (255, 200, 120), 0.55); circle(img, (1220, 300), 58, (255, 245, 216), -1)
        return img
    img[:hor] = grad_v(hor, C.BW, [(0, (4, 7, 24)), (0.55, (13, 25, 58)), (1, (44, 74, 124))])
    img[hor:] = grad_v(C.BH - hor, C.BW, [(0, (28, 50, 92)), (0.25, (12, 24, 54)), (1, (3, 6, 18))]); img = img.astype(np.uint8)
    stars(img, nstars, hor - 40)
    if moonpos: moon(img, *moonpos)
    def cl(o):
        for (cx, cy, rx, ry) in ((300, hor - 70, 260, 22), (760, hor - 120, 330, 26), (1250, hor - 50, 240, 18)): ell(o, (cx, cy), (rx, ry), (20, 34, 70), -1)
    ovl(img, cl, 0.55); cv2.line(img, (0, hor), (C.BW, hor), (112, 148, 200), 2, cv2.LINE_AA)
    return img

def nest_bg():
    base = cv2.GaussianBlur(sky_sea(560, (1240, 150, 40), 140), (0, 0), 5); cv2.line(base, (0, 560), (C.BW, 560), (120, 154, 205), 2, cv2.LINE_AA)
    fg = np.zeros((C.BH, C.BW, 4), np.uint8); d = lambda c: bgr(c) + (255,)
    cv2.rectangle(fg, (96, 0), (190, C.BH), d((16, 12, 12)), -1); cv2.line(fg, (190, 0), (190, C.BH), d((74, 100, 150)), 3, cv2.LINE_AA)
    for (p1, p2, t_) in (((150, 0), (700, 330), 4), ((150, 40), (1020, 400), 3), ((150, 90), (460, 640), 3), ((1500, 0), (1100, 300), 3)): cv2.line(fg, p1, p2, d((18, 14, 14)), t_, cv2.LINE_AA)
    rim = np.array([(0, 700), (500, 710), (1100, 712), (C.BW, 700), (C.BW, C.BH), (0, C.BH)], np.int32)
    cv2.fillPoly(fg, [rim], d((30, 22, 18)), cv2.LINE_AA); cv2.polylines(fg, [rim[:4]], False, d((130, 92, 56)), 4, cv2.LINE_AA)
    for x in range(60, C.BW, 120): cv2.circle(fg, (x, 752), 5, d((90, 70, 52)), -1, cv2.LINE_AA)
    fg = cv2.GaussianBlur(fg, (0, 0), 1.3)
    cv2.line(fg, (320, 0), (320, 196), d((12, 10, 10)), 3, cv2.LINE_AA); cv2.rectangle(fg, (298, 196), (342, 250), d((22, 18, 16)), 3)
    cv2.rectangle(fg, (303, 202), (337, 245), d((255, 218, 140)), -1)
    return base, fg

def room_bg():
    img = np.zeros((C.BH, C.BW, 3), np.float32); img[:] = grad_v(C.BH, C.BW, [(0, (32, 62, 72)), (1, (16, 30, 38))]); img = img.astype(np.uint8)
    for x in range(0, C.BW, 96): cv2.line(img, (x, 360), (x, C.BH), (14, 26, 34), 3)
    poly(img, [(0, 600), (C.BW, 600), (C.BW, C.BH), (0, C.BH)], (80, 54, 38), OUTC, 4)
    circle(img, (1180, 250), 120, (12, 20, 44), -1); circle(img, (1180, 250), 120, (150, 108, 52), 14); circle(img, (1150, 220), 28, (238, 242, 250), -1)
    add_glow(img, 300, 260, 520, (180, 230, 190), 0.4); return img

def desk_bg(kind="green"):
    img = np.zeros((C.BH, C.BW, 3), np.float32)
    img[:] = grad_v(C.BH, C.BW, [(0, (34, 78, 68)), (1, (22, 52, 46))] if kind == "green" else [(0, (92, 62, 40)), (1, (58, 38, 26))]); img = img.astype(np.uint8)
    for x in range(0, C.BW, 6): cv2.line(img, (x, 0), (x, C.BH), (30, 70, 62) if kind == "green" else (70, 46, 30), 1)
    poly(img, [(0, 0), (C.BW, 0), (C.BW, 54), (0, 54)], (70, 44, 30), OUTC, 3); poly(img, [(0, C.BH - 54), (C.BW, C.BH - 54), (C.BW, C.BH), (0, C.BH)], (70, 44, 30), OUTC, 3)
    if kind != "green":  # plank seams, grain and knots give the wood real surface detail
        r_ = np.random.RandomState(21)
        for x in range(0, C.BW, 128): cv2.line(img, (x, 54), (x, C.BH - 54), (30, 18, 12), 4, cv2.LINE_AA)
        for _ in range(140):
            x0 = r_.randint(0, C.BW); y0 = r_.randint(60, C.BH - 80); ln = r_.randint(60, 200); cv2.line(img, (x0, y0), (x0 + int(r_.randint(-6, 7)), y0 + ln), (52, 34, 22), 2, cv2.LINE_AA)
        for _ in range(14): cx_ = r_.randint(40, C.BW - 40); cy_ = r_.randint(90, C.BH - 90); cv2.ellipse(img, (cx_, cy_), (10, 18), 0, 0, 360, (44, 28, 18), 3, cv2.LINE_AA); cv2.ellipse(img, (cx_, cy_), (5, 10), 0, 0, 360, (34, 20, 12), 2, cv2.LINE_AA)
    add_glow(img, 250, 180, 760, (255, 196, 110), 0.55); return img

LIGHTS = {
    "night": ([((-0.85, -0.25, 0.55), (255, 170, 80), 0.55), ((0.85, -0.35, 0.45), (130, 170, 255), 0.55)], (0.66, 0.68, 0.84)),
    "day": ([((0.8, -0.5, 0.6), (255, 214, 150), 0.7), ((-0.7, -0.2, 0.5), (170, 200, 255), 0.35)], (0.82, 0.82, 0.86)),
    "room": ([((-0.7, -0.4, 0.6), (190, 240, 200), 0.6), ((0.8, -0.2, 0.5), (130, 170, 255), 0.4)], (0.6, 0.66, 0.74)),
}

def _cam(img, tt, dur, p, k0=1.05, k1=1.18, cx=None, cy=None, shake=1.2):
    u = smooth(tt / max(dur, 0.1)); fx = p.get("fx", cx if cx is not None else C.BW / 2); fy = p.get("fy", cy if cy is not None else C.BH / 2)
    return warp(img, p.get("k0", k0) + (p.get("k1", k1) - p.get("k0", k0)) * u, fx, fy, (shake * math.sin(tt * 1.3), shake * 0.8 * math.cos(tt * 1.1)))

# ------------------------------------------------------------------ shots
def shot_card(tt, dur, p):
    text = p["text"]; cps = p.get("cps") or max(6.0, len(text) / max(0.8, dur - 0.9))
    return card_frame(tt, text, cps)

def shot_title(tt, dur, p): return title_frame(tt, p["text"])

def _ship(img, t, wl_base=586):
    dy = 2.2 * math.sin(2 * math.pi * 0.35 * t); wl = wl_base + dy
    poly(img, [(400, wl - 38), (1060, wl - 38), (1136, wl - 24), (1092, wl), (424, wl), (396, wl - 20)], (10, 13, 28))
    line(img, (410, wl - 17), (1100, wl - 17), (52, 62, 92), 2)
    poly(img, [(470, wl - 66), (1000, wl - 66), (1000, wl - 38), (470, wl - 38)], (15, 19, 38)); poly(img, [(530, wl - 92), (960, wl - 92), (960, wl - 66), (530, wl - 66)], (17, 22, 42))
    for (x0, x1, yy) in ((480, 995, wl - 54), (540, 955, wl - 79)):
        for x in range(x0, x1, 14): cv2.rectangle(img, (x, int(yy)), (x + 6, int(yy) + 6), (118, 196, 255), -1)
    for x in range(420, 1090, 15): cv2.circle(img, (x, int(wl - 26)), 2, (110, 190, 250), -1)
    for fx in (610, 700, 790, 880):
        top = wl - 182; poly(img, [(fx - 25, wl - 92), (fx - 21, top), (fx + 21, top), (fx + 25, wl - 92)], (66, 50, 36)); poly(img, [(fx - 21, top), (fx + 21, top), (fx + 21, top + 15), (fx - 21, top + 15)], (8, 8, 12))
    add_glow(img, 760, wl - 44, 330, (255, 185, 95), 0.17)
    def sm(o):
        for i, fx in enumerate((610, 700, 790, 880)):
            for j in range(6):
                u = ((t * 0.13 + j / 6.0 + i * 0.17) % 1.0); circle(o, (fx - 140 * u - 5, wl - 182 - 150 * u), 14 + 52 * u, (74, 86, 122), -1)
    ovl(img, sm, 0.20); return wl

def shot_sea_ship(tt, dur, p):
    """Night sea with a lit liner silhouette. p: chip(text), pan=[x0,x1] canvas focus for portrait."""
    img = cached("seaA", lambda: sky_sea(520)).copy(); wl = _ship(img, tt)
    def waves(o):
        for i in range(30):
            y = 532 + 9 * i + 0.75 * i * i
            if y > C.BH - 4: break
            for seg in range(4):
                bx = ((i * 131 + seg * 377) % (C.BW + 400) + tt * (14 + 3.2 * i)) % (C.BW + 400) - 200; ln = 70 + 6 * i
                xs = np.linspace(bx, bx + ln, 10); ys = y + (1.0 + 0.09 * i) * np.sin(xs * 0.03 + tt * 1.4 + i)
                pline(o, list(zip(xs, ys)), (74, 112, 170) if i < 12 else (52, 84, 134), 1 + i // 12)
    ovl(img, waves, 0.55)
    pan = p.get("pan", [620, 900]) if C.portrait else [C.BW / 2, C.BW / 2]
    u = smooth(tt / max(dur, 0.1)); fx = lerp(pan[0], pan[1], u)
    out = warp(img, p.get("k0", 1.05) + 0.13 * u, fx, 430 + 40 * u, (1.5 * math.sin(tt * 1.1), 1.2 * math.sin(tt * 0.9)))
    out = finish(out, 0.25, (0.95, 1.0, 1.08))
    return chip(out, p["chip"], 0.4, tt) if p.get("chip") else out

def shot_actor(tt, dur, p):
    """A character shot. p: bg(night|day|room), coat,cap,cap_l (RGB), look(-1..1 or 'scan'), expression
    (neutral|scared|laugh|shout|shock), s (scale), name/sub (lower third), chip, hands('rub'|'down')."""
    bgk = p.get("bg", "night"); lights, amb = LIGHTS["night" if bgk == "night" else ("day" if bgk == "day" else "room")]
    if bgk == "night":
        base, fg = cached("nest", nest_bg); img = base.copy(); add_glow(img, 320, 226, 330, (255, 170, 70), 0.34 + 0.05 * math.sin(tt * 9))
    elif bgk == "day":
        img = cached("dayblur", lambda: cv2.GaussianBlur(sky_sea(560, day=True), (0, 0), 7)).copy(); fg = None
    else:
        img = cached("room", room_bg).copy(); fg = None
    s = p.get("s", 1.85); hx = p.get("x", 800); hy = p.get("y", 372) + 3.2 * math.sin(2 * math.pi * 0.55 * tt)
    ex = p.get("expression", "neutral"); look = p.get("look", 0.0)
    if look == "scan": look = 0.95 * math.sin(2 * math.pi * 0.42 * tt + 0.5)
    blink = 1 if any(abs(tt - b) < 0.07 for b in (1.1, 3.6, 5.2)) else 0
    mouth, eyes, wide, brow, flap = "flat", "dot", 0.0, 0.0, 0.0
    if ex == "laugh": mouth, eyes, flap = "laugh", "happy", 0.5 + 0.5 * math.sin(tt * 19)
    elif ex == "shout": mouth, wide, brow, flap = "laugh", 0.6, 0.7, 0.5 + 0.5 * math.sin(tt * 19)
    elif ex in ("scared", "shock"):
        r_ = smooth((tt - p.get("react", 0.3)) / 0.35); mouth = "o" if r_ > 0.5 else "flat"; wide = r_; brow = r_; look = lerp(look, 1.0, r_)
    lh, rh = (-62, 205), (62, 205)
    if p.get("hands") == "rub":
        ph = 2 * math.pi * 5.2 * tt; lh, rh = (-9 + 5 * math.sin(ph), 120 + 2 * math.cos(ph)), (9 - 5 * math.sin(ph), 120 - 2 * math.cos(ph))
    actor(img, hx, hy, s, lights, amb, look, look * 3.2, blink, brow, mouth, wide, lh, rh, True, p.get("coat", NAVY), p.get("cap", ORANGE), p.get("cap_l", ORANGE_L), eyes, flap)
    breath(img, hx + look * 8 * s, hy + 34 * s, s, tt - 0.9)
    fxx = hx if C.portrait else 760
    out = _cam(img, tt, dur, p, 1.06, 1.16, fxx, 430)
    if fg is not None: blend_rgba(out, warp(fg, p.get("k0", 1.06) * 1.07 + 0.1 * smooth(tt / dur), fxx, 430))
    out = finish(out, 0.28, (0.98, 1.0, 1.06) if bgk == "night" else (1.03, 1.0, 0.96), 0.5)
    if p.get("chip"): out = chip(out, p["chip"], 0.3, tt)
    if p.get("name"): out = lower_third(out, p["name"], p.get("sub", ""), 0.6, min(dur - 0.2, 3.6), tt)
    return out

def paper_sprite(header, lines, stamp=None, headline=None, size=(300, 400)):
    spr = Image.new("RGBA", size, (0, 0, 0, 0)); d = ImageDraw.Draw(spr); w, h = size
    d.rectangle((4, 4, w - 4, h - 4), fill=(238, 228, 204, 255), outline=(26, 22, 24, 255), width=4)
    d.text((w / 2, 36), header, font=F(BOLD, 26), fill=(40, 34, 36, 255), anchor="mm"); d.line((24, 62, w - 24, 62), fill=(40, 34, 36, 255), width=3)
    y = 112
    if headline:
        for hl in headline: d.text((w / 2, y), hl, font=F(BOLD, 40 if w > 500 else 30), fill=(30, 26, 28, 255), anchor="mm"); y += 52 if w > 500 else 40
        y += 10
    for ln in lines: d.text((w / 2, y), ln, font=F(BOLD, 20), fill=(40, 34, 36, 255), anchor="mm"); y += 34
    for j in range(4): d.line((26, y + 14 + j * 24, w - 26 - (j % 2) * 60, y + 14 + j * 24), fill=(160, 152, 138, 255), width=5)
    if stamp:
        st = Image.new("RGBA", (260, 90), (0, 0, 0, 0)); sd = ImageDraw.Draw(st); sd.rounded_rectangle((4, 4, 256, 86), 10, outline=(210, 44, 48, 255), width=7)
        sz_ = 52
        while sz_ > 14 and sd.textlength(stamp, font=F(BOLD, sz_)) > 226: sz_ -= 2
        sd.text((130, 46), stamp, font=F(BOLD, sz_), fill=(210, 44, 48, 255), anchor="mm"); spr.alpha_composite(st.rotate(12, expand=True), (w - 290, h - 130))
    return cv2.cvtColor(np.array(spr), cv2.COLOR_RGBA2BGRA)

def _paste(img, spr, cx, cy, sc, ang):
    h, w = spr.shape[:2]; M = cv2.getRotationMatrix2D((w / 2, h / 2), ang, sc); M[0, 2] += cx - w / 2; M[1, 2] += cy - h / 2
    big = cv2.warpAffine(spr, M, (C.BW, C.BH), flags=cv2.INTER_LINEAR)
    a = cv2.GaussianBlur(big[:, :, 3], (0, 0), 9); sh = np.roll(np.roll(a, 14, 0), 10, 1).astype(np.float32) / 255. * 0.45
    img[:] = (img.astype(np.float32) * (1 - sh[..., None])).astype(np.uint8); blend_rgba(img, big)

def shot_paper(tt, dur, p):
    """Prop insert on a desk. p: kind(newspaper|telegram|letter), header, headline[], lines[], stamp, circle(word index 0-based in headline), n (stack size)."""
    img = cached("desk_" + p.get("desk", "green"), lambda: desk_bg(p.get("desk", "green"))).copy()
    n = p.get("n", 1); big = p.get("kind", "newspaper") == "newspaper"
    spr = paper_sprite(p.get("header", "THE TIMES"), p.get("lines", []), p.get("stamp"), p.get("headline"), (780, 540) if big else (300, 400))
    if p.get("circle") is not None and big:
        pr = smooth((tt - 0.9) / 1.1); y = 112 + 52 * p["circle"]
        if pr > 0: cv2.ellipse(spr, (390, y), (350, 62), -3, 200, 200 + int(440 * pr), (46, 44, 220, 255), 8, cv2.LINE_AA)
    cx0, cy0 = C.BW / 2, C.BH / 2
    for k in range(n):
        tk = 0.2 + 0.45 * k; u = (tt - tk) / 0.4
        if u <= 0: continue
        e = smooth(u); off = ((k % 3) - 1) * (60 if C.portrait else 150) * (0.0 if n == 1 else 1.0)
        _paste(img, spr, cx0 + off + (k // 3) * 40, cy0 + 20 * (k % 2) - (1 - e) * 600, ((0.32 + 0.22 * e) if C.portrait else (0.62 + 0.3 * e)) if big else ((0.62 if n > 1 else 1.1) if C.portrait else 0.95), -4 + 5 * ((k * 7) % 3 - 1))
    out = _cam(img, tt, dur, p, 1.0 if C.portrait else 1.04, 1.04 if C.portrait else 1.12, C.BW / 2, C.BH / 2); out = finish(out, 0.2, (0.98, 1.02, 1.0), 0.55)
    if n > 1:
        got = sum(1 for k in range(n) if tt > 0.2 + 0.45 * k + 0.3)
        p_ = to_pil(out).convert("RGBA"); ov = Image.new("RGBA", p_.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov); f = F(BOLD, fs(38))
        label = f"{p.get('count_label', '')}  {got} / {n}"; d.rectangle((24, 24, 24 + d.textlength(label, font=f) + 50, 90), fill=(6, 10, 18, 195)); d.rectangle((24, 24, 30, 90), fill=(220, 50, 50, 255))
        d.text((54, 57), label, font=f, fill=(240, 240, 244, 255), anchor="lm"); out = from_pil(Image.alpha_composite(p_, ov))
    return out

def shot_bars(tt, dur, p):
    """Two-bar comparison. p: title, a_label,a_value,a_color, b_label,b_value,b_color, unit"""
    bg = cached("dayblur2", lambda: cv2.GaussianBlur(sky_sea(560, day=True), (0, 0), 10)) if p.get("bg", "day") == "day" else cached("nightblur", lambda: cv2.GaussianBlur(sky_sea(520), (0, 0), 8))
    out = _cam(bg.copy(), tt, dur, p, 1.0, 1.08, C.BW / 2, C.BH / 2); out = finish(out, 0.1, (1, 1, 1), 0.45)
    pl = to_pil(out).convert("RGBA"); ov = Image.new("RGBA", pl.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov); W, H = C.W, C.H
    ft = F(BOLD, fs(40)); fl = F(BOLD, fs(26)); fn = F(BOLD, fs(48)); vmax = max(p["a_value"], p["b_value"])
    d.rectangle((W * 0.04, H * 0.2, W * 0.96, H * 0.2 + 70), fill=(6, 10, 18, 205)); d.text((W * 0.07, H * 0.2 + 35), p.get("title", ""), font=ft, fill=(240, 244, 255, 255), anchor="lm")
    y0 = H * 0.42 if C.portrait else H * 0.5; gap = 150 if C.portrait else 110; bw = W * (0.58 if C.portrait else 0.55)
    d.rectangle((W * 0.04, y0 - 60, W * 0.96, y0 + gap + 80), fill=(6, 10, 18, 205))
    for i, key in enumerate(("a", "b")):
        a_ = smooth((tt - 0.4 - 0.5 * i) / 1.4); v = p[key + "_value"]; col = tuple(p.get(key + "_color", (90, 200, 120) if i == 0 else (224, 70, 64)))
        yy = y0 + i * gap; d.text((W * 0.07, yy - 22), p[key + "_label"], font=fl, fill=(235, 240, 250, 255), anchor="lm")
        d.rectangle((W * 0.07, yy, W * 0.07 + bw * v / vmax * a_, yy + 40), fill=col + (255,))
        d.text((W * 0.07 + bw * v / vmax * a_ + 14, yy + 20), f"{int(v * a_):,}{p.get('unit', '')}", font=fn, fill=(255, 255, 255, 255), anchor="lm")
    return from_pil(Image.alpha_composite(pl, ov))

def shot_gauge(tt, dur, p):
    """Dial. p: value, max(30), red_from, label (text under dial), unit"""
    img = cached("desk_green", lambda: desk_bg("green")).copy(); mx = p.get("max", 30); val = p["value"] * smooth((tt - 0.4) / max(1.0, dur * 0.6))
    if tt > dur * 0.7: val += 0.22 * math.sin(tt * 38)
    g_ = 0.76 if C.portrait else 1.0; c = (C.BW / 2, 440); r = 270 * g_; ang = lambda v: math.radians(135 + v / mx * 270)
    circle(img, c, r + 24 * g_, (84, 90, 104), -1); circle(img, c, r + 24 * g_, OUTC, 5); circle(img, c, r, (16, 20, 28), -1); circle(img, c, r, OUTC, 4)
    rf = p.get("red_from", mx * 0.73); ell(img, c, (r - 36 * g_, r - 36 * g_), (214, 52, 48), int(16 * g_), 0, 135 + rf / mx * 270, 135 + 270)
    step = max(1, mx // 30)
    for v in range(0, int(mx) + 1, int(step)):
        a = ang(v); big = (v % 5 == 0); L_ = (30 if big else 16) * g_
        line(img, (c[0] + math.cos(a) * (r - 14), c[1] + math.sin(a) * (r - 14)), (c[0] + math.cos(a) * (r - 14 - L_), c[1] + math.sin(a) * (r - 14 - L_)), (236, 236, 240), 4 if big else 2)
        if big: cv2.putText(img, str(v), (int(c[0] + math.cos(a) * (r - 74 * g_) - 14 * g_), int(c[1] + math.sin(a) * (r - 74 * g_) + 9 * g_)), cv2.FONT_HERSHEY_SIMPLEX, 0.9 * g_, (236, 236, 240), 2, cv2.LINE_AA)
    a = ang(val); tip = (c[0] + math.cos(a) * (r - 40 * g_), c[1] + math.sin(a) * (r - 40 * g_)); tail = (c[0] - math.cos(a) * 36 * g_, c[1] - math.sin(a) * 36 * g_)
    line(img, tail, tip, OUTC, 14); line(img, tail, tip, (246, 100, 56), 9); circle(img, c, 20, (96, 100, 112), -1); circle(img, c, 20, OUTC, 4)
    out = _cam(img, tt, dur, p, 1.0 if C.portrait else 1.04, 1.04 if C.portrait else 1.1, C.BW / 2, 440); out = finish(out, 0.2, (0.98, 1.02, 1.0), 0.55)
    if tt > dur * 0.55 and p.get("label"):
        a_ = smooth((tt - dur * 0.55) / 0.4); pl = to_pil(out).convert("RGBA"); ov = Image.new("RGBA", pl.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        d.rectangle((C.W * 0.2, C.H * 0.84, C.W * 0.8, C.H * 0.84 + 90), fill=(6, 10, 18, int(200 * a_))); d.text((C.W / 2, C.H * 0.84 + 45), p["label"], font=F(BOLD, fs(44)), fill=(255, 255, 255, int(255 * a_)), anchor="mm")
        out = from_pil(Image.alpha_composite(pl, ov))
    return out

def iceberg(img, bx, by, sc, glint):
    if sc <= 0.02: return
    w = 150 * sc; h = 78 * sc
    pts = [(bx - w, by), (bx - w * .62, by - h * .55), (bx - w * .28, by - h * .72), (bx - w * .05, by - h), (bx + w * .30, by - h * .62), (bx + w * .62, by - h * .70), (bx + w, by)]
    poly(img, pts, (214, 232, 250), (150, 180, 220), 2)
    poly(img, [(bx - w * .05, by - h), (bx + w * .30, by - h * .62), (bx + w * .62, by - h * .70), (bx + w, by), (bx + w * .2, by), (bx + w * .1, by - h * .5)], (150, 182, 222))
    poly(img, [(bx - w * .05, by - h), (bx - w * .28, by - h * .72), (bx - w * .62, by - h * .55), (bx - w * .35, by - h * .3)], (244, 250, 255))
    add_glow(img, bx, by - h * .4, int(130 * sc + 30), (150, 190, 255), 0.35)
    if glint > 0:
        add_glow(img, bx - w * .05, by - h, int(110 * glint + 20), (255, 255, 255), 0.9)
        for a in (0, 90):
            ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a)); line(img, (bx - w * .05 - ca * 70 * glint, by - h - sa * 70 * glint), (bx - w * .05 + ca * 70 * glint, by - h + sa * 70 * glint), (255, 255, 255), 3)

def shot_looming(tt, dur, p):
    """Something huge rises out of the dark (default: iceberg) with a glint. Rename/skin per topic by writing a custom shot."""
    img = cached("seaA", lambda: sky_sea(520)).copy(); u = smooth(tt / max(dur, 0.1))
    iceberg(img, 900, 548, (0.6 + 2.0 * u) if C.portrait else (0.8 + 3.4 * u), smooth((tt - dur * 0.5) / 0.4))
    out = warp(img, 1.02 + (0.3 if C.portrait else 0.55) * u, p.get("fx", 900) if C.portrait else 900, 470, (3 * math.sin(tt * 33) * u, 3 * math.cos(tt * 29) * u))
    return finish(out, 0.35, (0.96, 1.0, 1.1), 0.55)

def shot_bigtext(tt, dur, p):
    """Giant stat/word pop on a dark background. p: text, sub, color"""
    W, H = C.W, C.H; img = np.zeros((H, W, 3), np.uint8); img[:] = (10, 12, 20)
    add_glow(img, W // 2, H // 2, int(min(W, H) * 0.45), tuple(p.get("color", (200, 60, 60))), 0.35 * smooth(tt / 0.4))
    out = pop_text(img, p["text"], tt, 0.05, 99, 0.45, p.get("size", 230), (255, 255, 255), tuple(p.get("color", (200, 40, 40))))
    if p.get("sub") and tt > 0.5:
        pl = to_pil(out).convert("RGBA"); ov = Image.new("RGBA", pl.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov); a = int(255 * smooth((tt - 0.5) / 0.4))
        d.text((W / 2, H * 0.68), p["sub"], font=F(BOLD, fs(44)), fill=(235, 240, 250, a), anchor="mm"); out = from_pil(Image.alpha_composite(pl, ov))
    return finish(out, 0.2, (1, 1, 1), 0.5)

REGISTRY = {"card": shot_card, "title": shot_title, "sea_ship": shot_sea_ship, "actor": shot_actor, "paper": shot_paper,
            "bars": shot_bars, "gauge": shot_gauge, "looming": shot_looming, "bigtext": shot_bigtext}

# richer shots (kit2) override/extend the registry
from . import kit2
REGISTRY.update(kit2.SHOTS)
