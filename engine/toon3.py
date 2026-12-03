"""Reference-style toon characters v3: warm-white big head, thick ink outline, long egg torso with costume details, thin ink arms/legs,
sit / walk / stand poses, held props, reaction poses and expressions."""
import math, numpy as np, cv2
INK = (38, 26, 46, 255)
def C4(c, a=255): return (int(c[2]), int(c[1]), int(c[0]), a)
def _i(v): return int(round(v))
def cap(L, p0, p1, w, col, ot=0, caps=True):
    if ot:
        cv2.line(L, (_i(p0[0]), _i(p0[1])), (_i(p1[0]), _i(p1[1])), INK, _i(w + 2 * ot), cv2.LINE_AA)
        if caps:
            for p in (p0, p1): cv2.circle(L, (_i(p[0]), _i(p[1])), _i((w + 2 * ot) / 2), INK, -1, cv2.LINE_AA)
    cv2.line(L, (_i(p0[0]), _i(p0[1])), (_i(p1[0]), _i(p1[1])), col, max(1, _i(w)), cv2.LINE_AA)
    if caps:
        for p in (p0, p1): cv2.circle(L, (_i(p[0]), _i(p[1])), max(1, _i(w / 2)), col, -1, cv2.LINE_AA)
def ell(L, c, ax, col=None, ot=0, a0=0, a1=360, ang=0):
    c = (_i(c[0]), _i(c[1])); ax = (max(1, _i(ax[0])), max(1, _i(ax[1])))
    if col is not None: cv2.ellipse(L, c, ax, ang, a0, a1, col, -1, cv2.LINE_AA)
    if ot: cv2.ellipse(L, c, ax, ang, a0, a1, INK, max(1, _i(ot)), cv2.LINE_AA)
def poly(L, pts, col=None, ot=0):
    p = np.array(pts, np.int32)
    if col is not None: cv2.fillPoly(L, [p], col, cv2.LINE_AA)
    if ot: cv2.polylines(L, [p], True, INK, max(1, _i(ot)), cv2.LINE_AA)
def shade(c, k): return tuple(int(max(0, min(255, v * k))) for v in c)

def hat3(L, kind, hx, hy, R, col, ot):
    c = C4(col); dk = C4(shade(col, .72)); by = hy - 0.62 * R
    if kind == "fedora":
        ell(L, (hx, by), (R * 1.5, R * .3), c, ot); poly(L, [(hx - R * .88, by), (hx - R * .8, by - R * 1.0), (hx - R * .15, by - R * 1.12), (hx + R * .15, by - R * 1.12), (hx + R * .8, by - R * 1.0), (hx + R * .88, by)], c, ot)
        poly(L, [(hx - R * .88, by), (hx + R * .88, by), (hx + R * .86, by - R * .3), (hx - R * .86, by - R * .3)], C4((40, 30, 34)), max(1, ot * .5))
    elif kind == "top":
        ell(L, (hx, by), (R * 1.35, R * .28), c, ot); poly(L, [(hx - R * .78, by), (hx - R * .74, by - R * 1.7), (hx + R * .74, by - R * 1.7), (hx + R * .78, by)], c, ot); ell(L, (hx, by - R * 1.7), (R * .74, R * .16), C4((92, 92, 102)), ot)
        poly(L, [(hx - R * .78, by - R * .1), (hx + R * .78, by - R * .1), (hx + R * .77, by - R * .42), (hx - R * .77, by - R * .42)], C4((176, 40, 44)), max(1, ot * .5))
    elif kind == "turban":
        for k, (dy, w) in enumerate(((.18, 1.12), (-.18, 1.08), (-.52, .94), (-.84, .7))): ell(L, (hx, by + R * dy), (R * w, R * .36), c if k % 2 == 0 else dk, ot)
    elif kind == "cap":
        ell(L, (hx - R * .05, by - R * .12), (R * 1.08, R * .58), c, ot); poly(L, [(hx + R * .05, by + R * .04), (hx + R * 1.32, by + R * .16), (hx + R * 1.1, by + R * .34), (hx + R * .05, by + R * .2)], dk, ot)
        cv2.circle(L, (_i(hx - R * .05), _i(by - R * .55)), max(2, _i(R * .07)), INK, -1)
    elif kind == "bicorne":
        poly(L, [(hx - R * 1.7, by + R * .15), (hx - R * 1.2, by - R * .9), (hx, by - R * .5), (hx + R * 1.2, by - R * .9), (hx + R * 1.7, by + R * .15), (hx + R * .9, by + R * .45), (hx - R * .9, by + R * .45)], c, ot)
        cv2.circle(L, (_i(hx), _i(by - R * .15)), max(2, _i(R * .13)), C4((220, 60, 60)), -1); cv2.circle(L, (_i(hx), _i(by - R * .15)), max(2, _i(R * .13)), INK, max(1, ot // 2))
    elif kind == "tricorn":
        poly(L, [(hx - R * 1.5, by + R * .1), (hx - R * .9, by - R * .8), (hx + R * .9, by - R * .8), (hx + R * 1.5, by + R * .1), (hx, by + R * .5)], c, ot)
    elif kind == "wig":
        for k in range(7): a_ = math.radians(165 + k * 22); cv2.circle(L, (_i(hx + math.cos(a_) * R * 1.05), _i(hy + math.sin(a_) * R * 1.0 + R * .1)), _i(R * .4), C4((238, 236, 232)), -1, cv2.LINE_AA)
        ell(L, (hx, hy - R * .35), (R * 1.05, R * .7), C4((238, 236, 232)), 0, a0=180, a1=360)
    elif kind == "nightcap":
        poly(L, [(hx - R * .98, by + R * .1), (hx + R * .98, by + R * .1), (hx + R * .7, by - R * 1.0), (hx + R * 1.4, by - R * .5)], c, ot); cv2.circle(L, (_i(hx + R * 1.4), _i(by - R * .5)), _i(R * .18), C4((250, 250, 250)), -1)

def prop(L, kind, hd, H, ot, tt=0.0):
    x, y = hd; s = H
    if kind == "lantern":
        cap(L, (x, y), (x, y - .035 * s), max(2, .008 * s), INK, 0); poly(L, [(x - .036 * s, y), (x + .036 * s, y), (x + .03 * s, y + .095 * s), (x - .03 * s, y + .095 * s)], C4((70, 54, 44)), ot * .6)
        ell(L, (x, y + .048 * s), (.02 * s, .032 * s), C4((255, 226, 150)), 0)
    elif kind in ("paper", "newspaper"):
        w, h = (.1 if kind == "paper" else .13) * s, (.13 if kind == "paper" else .17) * s
        poly(L, [(x - w * .5, y - h * .9), (x + w * .5, y - h * .95), (x + w * .5, y + h * .1), (x - w * .5, y + h * .1)], C4((250, 246, 232)), ot * .6)
        for k in range(5): cv2.line(L, (_i(x - w * .4), _i(y - h * .75 + k * h * .17)), (_i(x + w * (.4 if k else .2)), _i(y - h * .75 + k * h * .17)), INK, max(1, _i(ot * .3)), cv2.LINE_AA)
    elif kind == "book":
        poly(L, [(x - .05 * s, y - .06 * s), (x + .05 * s, y - .06 * s), (x + .05 * s, y + .05 * s), (x - .05 * s, y + .05 * s)], C4((150, 60, 52)), ot * .6); cv2.line(L, (_i(x - .035 * s), _i(y - .06 * s)), (_i(x - .035 * s), _i(y + .05 * s)), INK, max(1, _i(ot * .4)))
    elif kind == "shovel":
        cap(L, (x, y + .1 * s), (x + .03 * s, y - .27 * s), max(3, .012 * s), C4((130, 94, 60)), ot * .5); poly(L, [(x - .045 * s, y + .1 * s), (x + .045 * s, y + .1 * s), (x + .03 * s, y + .2 * s), (x - .03 * s, y + .2 * s)], C4((150, 150, 160)), ot * .6)
    elif kind == "brush":
        cap(L, (x, y), (x + .02 * s, y - .12 * s), max(3, .01 * s), C4((130, 94, 60)), ot * .5); ell(L, (x - .004 * s, y + .015 * s), (.016 * s, .03 * s), C4((220, 190, 120)), ot * .5)
    elif kind == "torch":
        cap(L, (x, y + .04 * s), (x, y - .1 * s), max(3, .011 * s), C4((110, 74, 48)), ot * .5)
        for k, (dx, dy, r) in enumerate(((0, -.17, .05), (.015, -.14, .035), (-.015, -.2, .028))): ell(L, (x + dx * s, y + dy * s - 0.01 * s * math.sin(tt * 14 + k)), (r * s * .8, r * s * 1.2), C4((255, 160 + k * 30, 60)), 0)
    elif kind == "clipboard":
        poly(L, [(x - .07 * s, y - .12 * s), (x + .07 * s, y - .12 * s), (x + .07 * s, y + .06 * s), (x - .07 * s, y + .06 * s)], C4((200, 160, 110)), ot * .6); poly(L, [(x - .055 * s, y - .1 * s), (x + .055 * s, y - .1 * s), (x + .055 * s, y + .04 * s), (x - .055 * s, y + .04 * s)], C4((250, 248, 240)), 0)
    elif kind == "cane": cap(L, (x, y + .3 * s), (x, y - .02 * s), max(3, .01 * s), C4((50, 40, 40)), ot * .5)
    elif kind == "pipe":
        cap(L, (x, y), (x + .06 * s, y - .02 * s), max(3, .01 * s), C4((90, 60, 40)), 0); ell(L, (x + .075 * s, y - .03 * s), (.02 * s, .022 * s), C4((90, 60, 40)), 0)
    elif kind == "magnifier":
        cap(L, (x, y), (x + .06 * s, y - .06 * s), max(3, .01 * s), C4((110, 74, 48)), ot * .4); ell(L, (x + .09 * s, y - .09 * s), (.04 * s, .04 * s), C4((220, 238, 250)), ot * .8)
    elif kind == "scroll":
        poly(L, [(x - .05 * s, y - .09 * s), (x + .05 * s, y - .09 * s), (x + .05 * s, y + .06 * s), (x - .05 * s, y + .06 * s)], C4((236, 224, 188)), ot * .6); cv2.line(L, (_i(x - .04 * s), _i(y - .03 * s)), (_i(x + .04 * s), _i(y - .03 * s)), INK, max(1, _i(ot * .3)))
    elif kind == "basket": poly(L, [(x - .07 * s, y), (x + .07 * s, y), (x + .055 * s, y + .08 * s), (x - .055 * s, y + .08 * s)], C4((190, 150, 90)), ot * .6)

POSES = {"stand": ((10, 6), (10, 6)), "shock": ((62, 95), (62, 95)), "think": ((6, 4), (34, 168)), "point": ((8, 4), (82, 88)), "shrug": ((42, 70), (42, 70)), "hold": ((8, 4), (38, 120)),
         "wave": ((8, 4), (70, 160)), "hands_hip": ((26, -40), (26, -40)), "cheer": ((70, 160), (70, 160)), "lean": ((12, 6), (12, 6)), "write": ((10, 40), (30, 112)), "sitrest": ((18, 40), (18, 40))}

def draw_toon3(cv, cx, fy, Hpx, spec, tt, amb, rimcol, rimside, walk=None, pose=None, arms=None, look=0.0, expr="neutral", talk=False, back=False, lean=0.0, seed=0.0, sit=False, bust=False, hold=None, ret_layer=False, **_):
    H = float(Hpx); LW = int(H * 1.6) | 1; LH = int(H * 1.14)
    if LW < 12 or LH < 12: return
    L = np.zeros((LH, LW, 4), np.uint8); ox = LW / 2; oy = LH - 0.03 * H
    ot = max(3, _i(H * 0.0155)); thin = max(3, _i(H * 0.0155)); jacket = spec.get("jacket", (230, 130, 40)); skin = spec.get("skin", (252, 244, 230)); pants = spec.get("pants", (44, 34, 52))
    if arms is None: arms = POSES.get(pose or "stand", POSES["stand"])
    drop = 0.10 * H if sit else 0.0
    bob = 0.004 * H * math.sin(tt * 2.2 + seed); tw = 0.225 * H * (1.14 if spec.get("robe") else 1.0)
    hip_y = oy - (0.33 * H) + drop; sh_y = hip_y - 0.31 * H; R = 0.148 * H; hx = ox + math.sin(math.radians(lean)) * 0.07 * H; hy = sh_y - 0.085 * H + bob
    ph = walk if walk is not None else 0.0
    if not bust:
        for side in (-1, 1):
            hip = (ox + side * 0.045 * H, hip_y)
            if sit:
                knee = (ox + side * 0.085 * H, hip_y + 0.04 * H); ft = (ox + side * 0.095 * H, oy)
                cap(L, hip, knee, thin, C4(pants), ot * .65); cap(L, knee, ft, thin, C4(pants), ot * .65)
            else:
                s_ = math.sin(ph + (0 if side < 0 else math.pi)) * (0.13 * H if walk is not None else 0.0); lift = max(0.0, math.cos(ph + (0 if side < 0 else math.pi))) * 0.045 * H if walk is not None else 0.0
                ft = (ox + side * (0.07 * H if walk is None else 0.02 * H) + s_, oy - lift); cap(L, hip, ft, thin, C4(pants if not spec.get("robe") else (70, 54, 56)), ot * .65)
            ell(L, (ft[0] + .018 * H, ft[1] + .006 * H), (.05 * H, .022 * H), C4(spec.get("shoes", (40, 30, 44))), ot * .6)
    top = (hx * .55 + ox * .45, sh_y + 0.05 * H); bot = (ox, hip_y + (0.19 * H if spec.get("robe") else 0.06 * H)) if not bust else (ox, sh_y + 0.22 * H)
    cap(L, top, bot, tw, C4(jacket), ot)
    bw = tw * .5; ty0 = top[1] + .03 * H
    if spec.get("lapel"): poly(L, [(top[0] - .04 * H, ty0), (top[0], ty0 + .09 * H), (top[0] + .04 * H, ty0)], C4(spec["lapel"]), ot * .4); poly(L, [(top[0] - .012 * H, ty0 + .02 * H), (top[0] + .012 * H, ty0 + .02 * H), (top[0] + .008 * H, ty0 + .18 * H), (top[0] - .008 * H, ty0 + .18 * H)], C4((170, 40, 46)), 0)
    if spec.get("pockets"):
        for sd in (-1, 1): poly(L, [(top[0] + sd * .02 * H, ty0 + .1 * H), (top[0] + sd * .08 * H, ty0 + .1 * H), (top[0] + sd * .08 * H, ty0 + .16 * H), (top[0] + sd * .02 * H, ty0 + .16 * H)], C4(shade(jacket, .82)), ot * .35)
    if spec.get("collar"): poly(L, [(top[0] - .05 * H, ty0 - .01 * H), (top[0], ty0 + .045 * H), (top[0] + .05 * H, ty0 - .01 * H)], C4(spec["collar"]), ot * .4)
    if spec.get("belt"): cv2.line(L, (_i(top[0] - bw * .9), _i(hip_y - .04 * H)), (_i(top[0] + bw * .9), _i(hip_y - .04 * H)), INK, max(2, _i(ot * .8)), cv2.LINE_AA)
    if spec.get("zip", True) and not spec.get("robe"): cv2.line(L, (_i(top[0]), _i(ty0 + .03 * H)), (_i(bot[0]), _i(bot[1] - .06 * H)), C4(shade(jacket, .66)), max(2, _i(.007 * H)), cv2.LINE_AA)
    if spec.get("strap"):
        cv2.line(L, (_i(top[0] - .075 * H), _i(top[1])), (_i(bot[0] + .06 * H), _i(bot[1] - .12 * H)), INK, max(3, _i(.011 * H)), cv2.LINE_AA)
        poly(L, [(bot[0] + .035 * H, bot[1] - .17 * H), (bot[0] + .115 * H, bot[1] - .17 * H), (bot[0] + .115 * H, bot[1] - .1 * H), (bot[0] + .035 * H, bot[1] - .1 * H)], C4((60, 56, 66)), ot * .6)
    L1, L2 = 0.17 * H, 0.16 * H; hands = []
    for i, side in enumerate((-1, 1)):
        a, b = arms[i]; a = math.radians(a * side); b = math.radians(b * side)
        if talk and side == 1: b += math.radians(26 * math.sin(tt * 5 + seed))
        sh = (ox + side * 0.098 * H, sh_y + 0.07 * H); el = (sh[0] + math.sin(a) * L1, sh[1] + math.cos(a) * L1); hd = (el[0] + math.sin(b + a * .25) * L2, el[1] + math.cos(b + a * .25) * L2); hands.append(hd)
        cap(L, sh, el, thin * .95, C4((40, 30, 52)), ot * .5); cap(L, el, hd, thin * .95, C4((40, 30, 52)), ot * .5); ell(L, hd, (.027 * H, .027 * H), C4(skin), ot * .8)
    if hold:
        kind, hand = (hold, 1) if isinstance(hold, str) else hold; prop(L, kind, hands[hand], H, ot, tt)
    if back: ell(L, (hx, hy), (R, R), C4(spec.get("hair_col", (60, 40, 30))), ot * 1.35)
    else: ell(L, (hx, hy), (R, R * 1.0), C4(skin), ot * 1.35)
    hs = spec.get("hair", "bowl"); hcol = spec.get("hair_col", (80, 52, 36)); hc = C4(hcol)
    if hs != "bald" and not back:
        if hs in ("bowl", "short"):
            cv2.ellipse(L, (_i(hx), _i(hy)), (_i(R * 1.02), _i(R * 1.02)), 0, 182, 358, hc, -1, cv2.LINE_AA)
            fr = [(hx - R * 1.0, hy - R * .02), (hx - R * .78, hy + R * .16), (hx - R * .45, hy - R * .05), (hx - R * .1, hy + R * .16), (hx + R * .3, hy - R * .04), (hx + R * .66, hy + R * .15), (hx + R * 1.0, hy - R * .02)]; cv2.fillPoly(L, [np.array(fr, np.int32)], hc, cv2.LINE_AA)
            for k in range(3): cv2.ellipse(L, (_i(hx - R * (.45 - k * .35)), _i(hy - R * .6)), (_i(R * .32), _i(R * .14)), -8 + k * 10, 200, 330, C4(shade(hcol, 1.7) if max(hcol) < 150 else shade(hcol, .8)), max(2, _i(R * .06)), cv2.LINE_AA)
        elif hs == "curly":
            for k in range(11): a_ = math.radians(180 + k * 18); cv2.circle(L, (_i(hx + math.cos(a_) * R * .95), _i(hy + math.sin(a_) * R * .95)), _i(R * .38), hc, -1, cv2.LINE_AA)
            cv2.ellipse(L, (_i(hx), _i(hy - R * .25)), (_i(R * .98), _i(R * .6)), 0, 180, 360, hc, -1, cv2.LINE_AA)
        elif hs == "bun":
            cv2.ellipse(L, (_i(hx), _i(hy)), (_i(R * 1.02), _i(R * 1.02)), 0, 182, 358, hc, -1, cv2.LINE_AA); cv2.circle(L, (_i(hx), _i(hy - R * 1.12)), _i(R * .32), hc, -1, cv2.LINE_AA); cv2.circle(L, (_i(hx), _i(hy - R * 1.12)), _i(R * .32), INK, max(2, _i(ot * .8)), cv2.LINE_AA)
    ell(L, (hx, hy), (R, R), None, ot * 1.35)
    if not back:
        fx = hx + look * 0.05 * H; eo = 0.06 * H; ey = hy + 0.012 * H; er = max(2.2, 0.0185 * H); blink = abs((tt + seed * 0.7) % 3.3 - 1.1) < 0.07; lw = max(3, _i(ot * .95))
        for sd in (-1, 1):
            ex = fx + sd * eo
            if expr in ("shock", "scared"): ell(L, (ex, ey), (er * 2.0, er * 2.3), C4((255, 255, 255)), ot * .75); cv2.circle(L, (_i(ex + look * er * .8), _i(ey)), _i(er * .95), INK, -1, cv2.LINE_AA)
            elif expr in ("smug", "sleep") or blink: cv2.line(L, (_i(ex - er * 2.4), _i(ey)), (_i(ex + er * 2.4), _i(ey)), INK, lw, cv2.LINE_AA)
            elif expr in ("happy", "laugh"): cv2.ellipse(L, (_i(ex), _i(ey + er)), (_i(er * 2.1), _i(er * 1.8)), 0, 195, 345, INK, lw, cv2.LINE_AA)
            else: ell(L, (ex, ey), (er * 1.0, er * 1.55), INK)
            bt = {"worried": -.55 * sd, "scared": -.6 * sd, "smug": .5 * sd, "angry": .6 * sd, "think": (.4 if sd > 0 else -.1)}.get(expr, 0.0); byy = ey - (0.066 if expr not in ("shock", "scared") else 0.1) * H
            cv2.line(L, (_i(ex - er * 3.0), _i(byy + bt * er * 2.6)), (_i(ex + er * 3.0), _i(byy - bt * er * 2.6)), INK, max(3, _i(ot * 1.15)), cv2.LINE_AA)
        my = hy + 0.09 * H; mw = 0.052 * H
        if talk or expr == "talk": op = 0.017 * H + 0.028 * H * abs(math.sin(tt * 12 + seed)); ell(L, (fx, my), (mw * .75, op), C4((70, 34, 54)), ot * .85)
        elif expr in ("grin", "laugh"): poly(L, [(fx - mw, my - .016 * H), (fx + mw, my - .016 * H), (fx + mw * .8, my + .04 * H), (fx - mw * .8, my + .04 * H)], C4((250, 248, 244)), ot * .8)
        elif expr in ("shock", "scared"): ell(L, (fx, my + .012 * H), (.02 * H, .026 * H), C4((70, 34, 54)), ot * .6)
        elif expr == "worried": cv2.ellipse(L, (_i(fx), _i(my + .03 * H)), (_i(mw * .8), _i(.017 * H)), 0, 190, 350, INK, lw, cv2.LINE_AA)
        elif expr == "smug": cv2.ellipse(L, (_i(fx + .014 * H), _i(my)), (_i(mw), _i(.02 * H)), 0, 10, 160, INK, lw, cv2.LINE_AA)
        elif expr == "angry": poly(L, [(fx - mw * .8, my + .035 * H), (fx + mw * .8, my + .035 * H), (fx + mw * .6, my), (fx - mw * .6, my)], C4((250, 248, 244)), ot * .7)
        elif expr == "happy": cv2.ellipse(L, (_i(fx), _i(my - .006 * H)), (_i(mw * .9), _i(.03 * H)), 0, 10, 170, INK, lw, cv2.LINE_AA)
        else: cv2.line(L, (_i(fx - mw * .8), _i(my)), (_i(fx + mw * .8), _i(my)), INK, lw, cv2.LINE_AA)
        if spec.get("stache"): ell(L, (fx, my - .028 * H), (.062 * H, .016 * H), C4((54, 38, 32)), 0)
        if spec.get("glasses") == "round":
            for sd in (-1, 1): ell(L, (fx + sd * eo, ey), (.05 * H, .05 * H), C4((250, 252, 255)), max(3, ot * .9)); ell(L, (fx + sd * eo, ey), (er * 1.0, er * 1.5), INK)
            cv2.line(L, (_i(fx - eo + .05 * H), _i(ey)), (_i(fx + eo - .05 * H), _i(ey)), INK, max(2, _i(ot * .7)), cv2.LINE_AA)
    if spec.get("hat"): hat3(L, spec["hat"], hx, hy, R, spec.get("hat_col", (110, 80, 50)), ot)
    a = L[..., 3].astype(np.float32) / 255.0; rgb = L[..., :3].astype(np.float32)
    amb = np.minimum(np.asarray(amb, np.float32), 1.3); amb = amb / (1 + 0.28 * amb) * 1.28
    xs = (np.arange(LW, dtype=np.float32) - ox) / (0.2 * H); side = np.clip(-xs * rimside, -1, 1)[None, :, None] * 0.5 + 0.5
    rgb = rgb * (1.0 - 0.2 * side) * amb[::-1][None, None, :]
    d = max(2, _i(0.011 * H)); shifted = np.roll(a, -d * rimside, axis=1); rim = np.clip(a - shifted, 0, 1); rim = cv2.GaussianBlur(rim, (0, 0), max(.8, d * .3))[..., None]
    rgb = rgb + rim * np.minimum(np.array(rimcol[:3], np.float32), 200)[None, None, :] * .55
    if ret_layer: return np.dstack([np.clip(rgb, 0, 255).astype(np.uint8), (a * 255).astype(np.uint8)]), ox, oy
