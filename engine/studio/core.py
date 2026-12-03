"""amanstudio engine core: format config, vector-drawing helpers, lighting, actor, overlays.
Everything is drawn on a 1536x864 'canvas' and framed by a virtual camera (warp) into either
1280x720 (long) or 720x1280 (shorts). All overlay layout is format-aware."""
import cv2, numpy as np, math, os, re
from PIL import Image, ImageDraw, ImageFont


class C:
    W = 1280; H = 720; FPS = 30; BW = 1536; BH = 864; portrait = False


def set_format(fmt):
    if fmt in ("shorts", "short", "9:16"):
        C.W, C.H, C.portrait = 720, 1280, True
    else:
        C.W, C.H, C.portrait = 1280, 720, False
    _vig.clear()


SH = 4
def bgr(c): return (int(c[2]), int(c[1]), int(c[0]))
def P(x, y): return (int(round(x * (1 << SH))), int(round(y * (1 << SH))))
def smooth(x): x = min(max(x, 0.0), 1.0); return x * x * (3 - 2 * x)
def lerp(a, b, u): return a + (b - a) * u
def fs(sz): return int(sz * (0.92 if C.portrait else 1.0))

def circle(img, c, r, col, th=-1): cv2.circle(img, P(*c), int(round(r * (1 << SH))), bgr(col), th, cv2.LINE_AA, SH)
def ell(img, c, ax, col, th=-1, ang=0, a0=0, a1=360): cv2.ellipse(img, P(*c), P(*ax), ang, a0, a1, bgr(col), th, cv2.LINE_AA, SH)
def line(img, p1, p2, col, th): cv2.line(img, P(*p1), P(*p2), bgr(col), max(1, int(th)), cv2.LINE_AA, SH)
def pline(img, pts, col, th, closed=False):
    a = np.array([P(*p) for p in pts], np.int32); cv2.polylines(img, [a], closed, bgr(col), max(1, int(th)), cv2.LINE_AA, SH)
def poly(img, pts, col, outline=None, th=3):
    a = np.array([P(*p) for p in pts], np.int32)
    if col is not None: cv2.fillPoly(img, [a], bgr(col), cv2.LINE_AA, SH)
    if outline is not None: cv2.polylines(img, [a], True, bgr(outline), th, cv2.LINE_AA, SH)
def ovl(img, fn, alpha):
    o = img.copy(); fn(o); cv2.addWeighted(o, alpha, img, 1 - alpha, 0, img)

_gc = {}
def add_glow(img, cx, cy, r, col, k):
    r = int(r)
    if r not in _gc:
        gy, gx = np.mgrid[-r:r, -r:r]
        d = np.hypot(gx.astype(np.float32), gy.astype(np.float32)) / r
        _gc[r] = (np.exp(-(d ** 2) * 3.2) * (d < 1)).astype(np.float32)
    m = _gc[r]; x0 = int(cx) - r; y0 = int(cy) - r
    sx0 = max(0, -x0); sy0 = max(0, -y0); ex = min(2 * r, img.shape[1] - x0); ey = min(2 * r, img.shape[0] - y0)
    if ex <= sx0 or ey <= sy0: return
    roi = img[y0 + sy0:y0 + ey, x0 + sx0:x0 + ex].astype(np.float32)
    roi += m[sy0:ey, sx0:ex, None] * (np.array(col[::-1], np.float32) * k)
    img[y0 + sy0:y0 + ey, x0 + sx0:x0 + ex] = np.clip(roi, 0, 255).astype(np.uint8)

def grad_v(h, w, stops):
    ys = np.linspace(0, 1, h); out = np.zeros((h, w, 3), np.float32); xs = [s[0] for s in stops]
    for ch in range(3): out[:, :, ch] = np.interp(ys, xs, [s[1][ch] for s in stops])[:, None]
    return out[:, :, ::-1].copy()

def warp(img, k, cx, cy, extra=(0, 0)):
    """Virtual camera. k>=1 zoom, (cx,cy) focus in canvas coords. Window is clamped inside the canvas."""
    W, H, BW, BH = C.W, C.H, C.BW, C.BH
    z = max(W / BW, H / BH) * k; hw, hh = W / 2 / z, H / 2 / z
    cx = min(max(cx, hw), BW - hw) if hw < BW / 2 else BW / 2
    cy = min(max(cy, hh), BH - hh) if hh < BH / 2 else BH / 2
    M = np.float32([[z, 0, W / 2 - z * cx + extra[0]], [0, z, H / 2 - z * cy + extra[1]]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)

def blend_rgba(out, fg):
    a = fg[:, :, 3:4].astype(np.float32) / 255.
    out[:] = (out.astype(np.float32) * (1 - a) + fg[:, :, :3].astype(np.float32) * a).astype(np.uint8)

_vig = {}
_grain = {}
def finish(out, bloom=0.22, tint=(1, 1, 1), vstr=0.55, sat=1.22, grain=0.0):
    W, H = C.W, C.H
    if (W, H) not in _vig:
        ys, xs = np.mgrid[0:H, 0:W].astype(np.float32)
        d = np.sqrt(((xs - W / 2) / (W * .62)) ** 2 + ((ys - H / 2) / (H * .66)) ** 2)
        _vig[(W, H)] = d
    d = _vig[(W, H)]; vig = (1 - vstr * np.clip(d, 0, 1.4) ** 2.2).astype(np.float32)
    f = out.astype(np.float32)
    if bloom > 0:
        sm = cv2.resize(out, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
        b = cv2.GaussianBlur(np.clip(sm.astype(np.float32) - 150, 0, 255), (0, 0), 7)
        f += cv2.resize(b, (W, H), interpolation=cv2.INTER_LINEAR) * bloom * 2.2
    f *= vig[..., None] * np.array(tint[::-1], np.float32)
    if sat and sat != 1.0:
        lum = (f[:, :, 0] * 0.114 + f[:, :, 1] * 0.587 + f[:, :, 2] * 0.299)[..., None]; f = lum + (f - lum) * sat
    if grain:
        if (W, H) not in _grain: _grain[(W, H)] = np.random.RandomState(3).randn(H + 40, W + 40).astype(np.float32)
        g = _grain[(W, H)]; oy, ox = np.random.randint(0, 40, 2); f += g[oy:oy + H, ox:ox + W, None] * (255 * grain)
    return np.clip(f, 0, 255).astype(np.uint8)

def whip_blur(f, amt):
    k = int(amt)
    if k < 3: return f
    ker = np.zeros((1, k * 2 + 1), np.float32); ker[0, :] = 1.0 / ker.shape[1]
    return cv2.filter2D(f, -1, ker)

def to_pil(f): return Image.fromarray(f[:, :, ::-1])
def from_pil(p): return np.array(p.convert("RGB"))[:, :, ::-1].copy()

# ------------------------------------------------------------------ fonts
def F(paths, size):
    for p in paths:
        if os.path.exists(p): return ImageFont.truetype(p, size)
    return ImageFont.load_default()
_I = "/usr/share/fonts/opentype/inter/"; _D = "/usr/share/fonts/truetype/dejavu/"; _FF = "/usr/share/fonts/truetype/freefont/"
BOLD = [_I + "Inter-Bold.otf", _D + "DejaVuSans-Bold.ttf"]
BOLDI = [_I + "Inter-SemiBoldItalic.otf", _D + "DejaVuSans-BoldOblique.ttf"]
CARDF = [_FF + "FreeSerifItalic.ttf", _D + "DejaVuSerif-Italic.ttf"]
DEVA = [_FF + "FreeSerif.ttf", _FF + "FreeSerifBold.ttf"]
def is_deva(s): return bool(re.search(r"[\u0900-\u097F]", s))

# ------------------------------------------------------------------ actor (character)
SKIN = (236, 190, 141); OUTC = (22, 18, 24); NAVY = (38, 54, 92); ORANGE = (235, 128, 38); ORANGE_L = (250, 168, 74)

def shade_ellipse(img, cx, cy, rx, ry, base, lights, amb):
    x0 = max(int(cx - rx - 4), 0); x1 = min(int(cx + rx + 5), img.shape[1]); y0 = max(int(cy - ry - 4), 0); y1 = min(int(cy + ry + 5), img.shape[0])
    if x1 <= x0 or y1 <= y0: return
    gy, gx = np.mgrid[y0:y1, x0:x1]
    nx = (gx.astype(np.float32) - cx) / rx; ny = (gy.astype(np.float32) - cy) / ry
    r2 = nx * nx + ny * ny; mask = r2 <= 1.0; nz = np.sqrt(np.clip(1 - r2, 0, 1))
    b = np.array(base, np.float32) / 255.
    col = np.zeros(nx.shape + (3,), np.float32) + b * np.array(amb, np.float32)
    for (lx, ly, lz), lc, st in lights:
        n = math.sqrt(lx * lx + ly * ly + lz * lz); lx, ly, lz = lx / n, ly / n, lz / n
        I = np.clip(nx * lx + ny * ly + nz * lz, 0, 1) ** 1.4 * st
        col += I[..., None] * np.array(lc, np.float32) / 255. * b * 1.15
    col = np.clip(col, 0, 1) * 255
    roi = img[y0:y1, x0:x1]; roi[mask] = col[mask][:, ::-1].astype(np.uint8)

def litc(c, amb, add=0.0): return tuple(int(min(255, c[i] * amb[i] * 1.15 + add)) for i in range(3))

def actor(img, hx, hy, s, lights, amb, look=0, ang=0, blink=0, brow=0, mouth='flat', wide=0, lh=(-30, 150), rh=(30, 150),
          rim=True, coat=NAVY, cap=ORANGE, cap_l=ORANGE_L, eyes='dot', flap=0.0, skin=SKIN,
          hair=None, hair_col=(40, 30, 28), glasses=None, stache=False, beard=False, hat='beanie', brow_tilt=0.0, legs=None):
    """Big-head stick-body character. Design knobs: skin RGB, hat 'beanie'|'none' (+cap colours), hair
    None|short|long|curly|bun|bald (+hair_col), glasses None|round|rect|shades, stache, beard.
    Acting knobs: mouth flat|smile|o|frown|laugh|smirk|grin, eyes dot|happy|squint|sideeye, look -1..1, ang deg,
    brow -1..1 (raise), brow_tilt -1..1 (+angry/-worried), wide 0..1, flap 0..1 (talking), lh/rh hand offsets.
    legs=(phase, length) draws a walking cycle under the body."""
    R = 70 * s; th = max(2, int(round(2.4 * s + 0.8)))
    coat_l = litc(coat, amb, 6); skin_l = litc(skin, amb, 4); hair_l = litc(hair_col, amb, 2)
    if legs is not None:
        ph, ln = legs
        for k, sg in ((0, -1), (1, 1)):
            sw = math.sin(ph + k * math.pi) * 22 * s; top = (hx + sg * 14 * s, hy + 190 * s); foot = (hx + sg * 16 * s + sw, hy + 190 * s + ln * s)
            line(img, top, foot, OUTC, 7 * s); line(img, top, foot, litc((60, 56, 70), amb, 4), 4 * s)
            ell(img, (foot[0] + 6 * s, foot[1]), (14 * s, 6 * s), OUTC, -1)
    shade_ellipse(img, hx, hy + 128 * s, 47 * s, 70 * s, coat, lights, amb); ell(img, (hx, hy + 128 * s), (47 * s, 70 * s), OUTC, th)
    pline(img, [(hx - 24 * s, hy + 64 * s), (hx, hy + 98 * s), (hx + 24 * s, hy + 64 * s)], OUTC, th)
    for dy in (112, 138):
        for dx in (-9, 9): circle(img, (hx + dx * s, hy + dy * s), 2.8 * s, (205, 190, 140), -1)
    for sx, (ox, oy) in ((-1, lh), (1, rh)):
        sh = (hx + sx * 40 * s, hy + 96 * s); hand = (hx + ox * s, hy + oy * s)
        el = ((sh[0] + hand[0]) / 2 + sx * 16 * s, (sh[1] + hand[1]) / 2 + 8 * s)
        pline(img, [sh, el, hand], OUTC, 10.5 * s); pline(img, [sh, el, hand], coat_l, 6 * s)
        circle(img, hand, 8.8 * s, skin_l, -1); circle(img, hand, 8.8 * s, OUTC, max(2, th - 1))
    if hair == 'long': ell(img, (hx, hy + 14 * s), (R * 1.12, R * 1.22), hair_l, -1); ell(img, (hx, hy + 14 * s), (R * 1.12, R * 1.22), OUTC, th)
    for sx in (-1, 1):
        circle(img, (hx + sx * R * 0.97, hy + 7 * s), 10 * s, skin_l, -1); circle(img, (hx + sx * R * 0.97, hy + 7 * s), 10 * s, OUTC, th)
    shade_ellipse(img, hx, hy, R, R, skin, lights, amb)
    def L(x, y):
        rx_, ry_ = x * s, y * s; a = math.radians(ang)
        return (hx + rx_ * math.cos(a) - ry_ * math.sin(a), hy + rx_ * math.sin(a) + ry_ * math.cos(a))
    if beard:
        ell(img, L(0, 10), (R / s * 0.98, R / s * 0.9), litc((70, 48, 36), amb, 0), -1, ang, 20, 160)
    for sx in (-1, 1):
        ex, ey = sx * 24 + look * 9, 6
        if blink > 0.5: line(img, L(ex - 6.5, ey), L(ex + 6.5, ey), OUTC, th)
        elif eyes == 'happy': ell(img, L(ex, ey + 3), (7.5 * s, 6 * s), OUTC, th, ang, 200, 340)
        elif eyes == 'squint': line(img, L(ex - 7, ey + sx * 1.5), L(ex + 7, ey - sx * 1.5), OUTC, th + 1)
        elif eyes == 'sideeye':
            circle(img, L(ex + 6, ey), 4.6 * s, OUTC, -1); line(img, L(ex - 8, ey - 4), L(ex + 9, ey - 4), OUTC, th)
        else: circle(img, L(ex, ey), (5.0 + 1.7 * wide) * s, OUTC, -1)
        y_b = ey - 17 - brow * 8 - wide * 3
        inner = (ex - sx * 9, y_b + 6 * brow_tilt - brow * 2); outer = (ex + sx * 9, y_b - 3 * brow_tilt - brow * 2)
        line(img, L(*inner), L(*outer), OUTC, th)
    if glasses:
        for sx in (-1, 1):
            ex = sx * 24 + look * 9
            if glasses == 'round': circle(img, L(ex, 6), 14 * s, OUTC, max(2, th))
            elif glasses == 'rect': poly(img, [L(ex - 14, -2), L(ex + 14, -2), L(ex + 14, 14), L(ex - 14, 14)], None, OUTC, max(2, th))
            elif glasses == 'shades': poly(img, [L(ex - 15, -2), L(ex + 15, -2), L(ex + 13, 13), L(ex - 13, 13)], (24, 22, 28), OUTC, th)
        line(img, L(-10 + look * 9, 5), L(10 + look * 9, 5), OUTC, th)
    ell(img, L(look * 11, 19), (4.5 * s, 3.5 * s), OUTC, max(2, th - 1), ang, 15, 165)
    mx = look * 8
    if stache: ell(img, L(mx, 27), (13 * s, 4.5 * s), (50, 34, 26), -1, ang)
    if mouth == 'smile': ell(img, L(mx, 32), (11 * s, 6.5 * s), OUTC, th, ang, 15, 165)
    elif mouth == 'o':
        ell(img, L(mx, 38), (5.8 * s, 7.8 * s), (60, 24, 28), -1, ang); ell(img, L(mx, 38), (5.8 * s, 7.8 * s), OUTC, th, ang)
    elif mouth == 'laugh':
        fl = 0.55 + 0.45 * flap
        ell(img, L(mx, 31), (14 * s, 13 * s * fl), (70, 24, 30), -1, ang, 0, 180)
        ell(img, L(mx, 31 + 8 * fl), (8 * s, 4.5 * s * fl), (214, 96, 104), -1, ang, 0, 180)
        ell(img, L(mx, 31), (14 * s, 13 * s * fl), OUTC, th, ang, 0, 180); line(img, L(mx - 14, 31), L(mx + 14, 31), OUTC, th)
    elif mouth == 'grin':
        ell(img, L(mx, 30), (13 * s, 9 * s), (250, 246, 238), -1, ang, 0, 180); ell(img, L(mx, 30), (13 * s, 9 * s), OUTC, th, ang, 0, 180); line(img, L(mx - 13, 30), L(mx + 13, 30), OUTC, th)
    elif mouth == 'smirk': pline(img, [L(mx - 8, 36), L(mx + 2, 37), L(mx + 10, 31)], OUTC, th)
    elif mouth == 'talk':
        fl = 0.25 + 0.75 * flap; ell(img, L(mx, 36), (7 * s, 6 * s * fl), (60, 24, 28), -1, ang); ell(img, L(mx, 36), (7 * s, 6 * s * fl), OUTC, th, ang)
    elif mouth == 'frown': ell(img, L(mx, 42), (10 * s, 5.5 * s), OUTC, th, ang, 200, 340)
    else: line(img, L(mx - 9, 36), L(mx + 9, 36), OUTC, th)
    if hat == 'beanie':
        capp = [L(math.cos(math.radians(a)) * 73, math.sin(math.radians(a)) * 73) for a in np.linspace(212, 328, 22)]
        edge = []
        for u in np.linspace(1, 0, 14):
            x = (-1 + 2 * u) * 64; edge.append(L(x, -36 + 6 * (1 - (x / 64) ** 2)))
        amb_b = tuple(min(1.0, a * 1.5) for a in amb)
        poly(img, capp + edge, litc(cap, amb_b, 4), OUTC, th)
        top = [L((-1 + 2 * u) * 65, -36 + 6 * (1 - (-1 + 2 * u) ** 2)) for u in np.linspace(0, 1, 14)]
        cuff_b = [L((-1 + 2 * u) * 65, -20 + 6 * (1 - (-1 + 2 * u) ** 2)) for u in np.linspace(1, 0, 14)]
        poly(img, top + cuff_b, litc(cap_l, amb_b, 6), OUTC, th)
        circle(img, L(8, -76), 13 * s, (238, 228, 205), -1); circle(img, L(8, -76), 13 * s, OUTC, th)
    elif hair in ('short', 'long', 'bun', 'curly'):
        pts = [L(math.cos(math.radians(a)) * 72, math.sin(math.radians(a)) * 72) for a in np.linspace(196, 344, 24)]
        fr = [L(x, -34 + 10 * abs(math.sin(x / 18))) for x in np.linspace(62, -62, 12)]
        poly(img, pts + fr, hair_l, OUTC, th)
        if hair == 'bun': circle(img, L(0, -84), 19 * s, hair_l, -1); circle(img, L(0, -84), 19 * s, OUTC, th)
        if hair == 'curly':
            for a in np.linspace(200, 340, 8): circle(img, L(math.cos(math.radians(a)) * 74, math.sin(math.radians(a)) * 74), 13 * s, hair_l, -1); circle(img, L(math.cos(math.radians(a)) * 74, math.sin(math.radians(a)) * 74), 13 * s, OUTC, max(1, th - 1))
            poly(img, pts + fr, hair_l, None)
    ell(img, (hx, hy), (R, R), OUTC, th)
    if rim:
        for (a0, a1, c) in ((-70, 35, (150, 190, 255)), (150, 215, (255, 180, 100))):
            ell(img, (hx, hy), (R - 3 * s, R - 3 * s), c, max(2, int(3 * s)), 0, a0, a1)

def breath(img, x, y, s, tt):
    if tt < 0 or tt > 1.4: return
    def fn(o):
        for j in range(3):
            u = tt - j * 0.14
            if u < 0: continue
            circle(o, (x + 18 * s * u + j * 4, y - 22 * s * u - j * 5 * s), (7 + 18 * u) * s * 0.6, (225, 238, 255), -1)
    ovl(img, fn, 0.28 * (1 - tt / 1.4))

def person(img, x, y, s, coat, hat, wave, t, hatcol=(26, 24, 30)):
    """Small crowd member. hat: 'top' | 'cap'. wave: phase (0 = arm down)."""
    ell(img, (x, y + 2), (26 * s, 6 * s), (40, 34, 34), -1)
    for dx in (-8, 8): line(img, (x + dx * s, y - 36 * s), (x + dx * s * 1.15, y - 2 * s), OUTC, max(2, 3 * s))
    ell(img, (x, y - 72 * s), (22 * s, 36 * s), coat, -1); ell(img, (x, y - 72 * s), (22 * s, 36 * s), OUTC, 2)
    line(img, (x - 20 * s, y - 96 * s), (x - 32 * s, y - 62 * s), OUTC, max(3, 5 * s))
    hy_ = y - 138 * s + 8 * s * math.sin(t * 6 + wave) if wave else y - 62 * s
    hx_ = x + 36 * s if wave else x + 32 * s
    line(img, (x + 20 * s, y - 96 * s), (hx_, hy_), OUTC, max(3, 5 * s)); circle(img, (hx_, hy_), 5 * s, SKIN, -1)
    circle(img, (x, y - 122 * s), 24 * s, SKIN, -1); circle(img, (x, y - 122 * s), 24 * s, OUTC, 2)
    for dx in (-8, 8): circle(img, (x + dx * s, y - 120 * s), 2.6 * s, OUTC, -1)
    ell(img, (x, y - 111 * s), (6 * s, 3.5 * s), OUTC, 2, 0, 15, 165)
    if hat == 'top':
        poly(img, [(x - 15 * s, y - 143 * s), (x - 15 * s, y - 176 * s), (x + 15 * s, y - 176 * s), (x + 15 * s, y - 143 * s)], hatcol, OUTC, 2)
        ell(img, (x, y - 143 * s), (25 * s, 5 * s), hatcol, -1); ell(img, (x, y - 143 * s), (25 * s, 5 * s), OUTC, 2)
    else:
        ell(img, (x, y - 128 * s), (25 * s, 22 * s), coat, -1, 0, 180, 360); ell(img, (x, y - 128 * s), (25 * s, 22 * s), OUTC, 2, 0, 180, 360)

# ------------------------------------------------------------------ overlays (format-aware)
def _wrap(d, text, font, maxw):
    words = text.split(" "); lines = []; cur = ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=font) <= maxw or not cur: cur = t
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

def card_frame(tt, text, cps, t0=0.3):
    """Black typewriter text card. Layout is fixed up-front so text never re-wraps while typing."""
    W, H = C.W, C.H
    p = Image.new("RGB", (W, H), (0, 0, 0)); d = ImageDraw.Draw(p)
    font = F(DEVA if is_deva(text) else CARDF, fs(58))
    x0 = int(W * (0.10 if C.portrait else 0.175)); maxw = W - 2 * x0 if C.portrait else W * 0.66
    lines = _wrap(d, text, font, maxw); lh = int(font.size * 1.35)
    n = int(max(0.0, tt - t0) * cps) + (1 if tt >= t0 else 0); y = H * 0.47 - lh * (len(lines) - 1) / 2
    shown = 0
    for ln in lines:
        part = ln[:max(0, n - shown)]
        if part: d.text((x0, y), part, font=font, fill=(238, 238, 238), anchor="lm")
        shown += len(ln) + 1; y += lh
    return from_pil(p)

def title_frame(tt, text, sub=None):
    W, H = C.W, C.H; u = smooth(tt / 0.5)
    p = Image.new("RGB", (W, H), (0, 0, 0)); d = ImageDraw.Draw(p); font = F(BOLD, fs(84))
    lines = _wrap(d, text, font, W * 0.86); lh = int(font.size * 1.2); y = H * 0.44 - lh * (len(lines) - 1) / 2
    c = int(244 * u)
    for ln in lines: d.text((W / 2, y), ln, font=font, fill=(c, c, c), anchor="mm"); y += lh
    w_ = max(d.textlength(l, font=font) for l in lines) * smooth((tt - 0.35) / 0.7)
    d.rectangle((W / 2 - w_ / 2, y - lh / 2 + 14, W / 2 + w_ / 2, y - lh / 2 + 21), fill=(int(220 * u), int(52 * u), int(52 * u)))
    return from_pil(p)

def chip(frame, text, t_in, tt, accent=(70, 140, 230), where="top"):
    u = smooth((tt - t_in) / 0.35)
    if u <= 0: return frame
    p = to_pil(frame).convert("RGBA"); ov = Image.new("RGBA", p.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    font = F(BOLDI, fs(19) if not C.portrait else fs(24)); tw = d.textlength(text, font=font)
    x = C.W * 0.03 - (1 - u) * 300; y = C.H * (0.05 if where == "top" else 0.80); hh = int(font.size * 2)
    d.rectangle((x, y, x + tw + 36, y + hh), fill=(8, 14, 30, 205)); d.rectangle((x, y, x + 6, y + hh), fill=accent + (255,))
    d.text((x + 22, y + hh / 2), text, font=font, fill=(240, 244, 255, 255), anchor="lm")
    return from_pil(Image.alpha_composite(p, ov))

def lower_third(frame, name, sub, t_in, t_out, tt, accent=(250, 150, 40)):
    if tt < t_in or tt > t_out: return frame
    u = smooth((tt - t_in) / 0.35) * (1 - smooth((tt - (t_out - 0.3)) / 0.3))
    p = to_pil(frame).convert("RGBA"); ov = Image.new("RGBA", p.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    fn = F(BOLD, fs(26)); fsub = F(BOLDI, fs(16)); w = max(d.textlength(name, font=fn), d.textlength(sub, font=fsub)) + 60
    x = C.W * 0.04 - (1 - u) * 420; y = C.H * (0.80 if not C.portrait else 0.74)
    d.rectangle((x, y, x + w, y + 76), fill=(6, 10, 18, 195)); d.rectangle((x, y, x + 6, y + 76), fill=accent + (255,))
    d.text((x + 24, y + 26), name, font=fn, fill=(244, 244, 248, 255), anchor="lm"); d.text((x + 24, y + 57), sub, font=fsub, fill=accent + (255,), anchor="lm")
    return from_pil(Image.alpha_composite(p, ov))

def pop_text(frame, text, tt, t_in=0.0, hold=1.2, y=0.5, size=150, col=(255, 255, 255), stroke=(200, 40, 40)):
    u = smooth((tt - t_in) / 0.3) * (1 - smooth((tt - t_in - hold) / 0.5))
    if u <= 0.01: return frame
    p = to_pil(frame).convert("RGBA"); ov = Image.new("RGBA", p.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    sz = int(fs(size) * (0.7 + 0.3 * u)); font = F(BOLD, sz)
    while d.textlength(text, font=font) > C.W * 0.86 and sz > 24: sz = int(sz * 0.92); font = F(BOLD, sz)
    d.text((C.W / 2, C.H * y), text, font=font, fill=col + (int(255 * u),), anchor="mm", stroke_width=8, stroke_fill=stroke + (int(255 * u),))
    return from_pil(Image.alpha_composite(p, ov))
