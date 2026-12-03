"""kit2 - richer shots (added after comparing against the reference video):
cast presets, detailed rooms (bar/office/diner), dialogue, walk, stat (calendar/ledger/count), grid_compare (people vs seats),
zoom_into (phone -> polaroid close-up), non-black bigtext, reference-speed text cards."""
from .core import *
from . import kit

_c = {}
def cached(k, fn):
    if k not in _c: _c[k] = fn()
    return _c[k]

# ------------------------------------------------------------------ cast
CAST = {
    "captain":  dict(coat=(70, 60, 80), hat="none", hair="short", hair_col=(150, 150, 160), stache=True, skin=(236, 190, 141)),
    "boss":     dict(coat=(40, 44, 60), hat="none", hair="short", hair_col=(40, 30, 28), glasses="rect", skin=(236, 190, 141)),
    "analyst":  dict(coat=(60, 100, 120), hat="none", hair="curly", hair_col=(30, 24, 22), glasses="round", skin=(142, 98, 66)),
    "reporter": dict(coat=(150, 60, 70), hat="none", hair="long", hair_col=(110, 60, 30), skin=(198, 140, 96)),
    "elder":    dict(coat=(90, 80, 70), hat="none", hair="bald", beard=True, glasses="round", skin=(236, 190, 141)),
    "worker":   dict(coat=(90, 110, 60), hat="beanie", cap=(60, 90, 120), cap_l=(90, 120, 150), stache=True, skin=(198, 140, 96)),
    "scholar":  dict(coat=(70, 70, 110), hat="none", hair="bun", hair_col=(150, 150, 160), glasses="shades", skin=(250, 214, 176)),
    "kid":      dict(coat=(220, 140, 50), hat="beanie", cap=(220, 70, 60), cap_l=(240, 120, 100), skin=(110, 76, 52)),
}
def char(name, **over):
    d = dict(CAST[name]); d.update(over); return d

# ------------------------------------------------------------------ rooms (detailed backdrops)
def bar_bg():
    img = np.zeros((C.BH, C.BW, 3), np.float32); img[:] = grad_v(C.BH, C.BW, [(0, (52, 30, 24)), (1, (22, 12, 10))]); img = img.astype(np.uint8)
    add_glow(img, 768, 210, 900, (255, 150, 50), 0.35)
    rs_ = np.random.RandomState(4); pal = [(130, 70, 30), (40, 110, 70), (190, 50, 50), (230, 200, 100), (70, 100, 170), (200, 120, 40)]
    for row, y in enumerate((150, 262, 374)):
        poly(img, [(80, y + 8), (C.BW - 80, y + 8), (C.BW - 80, y + 22), (80, y + 22)], (110, 70, 40), OUTC, 3)
        add_glow(img, 768, y - 20, 700, (255, 170, 60), 0.12)
        x = 110
        while x < C.BW - 110:
            h = int(rs_.randint(52, 84)); w = int(rs_.randint(18, 26)); col = pal[int(rs_.randint(0, len(pal)))]
            poly(img, [(x, y + 8), (x + w, y + 8), (x + w, y + 8 - h * 0.62), (x + w * 0.62, y + 8 - h * 0.78), (x + w * 0.62, y + 8 - h), (x + w * 0.38, y + 8 - h), (x + w * 0.38, y + 8 - h * 0.78), (x, y + 8 - h * 0.62)], col, OUTC, 2)
            line(img, (x + 4, y + 8 - h * 0.5), (x + 4, y + 8 - h * 0.15), (255, 240, 210), 2); x += w + int(rs_.randint(6, 18))
    poly(img, [(0, 560), (C.BW, 560), (C.BW, C.BH), (0, C.BH)], (84, 50, 32), OUTC, 4); poly(img, [(0, 560), (C.BW, 560), (C.BW, 600), (0, 600)], (130, 84, 52), OUTC, 3)
    for x in (420, 768, 1116):
        line(img, (x, 0), (x, 470), (20, 14, 12), 3); poly(img, [(x - 70, 520), (x + 70, 520), (x + 34, 470), (x - 34, 470)], (240, 180, 70), OUTC, 3)
        add_glow(img, x, 540, 240, (255, 200, 110), 0.6)
    return img

def office_bg():
    img = np.zeros((C.BH, C.BW, 3), np.float32); img[:] = grad_v(C.BH, C.BW, [(0, (196, 204, 214)), (1, (150, 160, 176))]); img = img.astype(np.uint8)
    poly(img, [(900, 80), (1440, 80), (1440, 520), (900, 520)], (30, 44, 86), OUTC, 6); rs_ = np.random.RandomState(8)
    for bx in range(910, 1430, 52):
        h = int(rs_.randint(80, 330)); poly(img, [(bx, 520), (bx + 46, 520), (bx + 46, 520 - h), (bx, 520 - h)], (20, 28, 56), None)
        for wy in range(520 - h + 12, 510, 26):
            if rs_.rand() > 0.45: cv2.rectangle(img, (bx + 8, wy), (bx + 16, wy + 12), (250, 214, 120), -1); cv2.rectangle(img, (bx + 28, wy), (bx + 36, wy + 12), (250, 214, 120), -1)
    line(img, (1170, 80), (1170, 520), (150, 150, 160), 8)
    poly(img, [(110, 120), (620, 120), (620, 440), (110, 440)], (246, 246, 248), (110, 110, 120), 8)
    for (x0, y0, x1, y1, c) in ((150, 190, 380, 190, (200, 50, 50)), (150, 250, 520, 250, (40, 80, 170)), (150, 310, 440, 310, (40, 140, 80)), (170, 370, 330, 370, (30, 30, 30))): line(img, (x0, y0), (x1, y1), c, 6)
    circle(img, (770, 170), 60, (250, 250, 252), -1); circle(img, (770, 170), 60, OUTC, 5); line(img, (770, 170), (770, 130), OUTC, 5); line(img, (770, 170), (800, 180), OUTC, 5)
    for (x, y, w, h) in ((700, 300, 120, 150),):
        poly(img, [(x, y), (x + w, y), (x + w, y + h), (x, y + h)], (236, 220, 180), OUTC, 5); poly(img, [(x + 14, y + 14), (x + w - 14, y + h - 14), (x + 14, y + h - 14)], (70, 120, 170), None)
    poly(img, [(0, 650), (C.BW, 650), (C.BW, C.BH), (0, C.BH)], (140, 104, 78), OUTC, 4)
    for k in range(7): ell(img, (60 + k * 6, 640 - k * 34), (46 - k * 4, 18), (60, 150, 80), -1)
    poly(img, [(40, 640), (130, 640), (120, 700), (50, 700)], (170, 90, 60), OUTC, 3)
    add_glow(img, 400, 300, 700, (255, 244, 220), 0.25); return img

def diner_bg():
    img = np.zeros((C.BH, C.BW, 3), np.float32); img[:] = grad_v(C.BH, C.BW, [(0, (210, 120, 60)), (1, (140, 76, 40))]); img = img.astype(np.uint8)
    poly(img, [(60, 160), (700, 160), (700, 480), (60, 480)], (20, 30, 60), (110, 80, 50), 8); rs_ = np.random.RandomState(9)
    for k in range(20): line(img, (80 + k * 31, 170 + (k * 17) % 60), (70 + k * 31, 230 + (k * 17) % 60), (120, 150, 210), 2)
    for k in range(14):
        a = k / 14.0
        for r in range(8):
            y0 = 560 + r * 38 + r * r * 2; y1 = 560 + (r + 1) * 38 + (r + 1) ** 2 * 2
            if (k + r) % 2 == 0: poly(img, [(-200 + k * 160 - a * 40, y0), (-40 + k * 160 - a * 40, y0), (-40 + k * 160 - a * 40, y1), (-200 + k * 160 - a * 40, y1)], (240, 232, 214), None)
            else: poly(img, [(-200 + k * 160 - a * 40, y0), (-40 + k * 160 - a * 40, y0), (-40 + k * 160 - a * 40, y1), (-200 + k * 160 - a * 40, y1)], (110, 44, 40), None)
    pil = Image.fromarray(img[:, :, ::-1]); d = ImageDraw.Draw(pil)
    for off, col in ((6, (255, 80, 160)), (0, (255, 190, 230))): d.text((1100, 190 + off // 2), "DINER", font=F(BOLD, 96), fill=col, anchor="mm")
    d.rectangle((780, 260, 1420, 276), fill=(80, 220, 240)); img = np.array(pil)[:, :, ::-1].copy()
    add_glow(img, 1100, 200, 420, (255, 100, 190), 0.5)
    for x in (420, 1000):
        line(img, (x, 0), (x, 150), OUTC, 3); poly(img, [(x - 56, 210), (x + 56, 210), (x + 28, 150), (x - 28, 150)], (255, 200, 90), OUTC, 3); add_glow(img, x, 230, 200, (255, 210, 120), 0.5)
    circle(img, (780, 100), 46, (250, 250, 244), -1); circle(img, (780, 100), 46, OUTC, 4); line(img, (780, 100), (780, 68), OUTC, 4); line(img, (780, 100), (806, 112), OUTC, 4)
    return img

ROOMS = {"bar": bar_bg, "office": office_bg, "diner": diner_bg}
def room(name): return cached("room_" + name, ROOMS[name]).copy()
ROOM_LIGHT = {"bar": "night", "office": "day", "diner": "day"}

# ------------------------------------------------------------------ dialogue
def shot_dialogue(tt, dur, p):
    """2-3 distinct characters talk across a table. p: room, cast [names], speakers [indices over time], overrides, chip, lower thirds"""
    rn = p.get("room", "bar"); img = room(rn); lights, amb = kit.LIGHTS[ROOM_LIGHT.get(rn, "day")]
    names = p.get("cast", ["boss", "analyst"]); n = len(names); xs = {2: [520, 1030], 3: [380, 768, 1156]}.get(n, [768])
    seq = p.get("speakers", list(range(n)) * 2); si = seq[min(int(tt / max(dur, .1) * len(seq)), len(seq) - 1)]
    s = 1.35
    for i, nm in enumerate(names):
        sp = (i == si); hy = 380 + 4 * math.sin(tt * 2 + i) - (3 if sp else 0)
        look = (0.0 if sp else (0.7 if xs[si] > xs[i] else -0.7)) if n > 1 else 0
        flap = abs(math.sin(tt * 13 + i)); rh = (70, 70 - 40 * (0.5 + 0.5 * math.sin(tt * 4))) if sp else (50, 150)
        blink = 1 if abs((tt + i * 0.7) % 3.1 - 1.0) < 0.07 else 0
        kw = char(nm); coat = kw.pop("coat"); cap = kw.pop("cap", ORANGE); cap_l = kw.pop("cap_l", ORANGE_L); hat = kw.pop("hat", "beanie"); sk = kw.pop("skin", SKIN)
        mouth = "talk" if sp else p.get("listen_mouth", "flat")
        actor(img, xs[i], hy, s, lights, amb, look, look * 3 + (2 * math.sin(tt * 6) if sp else 0), blink, 0.15 if sp else 0, mouth, 0.0, (-50, 150), rh, True, coat, cap, cap_l, "dot", flap, sk, hat=hat, **kw)
    poly(img, [(0, 640), (C.BW, 640), (C.BW, C.BH), (0, C.BH)], (96, 62, 40), OUTC, 5); poly(img, [(0, 640), (C.BW, 640), (C.BW, 662), (0, 662)], (150, 104, 66), OUTC, 3)
    for k, x in enumerate((xs[0] + 90, xs[-1] - 120)): poly(img, [(x - 22, 650), (x + 22, 650), (x + 18, 700), (x - 18, 700)], (236, 232, 224), OUTC, 3); ell(img, (x + 30, 676), (12, 14), (236, 232, 224), 5, 0, -80, 80)
    fx = xs[si] if C.portrait else C.BW / 2
    u = smooth(tt / max(dur, .1)); out = warp(img, p.get("k0", 1.05) + 0.1 * u, fx, 500, (1.4 * math.sin(tt * 1.2), 1.0 * math.cos(tt)))
    out = finish(out, 0.25, (1.03, 1.0, 0.95), 0.5)
    if p.get("chip"): out = chip(out, p["chip"], 0.3, tt)
    if p.get("name"): out = lower_third(out, p["name"], p.get("sub", ""), 0.5, min(dur - 0.2, 3.4), tt)
    return out

# ------------------------------------------------------------------ walk
def shot_walk(tt, dur, p):
    rn = p.get("room", "office"); img = room(rn); lights, amb = kit.LIGHTS[ROOM_LIGHT.get(rn, "day")]
    u = smooth(tt / max(dur, .1)); x0, x1 = (260, 1290) if p.get("dir", 1) > 0 else (1290, 260); x = lerp(x0, x1, u); s = 1.05; ph = tt * 7.0
    kw = char(p.get("who", "reporter")); coat = kw.pop("coat"); cap = kw.pop("cap", ORANGE); cap_l = kw.pop("cap_l", ORANGE_L); hat = kw.pop("hat", "beanie"); sk = kw.pop("skin", SKIN)
    hy = 790 - 270 * s - 6 * abs(math.sin(ph))
    ell(img, (x, 792), (90, 12), (30, 24, 24), -1)
    actor(img, x, hy, s, lights, amb, 0.5 * p.get("dir", 1), 2 * math.sin(ph), 0, 0, p.get("mouth", "smile"), 0, (-30 + 26 * math.sin(ph), 150), (30 - 26 * math.sin(ph), 150), True, coat, cap, cap_l, "dot", 0.0, sk, hat=hat, legs=(ph, 80), **kw)
    out = warp(img, p.get("k0", 1.12), x if C.portrait else (C.BW / 2 + (x - C.BW / 2) * 0.35), 560, (1.2 * math.sin(tt * 1.4), 0.8 * math.cos(tt)))
    out = finish(out, 0.22, (1.03, 1.0, 0.95), 0.5)
    return chip(out, p["chip"], 0.3, tt) if p.get("chip") else out

# ------------------------------------------------------------------ stat shots (replace black big-text)
def _bg_for(p, blur=3):
    k = p.get("scene", "bar")
    if k == "desk": return cached("desk_wood", lambda: kit.desk_bg("wood")).copy()
    if k == "night": return cached("night_b", lambda: cv2.GaussianBlur(kit.sky_sea(520), (0, 0), 3)).copy()
    return cached("blur_" + k, lambda: cv2.GaussianBlur(ROOMS[k](), (0, 0), blur)).copy()

def plate(out, cy, h, alpha=0.66):
    """Dark translucent band behind big text so the scene behind stays sharp and detailed (reference never shows empty black pages)."""
    H, W = out.shape[:2]; y0 = int(max(0, cy - h / 2)); y1 = int(min(H, cy + h / 2)); roi = out[y0:y1].astype(np.float32)
    out[y0:y1] = (roi * (1 - alpha) + np.array((14, 14, 20), np.float32) * alpha).astype(np.uint8); return out

def shot_bigtext(tt, dur, p):
    """Giant stat/word on a darkened, blurred scene (never a flat black page). p: text, sub, color, scene(bar|office|diner|desk|night)"""
    img = _bg_for(p, 0)
    out = finish(_cam(img, tt, dur, p), 0.15, (1, 1, 1), 0.5); W, H = C.W, C.H
    out = plate(out, H * 0.52, H * 0.34 if p.get("sub") else H * 0.26)
    col = tuple(p.get("color", (200, 60, 60))); add_glow(out, W // 2, int(H * 0.45), int(min(W, H) * 0.4), col, 0.3 * smooth(tt / 0.4))
    out = pop_text(out, p["text"], tt, 0.05, 99, 0.45, p.get("size", 230), (255, 255, 255), col)
    if p.get("sub") and tt > 0.5:
        pl = to_pil(out).convert("RGBA"); ov = Image.new("RGBA", pl.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov); a = int(255 * smooth((tt - 0.5) / 0.4))
        d.text((W / 2, H * 0.68), p["sub"], font=F(BOLD, fs(44)), fill=(235, 240, 250, a), anchor="mm", stroke_width=3, stroke_fill=(10, 10, 14, a)); out = from_pil(Image.alpha_composite(pl, ov))
    return out
def _cam(img, tt, dur, p): return kit._cam(img, tt, dur, p, 1.0, 1.08, C.BW / 2, C.BH / 2)

def shot_stat(tt, dur, p):
    """kind calendar|ledger|count. calendar: month, day, year. ledger: rows [[label,value],...], title, total. count: value, label, unit"""
    kind = p.get("kind", "count"); img = _bg_for(p, 3) if kind == "count" else cached("desk_wood", lambda: kit.desk_bg("wood")).copy()
    if kind == "calendar":
        pg = Image.new("RGBA", (560, 640), (0, 0, 0, 0)); d = ImageDraw.Draw(pg)
        d.rounded_rectangle((6, 6, 554, 634), 24, fill=(246, 242, 232, 255), outline=(26, 22, 24, 255), width=6); d.rounded_rectangle((6, 6, 554, 170), 24, fill=(200, 48, 48, 255), outline=(26, 22, 24, 255), width=6)
        d.text((280, 88), p.get("month", "JULY").upper(), font=F(BOLD, 76), fill=(255, 255, 255, 255), anchor="mm"); d.text((280, 380), str(p.get("day", "14")), font=F(BOLD, 290), fill=(30, 26, 28, 255), anchor="mm")
        d.text((280, 580), str(p.get("year", "")), font=F(BOLD, 60), fill=(90, 80, 80, 255), anchor="mm"); spr = cv2.cvtColor(np.array(pg), cv2.COLOR_RGBA2BGRA)
        f = smooth((tt - 0.1) / 0.35); sc = (0.62 if not C.portrait else 0.7); h, w = spr.shape[:2]
        M = np.float32([[sc, 0, C.BW / 2 - w * sc / 2], [0, sc * max(f, 0.05), C.BH / 2 - h * sc * max(f, 0.05) / 2 + (1 - f) * -60]])
        big = cv2.warpAffine(spr, M, (C.BW, C.BH), flags=cv2.INTER_LINEAR); a = cv2.GaussianBlur(big[:, :, 3], (0, 0), 10); sh = np.roll(a, 16, 0).astype(np.float32) / 255 * 0.45
        img[:] = (img.astype(np.float32) * (1 - sh[..., None])).astype(np.uint8); blend_rgba(img, big)
    elif kind == "ledger":
        pg = Image.new("RGBA", (760, 600), (0, 0, 0, 0)); d = ImageDraw.Draw(pg); d.rectangle((6, 6, 754, 594), fill=(240, 232, 208, 255), outline=(26, 22, 24, 255), width=6)
        d.text((380, 52), p.get("title", "LEDGER"), font=F(BOLD, 44), fill=(40, 34, 36, 255), anchor="mm"); d.line((30, 92, 730, 92), fill=(40, 34, 36, 255), width=4); d.line((400, 92, 400, 520), fill=(120, 110, 100, 255), width=3)
        rows = p.get("rows", []); 
        for i, (lab, val) in enumerate(rows):
            if tt > 0.4 + 0.55 * i:
                y = 150 + i * 66; d.text((50, y), lab, font=F(BOLD, 36), fill=(40, 34, 36, 255), anchor="lm"); d.text((730, y), val, font=F(BOLD, 36), fill=((190, 40, 40, 255) if val.upper() in ("MISSING", "NO", "NONE") else (30, 90, 50, 255)), anchor="rm")
        if p.get("total") and tt > 0.4 + 0.55 * len(rows): d.rectangle((30, 520, 730, 580), fill=(230, 60, 60, 255)); d.text((380, 550), p["total"], font=F(BOLD, 44), fill=(255, 255, 255, 255), anchor="mm")
        spr = cv2.cvtColor(np.array(pg), cv2.COLOR_RGBA2BGRA); sc = 0.62 if C.portrait else 0.95; kit._paste(img, spr, C.BW / 2, C.BH / 2, sc, -2)
    out = kit._cam(img, tt, dur, p, 1.0, 1.06, C.BW / 2, C.BH / 2); out = finish(out, 0.2, (1.02, 1.0, 0.96), 0.5)
    if kind == "count":
        out = plate(out, C.H * 0.53, C.H * (0.34 if p.get("label") else 0.26))
        v = p.get("value", 100); cur = v * smooth((tt - 0.1) / max(1.0, dur * 0.55)); txt = f"{int(cur):,}{p.get('unit', '')}"
        col = tuple(p.get("color", (240, 170, 60))); add_glow(out, C.W // 2, int(C.H * 0.45), int(min(C.W, C.H) * 0.5), col, 0.3)
        out = pop_text(out, txt, tt, 0.0, 99, 0.45, p.get("size", 200), (255, 255, 255), col)
        if p.get("label"):
            pl = to_pil(out).convert("RGBA"); ov = Image.new("RGBA", pl.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
            d.text((C.W / 2, C.H * 0.66), p["label"], font=F(BOLD, fs(44)), fill=(235, 240, 250, 255), anchor="mm", stroke_width=3, stroke_fill=(10, 10, 14, 255)); out = from_pil(Image.alpha_composite(pl, ov))
    return out

# ------------------------------------------------------------------ analogy: people vs seats
def _icon(img, x, y, r, col):
    circle(img, (x, y - r * 0.9), r * 0.55, col, -1); ell(img, (x, y + r * 0.45), (r * 0.7, r * 0.85), col, -1)

def shot_grid_compare(tt, dur, p):
    """Icon-grid metaphor. p: capacity, total, unit (people per icon), a_label, b_label, scene"""
    unit = p.get("unit", 20); cap = int(p["capacity"] / unit); tot = int(p["total"] / unit)
    img = _bg_for(p, 0); W, H = C.W, C.H
    out = finish(kit._cam(img, tt, dur, p, 1.0, 1.04, C.BW / 2, C.BH / 2), 0.1, (1, 1, 1), 0.5); pl = to_pil(out).convert("RGBA"); ov = Image.new("RGBA", pl.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    o = np.zeros((H, W, 3), np.uint8); o[:] = 0; tmp = out.copy()
    panels = [(0.05, 0.14, 0.95, 0.46, cap, "a"), (0.05, 0.54, 0.95, 0.90, tot, "b")] if C.portrait else [(0.03, 0.2, 0.49, 0.86, cap, "a"), (0.51, 0.2, 0.97, 0.86, tot, "b")]
    prog = smooth(tt / max(dur * 0.65, 0.5)); green = (90, 200, 120); red = (224, 70, 64)
    for (x0, y0, x1, y1, n, key) in panels:
        X0, Y0, X1, Y1 = int(x0 * W), int(y0 * H), int(x1 * W), int(y1 * H); cv2.rectangle(tmp, (X0, Y0), (X1, Y1), (14, 18, 28), -1); cv2.rectangle(tmp, (X0, Y0), (X1, Y1), (200, 210, 230), 3)
        cols = max(4, int(math.sqrt(n * (X1 - X0) / max(Y1 - Y0, 1) * 1.1))); rows = int(math.ceil(n / cols)); cw = (X1 - X0) / cols; rh = (Y1 - Y0 - 20) / max(rows, 1); r = min(cw, rh) * 0.42
        for i in range(int(n * prog)):
            cx = X0 + (i % cols + 0.5) * cw; cy = Y0 + 14 + (i // cols + 0.5) * rh; _icon(tmp, cx, cy, r, green if (key == "a" or i < cap) else red)
    pl = to_pil(tmp).convert("RGBA"); ov = Image.new("RGBA", pl.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov); f = F(BOLD, fs(34)); fn = F(BOLD, fs(46))
    for (x0, y0, x1, y1, n, key) in panels:
        lab = p["a_label"] if key == "a" else p["b_label"]; val = int((p["capacity"] if key == "a" else p["total"]) * prog)
        d.rectangle((int(x0 * W), int(y0 * H) - 62, int(x1 * W), int(y0 * H) - 6), fill=(6, 10, 18, 215)); d.text((int(x0 * W) + 16, int(y0 * H) - 34), lab, font=f, fill=(235, 240, 250, 255), anchor="lm")
        d.text((int(x1 * W) - 16, int(y0 * H) - 34), f"{val:,}", font=fn, fill=(255, 255, 255, 255), anchor="rm")
    return from_pil(Image.alpha_composite(pl, ov))

# ------------------------------------------------------------------ prop zoom: phone -> polaroid close-up
def _face_on(img, rect, who, s, tt, expression="neutral", flap=0.0):
    x0, y0, x1, y1 = rect; tmp = np.zeros((C.BH, C.BW, 3), np.uint8); tmp[:] = (190, 206, 214); lights, amb = kit.LIGHTS["day"]
    kw = char(who); coat = kw.pop("coat"); cap = kw.pop("cap", ORANGE); cap_l = kw.pop("cap_l", ORANGE_L); hat = kw.pop("hat", "beanie"); sk = kw.pop("skin", SKIN)
    mouth = {"neutral": "flat", "smirk": "smirk", "shock": "o", "grin": "grin"}.get(expression, "flat")
    actor(tmp, (x0 + x1) / 2, y0 + (y1 - y0) * 0.38, s, lights, amb, 0, 0, 0, 0, mouth, 0.3 if expression == "shock" else 0, (-60, 170), (60, 170), True, coat, cap, cap_l, "dot", flap, sk, hat=hat, **kw)
    img[int(y0):int(y1), int(x0):int(x1)] = tmp[int(y0):int(y1), int(x0):int(x1)]

def shot_zoom_into(tt, dur, p):
    """Desk with a phone showing a face; camera pushes into it, flash, then polaroid close-up (reference style). p: who, stamp, expression"""
    who = p.get("who", "boss"); sw = 0.58
    if tt < dur * sw:
        img = cached("desk_wood", lambda: kit.desk_bg("wood")).copy(); cx, cy = C.BW / 2, C.BH / 2
        if p.get("prop", "phone") == "frame":
            poly(img, [(cx - 230, cy - 330), (cx + 230, cy - 330), (cx + 230, cy + 330), (cx - 230, cy + 330)], (120, 80, 44), OUTC, 6); poly(img, [(cx - 200, cy - 300), (cx + 200, cy - 300), (cx + 200, cy + 300), (cx - 200, cy + 300)], (200, 170, 100), OUTC, 4)
            poly(img, [(cx - 176, cy - 276), (cx + 176, cy - 276), (cx + 176, cy + 276), (cx - 176, cy + 276)], (190, 206, 214), None)
            _face_on(img, (cx - 176, cy - 276, cx + 176, cy + 276), who, 0.8, tt, p.get("expression", "neutral"))
        else:
            poly(img, [(cx - 190, cy - 330), (cx + 190, cy - 330), (cx + 190, cy + 330), (cx - 190, cy + 330)], (24, 24, 30), OUTC, 6); poly(img, [(cx - 170, cy - 290), (cx + 170, cy - 290), (cx + 170, cy + 290), (cx - 170, cy + 290)], (190, 206, 214), None)
            _face_on(img, (cx - 170, cy - 290, cx + 170, cy + 290), who, 0.8, tt, p.get("expression", "neutral"))
            circle(img, (cx, cy + 312), 14, (60, 60, 70), -1)
        u = smooth(tt / (dur * sw)); out = warp(img, 1.0 + 1.5 * u * u, cx, cy, (1.2 * math.sin(tt * 1.4), 1.0 * math.cos(tt)))
        return finish(out, 0.2, (1.02, 1.0, 0.96), 0.55)
    t2 = tt - dur * sw; img = cached("desk_blur", lambda: cv2.GaussianBlur(kit.desk_bg("wood"), (0, 0), 10)).copy()
    cx, cy = C.BW / 2, C.BH / 2 - 20; ph = np.zeros((C.BH, C.BW, 4), np.uint8)
    pol = np.zeros((C.BH, C.BW, 3), np.uint8); poly(pol, [(cx - 300, cy - 380), (cx + 300, cy - 380), (cx + 300, cy + 380), (cx - 300, cy + 380)], (244, 242, 236), OUTC, 5)
    _face_on(pol, (cx - 270, cy - 350, cx + 270, cy + 230), who, 1.7 if not C.portrait else 1.7, t2, p.get("expression", "neutral"))
    poly(pol, [(cx - 270, cy - 350), (cx + 270, cy - 350), (cx + 270, cy + 230), (cx - 270, cy + 230)], None, OUTC, 4)
    M = cv2.getRotationMatrix2D((cx, cy), -2.5, 1.0); polw = cv2.warpAffine(pol, M, (C.BW, C.BH)); m = (polw.sum(2) > 0)[..., None]; img = np.where(m, polw, img).astype(np.uint8)
    out = warp(img, 1.0 + 0.1 * smooth(t2 / max(dur * (1 - sw), .1)), cx, cy + 40, (1.2 * math.sin(tt * 1.4), 1.0 * math.cos(tt)))
    out = finish(out, 0.2, (1.02, 1.0, 0.96), 0.5)
    if p.get("stamp"):
        pl = to_pil(out).convert("RGBA"); ov = Image.new("RGBA", pl.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
        sz_ = fs(52); fnt = F(CARDF, sz_)
        while d.textlength(p["stamp"], font=fnt) > C.W * 0.86 and sz_ > 16: sz_ -= 2; fnt = F(CARDF, sz_)
        d.text((C.W / 2, C.H * 0.8), p["stamp"], font=fnt, fill=(60, 50, 50, 255), anchor="mm"); out = from_pil(Image.alpha_composite(pl, ov))
    fl = 1 - smooth(t2 / 0.25)
    if fl > 0: out = np.clip(out.astype(np.float32) + 255 * fl * 0.8, 0, 255).astype(np.uint8)
    return out

def shot_card(tt, dur, p):
    """Black typewriter card at reference speed (~12 chars/sec) with a hold; build_video warns if the text is too long for its beat."""
    text = p["text"]; cps = p.get("cps") or min(16.0, max(10.0, len(text) / max(0.8, dur - 0.9)))
    return card_frame(tt, text, cps)

SHOTS = {"dialogue": shot_dialogue, "walk": shot_walk, "stat": shot_stat, "grid_compare": shot_grid_compare, "zoom_into": shot_zoom_into, "bigtext": shot_bigtext, "card": shot_card}
