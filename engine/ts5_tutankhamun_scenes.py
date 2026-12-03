"""Tutankhamun v4 - OpenGL scenes (per-pixel lights, shadows, fog, DOF, god-rays)."""
import sys; sys.path.insert(0, '.')
from r3 import *; from studio.core import finish, C as _C; import tex as T
_C.W = W; _C.H = H
WARM = (255, 170, 80); GOLD = (255, 205, 110); COOL = (110, 150, 235)
SPEC = {
 "carter":   dict(jacket=(186, 150, 100), hair="short", hair_col=(74, 50, 36), stache=True, hat="fedora", hat_col=(130, 96, 60), skin=(252, 244, 230), pants=(60, 46, 50), pockets=True, strap=True, collar=(216, 196, 156)),
 "carnarvon": dict(jacket=(46, 48, 66), lapel=(206, 206, 216), hair="short", hair_col=(120, 118, 120), stache=True, hat="top", hat_col=(40, 40, 46), skin=(252, 244, 230), pants=(36, 36, 46)),
 "worker":   dict(jacket=(240, 236, 224), robe=True, hair="bald", hat="turban", hat_col=(240, 236, 224), skin=(236, 196, 158), stache=True, zip=False, collar=(206, 196, 176), pants=(70, 54, 56)),
 "worker2":  dict(jacket=(210, 190, 156), robe=True, hair="bald", hat="turban", hat_col=(196, 60, 54), skin=(222, 178, 140), zip=False, collar=(190, 170, 140), pants=(70, 54, 56)),
 "doyle":    dict(jacket=(112, 92, 70), hair="short", hair_col=(176, 176, 182), stache=True, glasses="round", skin=(252, 244, 230), pants=(60, 50, 46), pockets=True, collar=(236, 232, 220)),
 "doctor":   dict(jacket=(238, 240, 246), hair="short", hair_col=(40, 34, 30), glasses="round", skin=(246, 230, 214), pants=(60, 60, 80), pockets=True, collar=(190, 200, 220)),
 "newsboy":  dict(jacket=(140, 104, 72), hair="short", hair_col=(60, 40, 30), hat="cap", hat_col=(86, 90, 118), skin=(252, 244, 230), pants=(70, 62, 80), pockets=True, collar=(220, 210, 190)),
 "oldcarter": dict(jacket=(130, 104, 82), hair="short", hair_col=(210, 210, 214), stache=True, glasses="round", skin=(252, 244, 230), pants=(70, 60, 56), pockets=True, collar=(226, 210, 184)),
 "analyst":  dict(jacket=(240, 242, 246), hair="curly", hair_col=(30, 24, 22), glasses="round", skin=(214, 168, 130), pants=(60, 62, 90), pockets=True, collar=(200, 210, 230)),
 "lord_bed": dict(jacket=(240, 236, 226), hair="short", hair_col=(150, 146, 146), stache=True, skin=(252, 242, 230), hat="nightcap", hat_col=(236, 226, 216)),
}
_c = {}
def cached(k, fn):
    if k not in _c: _c[k] = fn()
    return _c[k]
def ease(t): return sm(t)
def orb(S, u, d, a, h, fov, ty=1.25, roll=(0, 0), lat=(0, 0)):
    dd = lerp(d[0], d[1], u); aa = math.radians(lerp(a[0], a[1], u)); hh = lerp(h[0], h[1], u)
    return Cam((S[0] + dd * math.sin(aa), hh, S[2] - dd * math.cos(aa)), (S[0] + lerp(lat[0], lat[1], u), ty, S[2]), roll=lerp(roll[0], roll[1], u), fov=lerp(fov[0], fov[1], u))
def put(sc, who, pos, Hh=1.74, **pose): sc.char(pos, Hh, SPEC[who], **pose)
def grade(fr, p, tt, tint=(1, 1, 1), bloom=0.1, vstr=0.5, sat=1.15):
    out = finish(fr, bloom, tint, vstr, sat, 0.012); g = p.get("ghost")
    if g and tt < 0.4:
        a = 1 - tt / 0.4; prev = SHOTS[g[0]](g[2], g[3], g[1], _ghost=True); out = cv2.addWeighted(prev, a, out, 1 - a, 0)
    return out
def lantern(sc, pos, tt, col=WARM, k=1.0, rng=10.0):
    f = 1 + .08 * math.sin(tt * 17 + pos[0]) + .05 * math.sin(tt * 29)
    sc.light(pos, col, 1.3 * k * f, rng); sc.glow(pos, 1.0 * k, col, .3 * f); sc.glow(pos, .2, (255, 244, 214), .6); sc.sphere((pos[0], pos[1] - .02, pos[2]), .07, (255, 230, 170), emit=(255, 220, 150), shadow=False)
def room(sc, w, h, d, ftex, wtex, ceil=(40, 30, 28), z0=-2.0, wtex2=None, fuv=3.0):
    sc.quad([(-w, 0, z0), (w, 0, z0), (w, 0, d), (-w, 0, d)], (255,) * 3, ftex, uvs=(fuv * 2, fuv * (d - z0) / (2 * w) * 2))
    sc.quad([(-w, 0, d), (w, 0, d), (w, h, d), (-w, h, d)], (255,) * 3, wtex2 if wtex2 is not None else wtex, uvs=(w, h / 2))
    sc.quad([(-w, 0, z0), (-w, 0, d), (-w, h, d), (-w, h, z0)], (255,) * 3, wtex, uvs=((d - z0) / 2, h / 2)); sc.quad([(w, 0, d), (w, 0, z0), (w, h, z0), (w, h, d)], (255,) * 3, wtex, uvs=((d - z0) / 2, h / 2))
    sc.quad([(-w, h, z0), (-w, h, d), (w, h, d), (w, h, z0)], ceil, None)
def out(fr, tt, dur): return fr

def pyramid(sc, c, base, hgt, col, tex=None):
    cx, cy, cz = c; b = base / 2; apex = (cx, cy + hgt, cz); P = [(cx - b, cy, cz - b), (cx + b, cy, cz - b), (cx + b, cy, cz + b), (cx - b, cy, cz + b)]
    for i in range(4): sc.quad([P[i], P[(i + 1) % 4], apex, apex], col, tex, uvs=(6, 6))


# ------------------------------------------------------------------ set dressing (props give the sets the lived-in detail the references have)
def crate(sc, x, z, s=1.0, y=0.0, col=(255, 255, 255)): sc.box((x, y + .3 * s, z), (.6 * s, .6 * s, .6 * s), col, cached("crateT", lambda: T.crate()))
def vase(sc, x, z, h=1.0, col=(214, 150, 74), y=0.0):
    sc.cyl((x, y + h * .32, z), .24 * h, h * .64, col, top_r=.15 * h, spec=.5, seg=16); sc.cyl((x, y + h * .74, z), .11 * h, h * .2, col, spec=.5, seg=16); sc.cyl((x, y + h * .87, z), .17 * h, .04 * h, shade_c(col, .8), seg=16)
def shade_c(c, k): return tuple(int(max(0, min(255, v * k))) for v in c)
def stool(sc, x, z, h=.42, col=(150, 100, 64)):
    sc.cyl((x, h, z), .24, .06, col, seg=14)
    for dx, dz in ((.14, .14), (-.14, .14), (.14, -.14), (-.14, -.14)): sc.cyl((x + dx, h / 2, z + dz), .022, h, shade_c(col, .7), seg=6)
def table(sc, x, z, w=1.6, d=.8, h=.75, col=(130, 88, 56), tex=None):
    sc.box((x, h, z), (w, .06, d), col, tex)
    for dx, dz in ((w / 2 - .06, d / 2 - .06), (-w / 2 + .06, d / 2 - .06), (w / 2 - .06, -d / 2 + .06), (-w / 2 + .06, -d / 2 + .06)): sc.box((x + dx, h / 2, z + dz), (.07, h, .07), shade_c(col, .8))
def chair(sc, x, z, h=.45, col=(120, 72, 52), back=True):
    sc.box((x, h, z), (.5, .06, .5), col)
    for dx, dz in ((.2, .2), (-.2, .2), (.2, -.2), (-.2, -.2)): sc.box((x + dx, h / 2, z + dz), (.05, h, .05), shade_c(col, .75))
    if back: sc.box((x, h + .42, z + .22), (.5, .75, .05), col)
def shelf(sc, x, z, w=2.0, h=2.4, ry=0, face_z=-1.0, tex=None):
    bk = tex if tex is not None else cached("books", lambda: T.books(256, 256))
    sc.box((x, h / 2, z), (w, h, .45), (92, 58, 42)); sc.quad([(x - w / 2 + .05, .1, z + face_z * .23), (x + w / 2 - .05, .1, z + face_z * .23), (x + w / 2 - .05, h - .1, z + face_z * .23), (x - w / 2 + .05, h - .1, z + face_z * .23)], (255,) * 3, bk, uvs=(1, 1), shadow=False)
def rug(sc, x, z, w=3.0, d=2.4, col=(120, 34, 40)): sc.quad([(x - w / 2, .02, z - d / 2), (x + w / 2, .02, z - d / 2), (x + w / 2, .02, z + d / 2), (x - w / 2, .02, z + d / 2)], (255,) * 3, cached("rugT" + str(col), lambda: T.rug(256, 256, col)), uvs=(w / 1.5, d / 1.5), shadow=False)
def wall_torch(sc, x, y, z, tt, side=1):
    f = 1 + .12 * math.sin(tt * 19 + x) + .07 * math.sin(tt * 31); sc.cyl((x, y, z), .035, .4, (70, 50, 36), seg=6); sc.sphere((x, y + .26, z), .09 * f, (255, 170, 60), ry=.15 * f, emit=(255, 150, 40), shadow=False)
    sc.light((x - .4 * side, y + .3, z), (255, 160, 70), 1.0 * f, 6); sc.glow((x, y + .28, z), .7, (255, 150, 60), .35 * f)
def palm(sc, x, z, h=4.0, ry=0):
    sc.cyl((x, h / 2, z), .12, h, (120, 88, 56), top_r=.08, seg=8)
    for k in range(8):
        a = math.radians(k * 45 + ry); dx, dz = math.cos(a), math.sin(a); P = [(x, h, z), (x + dx * 1.5 - dz * .25, h + .2, z + dz * 1.5 + dx * .25), (x + dx * 2.6, h - .7, z + dz * 2.6), (x + dx * 1.5 + dz * .25, h + .2, z + dz * 1.5 - dx * .25)]
        sc.quad(P, (70, 140, 62), None, shadow=False)
def sarcophagus(sc, x, z, col=(220, 170, 60)):
    gt = cached("goldtex", lambda: T.grad(128, 128, [(0, (255, 214, 104)), (1, (196, 134, 44))])); sc.box((x, .45, z), (1.0, .9, 2.2), (255,) * 3, gt, spec=.5); sc.box((x, 1.0, z), (.9, .25, 2.0), (230, 190, 80), spec=.5); sc.sphere((x, 1.2, z - .75), .3, (80, 130, 210), spec=.4)

def stage_chars(sc, items, tt):
    for it in items: put(sc, it[0], it[1], **it[2])

# ------------------------------------------------------------------ valley / dig
def valley_scene(tm, tt, dig=False):
    sc = Scene3D(); rs = np.random.RandomState(4)
    cfg = {"dusk": dict(sky=((52, 58, 132), (244, 138, 96), (150, 90, 90)), amb=(.62, .5, .5), fog=((226, 140, 110), 30, 150, .8), sun=(255, 150, 90), sd=(-.55, -.22, -.8), si=1.25, sand=((224, 160, 108), (184, 118, 86)), cliff=(190, 118, 90)),
           "day": dict(sky=((70, 140, 224), (200, 224, 244), (200, 180, 140)), amb=(.7, .68, .66), fog=((214, 204, 184), 40, 160, .7), sun=(255, 244, 214), sd=(-.35, -.8, -.5), si=1.2, sand=((236, 190, 130), (206, 160, 104)), cliff=(214, 170, 124)),
           "night": dict(sky=((6, 10, 34), (28, 38, 90), (12, 14, 36)), amb=(.28, .33, .52), fog=((22, 30, 74), 30, 140, .75), sun=(120, 150, 255), sd=(.5, -.6, -.6), si=.9, sand=((70, 78, 130), (44, 50, 96)), cliff=(66, 76, 130)),
           "dawn": dict(sky=((70, 82, 156), (252, 176, 134), (176, 112, 96)), amb=(.52, .46, .54), fog=((230, 156, 124), 30, 150, .8), sun=(255, 186, 126), sd=(-.7, -.18, -.65), si=1.2, sand=((216, 152, 112), (172, 112, 92)), cliff=(190, 124, 112))}[tm]
    sc.sky = cfg["sky"]; sc.amb = V(*cfg["amb"]); sc.fog = (V(*cfg["fog"][0]), cfg["fog"][1], cfg["fog"][2], cfg["fog"][3]); sc.sunlight(cfg["sd"], cfg["sun"], cfg["si"], (0, 0, 10), 22, 40)
    def hf(x, z):
        wall = max(0.0, abs(x) - 9.0 - 2.0 * math.sin(z * .13)); return wall ** 1.4 * .3 * (1 + .3 * math.sin(z * .21 + x * .3)) + .15 * math.sin(x * .9) * math.sin(z * .7)
    g_mid = cached("terr_mid", lambda: terrain_geo(-9, 9, -14, 150, 8, 82, hf, 0.18)); g_l = cached("terr_l", lambda: terrain_geo(-70, -9, -14, 150, 30, 82, hf, 0.05)); g_r = cached("terr_r", lambda: terrain_geo(9, 70, -14, 150, 30, 82, hf, 0.05))
    sand_t = cached("sand_" + tm, lambda: T.sand(512, 512, cfg["sand"][0], cfg["sand"][1])); cl_t = cached("sandstrata_" + tm, lambda: T.strata(256, 256, cfg["cliff"], 3))
    sc.mesh(g_mid, (255,) * 3, sand_t); sc.mesh(g_l, (255,) * 3, cl_t); sc.mesh(g_r, (255,) * 3, cl_t)
    pt = cached("pyr_" + tm, lambda: T.stone(256, 256, cfg["sand"][0], 3, 14, 6, (cfg["sand"][1]))); pyramid(sc, (-26, 0, 140), 70, 48, tuple(int(c * .92) for c in cfg["sand"][0]), pt); pyramid(sc, (30, 0, 160), 56, 36, tuple(int(c * .85) for c in cfg["sand"][0]), pt)
    sx, sy = cfg["sd"][0], cfg["sd"][1]; sc.glow((-sx * 120, max(6, -sy * 60 + 6) if tm != "night" else 70, 120), 34 if tm != "night" else 14, cfg["sun"], 1.0, ray=(tm != "night"))
    for (x, z, s_) in ((-5.5, 8, 1.0), (5.2, 12, .9), (-3.2, 16, .8), (4.0, 5.5, .8)):
        sc.prism((x, .95 * s_, z), 2.4 * s_, 1.9 * s_, 2.8 * s_, 1.1 * s_, (214, 200, 172) if tm != "night" else (120, 130, 180)); sc.box((x, .6 * s_, z - 1.45 * s_), (.9 * s_, 1.2 * s_, .06), (50, 38, 34))
        if tm in ("dusk", "night", "dawn"): sc.light((x, 1.0, z - 1.6), WARM, .7, 5); sc.glow((x, 1.0, z - 1.5), .7, WARM, .4)
    for k in range(10): sc.box((rs.uniform(-9, 9), .3, rs.uniform(14, 60)), (rs.uniform(.5, 1.6),) * 3, tuple(int(c * rs.uniform(.8, 1.1)) for c in cfg["sand"][1]))
    for (x, z) in ((-7.5, 5), (7.8, 9), (-8, 14), (8, 20)): palm(sc, x, z, 4.2 + (x % 1), x * 30)
    for (x, z) in ((-2.4, 10.5), (2.8, 14.5), (-4.4, 6.0)): crate(sc, x, z, 1.0); crate(sc, x + .7, z + .2, .8)
    if dig:
        st = cached("sandstep", lambda: T.stone(128, 64, (230, 196, 142), 4, 2, 2)); sc.quad([(-1.5, .03, 5.0), (1.5, .03, 5.0), (1.5, .03, 8.6), (-1.5, .03, 8.6)], (40, 26, 28))
        for i in range(5): sc.box((0, .12 + i * .01, 5.5 + i * .55), (2.3 - i * .12, .22, .5), (244 - i * 10, 210 - i * 10, 152 - i * 8), st)
        for k in range(8): sc.box((-2.2 - k * .55, .28, 6 + (k % 3) * .6), (.8, .55, .7), cfg["sand"][1])
    return sc

def shot_valley(tt, dur, p, _ghost=False):
    tm = p.get("time", "dusk"); u = ease(tt / max(dur, .1)); sc = valley_scene(tm, tt)
    if p.get("walkers", True):
        put(sc, "carter", (0.0, 0, 8.4 - u * 3), walk=tt * 6, pose="hold", hold="brush", look=.2, expr="happy", seed=0)
        put(sc, "worker", (-1.6, 0, 7.4 - u * 3), walk=tt * 6 + 1.3, pose="hold", hold="shovel", look=.2, seed=1); put(sc, "worker2", (1.6, 0, 7.9 - u * 3), walk=tt * 6 + 2.6, pose="hold", hold="basket", look=.2, seed=2)
        put(sc, "carnarvon", (.4, 0, 10.0 - u * 3), walk=tt * 6 + 3.9, pose="hold", hold="cane", look=-.2, seed=3)
    else:
        put(sc, "carter", (-1.2, 0, 6.0), pose="stand", look=.3, expr="smug", seed=0); put(sc, "worker", (1.2, 0, 6.5), pose="hold", hold="shovel", expr="happy", seed=1)
    cam = orb((0, 1.2, 7.0), u, (13, 6.0), (-28, 18), (8.0, 1.6), (72, 58), ty=1.3, roll=(4, -2))
    fr = sc.render(cam, tt, focus=11, dof=.35, rays=1.0); return fr if _ghost else grade(fr, p, tt, (1.03, .99, .98))

def shot_dig(tt, dur, p, _ghost=False):
    u = ease(tt / max(dur, .1)); sc = valley_scene("dawn", tt, dig=True)
    put(sc, "worker", (-1.5, 0, 4.4), look=.6, expr="shock", talk=True, pose="point", seed=3); put(sc, "worker2", (1.5, 0, 4.7), look=-.6, pose="hold", hold="shovel", expr="happy", seed=5)
    put(sc, "carter", (lerp(5, 1.9, u), 0, lerp(2.6, 3.4, u)), walk=tt * 7, pose="wave", look=-.5, expr="shock", seed=7)
    cam = orb((0, 1.0, 4.2), u, (7.5, 3.4), (42, -12), (4.8, 1.3), (66, 56), ty=1.0, roll=(-5, 3))
    fr = sc.render(cam, tt, focus=6.5, dof=.4, rays=1.0); return fr if _ghost else grade(fr, p, tt, (1.04, 1, .96))

# ------------------------------------------------------------------ corridor / door / stairs
def corridor(tt, length=9.0, w=2.8, h=3.0, door=True):
    sc = Scene3D(); sc.amb = V(.26, .26, .38); sc.fog = (V(10, 10, 20), 6, 26, .8); sc.sky = ((8, 8, 16),) * 3
    st = cached("stone_c", lambda: T.stone(256, 256, (140, 118, 104), 7, 6, 3)); fl = cached("stone_f", lambda: T.tiles(256, 256, (132, 110, 92), (118, 98, 82), 4, (80, 62, 54)))
    sc.quad([(-w, 0, -3), (w, 0, -3), (w, 0, length), (-w, 0, length)], (255,) * 3, fl, uvs=(4, length)); sc.quad([(-w, 0, -3), (-w, 0, length), (-w, h, length), (-w, h, -3)], (255,) * 3, st, uvs=(length / 1.5, 2.2))
    sc.quad([(w, 0, length), (w, 0, -3), (w, h, -3), (w, h, length)], (255,) * 3, st, uvs=(length / 1.5, 2.2)); sc.quad([(-w, h, -3), (-w, h, length), (w, h, length), (w, h, -3)], (255,) * 3, st, uvs=(4, length / 1.5))
    for z in (1.2, 4.0, 6.8):
        for sd in (-1, 1): sc.box((sd * (w - .15), 1.5, z), (.3, 3.0, .35), (150, 126, 108))
    if door:
        pl = cached("plaster", lambda: T.noise(256, 256, (190, 160, 124), 8, 2)); sc.quad([(-w + .3, 0, length), (w - .3, 0, length), (w - .3, h - .25, length), (-w + .3, h - .25, length)], (255,) * 3, pl)
        for (x, y) in ((-.9, 2.0), (.9, 2.0), (0, 1.55), (-1.1, .9), (1.1, .9)): sc.cyl((x, y, length - .04), .14, .07, (130, 76, 52), seg=10, axis=2, shadow=False)
        sc.box((0, 1.4, length - .12), (.03, 2.7, .05), (80, 56, 40)); vase(sc, -2.0, 6.6, .9); vase(sc, 2.1, 7.0, .8, (180, 130, 70)); crate(sc, 2.0, 4.0, .9); wall_torch(sc, -w + .1, 1.9, 5.5, tt, 1); wall_torch(sc, w - .1, 1.9, 2.5, tt, -1)
    return sc
def shot_door(tt, dur, p, _ghost=False):
    u = ease(tt / max(dur, .1)); peek = p.get("peek", False); sc = corridor(tt, 9.0, 2.8, 3.0)
    sc.light((-0.2, 1.5, 4.5), (255, 176, 84), .8, 6); sc.light((0, 2.4, -1.0), (90, 130, 230), .6, 10); sc.sunlight((.3, -.35, .85), (255, 190, 110), .8, (0, 1.4, 5), 5, 12)
    if peek:
        sc.light((0, 1.7, 8.6), (255, 214, 110), .9 * (.6 + .6 * u), 6); sc.glow((0, 1.7, 8.8), .4 + .5 * u, (255, 214, 110), .5, ray=True); sc.shaft((0, 1.7, 8.9), (0, .1, 3.0), .1, .9 + .7 * u, (255, 220, 140), .4)
    put(sc, "carter", (-0.45, 0, 4.7), pose="hold", hold=("lantern", 1), expr="shock" if peek else "worried", look=.7, seed=1)
    put(sc, "carnarvon", (0.95, 0, 5.2), look=-.5, pose="think", hold=("cane", 0), expr="worried", seed=2); put(sc, "worker", (-1.4, 0, 6.0), look=.5, pose="hold", hold=("torch", 1), seed=3)
    if peek: cam = Cam((lerp(.2, .15, u), 1.6, lerp(1.0, 6.2, u)), (0, 1.7, 9), roll=lerp(1.5, -1.5, u), fov=lerp(64, 46, u))
    else: cam = orb((-.2, 1.3, 4.9), u, (2.7, 2.0), (-40, 22), (1.7, 1.5), (64, 54), ty=1.35, roll=(-3, 2))
    fr = sc.render(cam, tt, focus=4.5 if not peek else None, dof=.4, rays=1.0, bloom=.25); return fr if _ghost else grade(fr, p, tt, (1.03, .98, .96))

def shot_stairs(tt, dur, p, _ghost=False):
    u = ease(tt / max(dur, .1)); sc = Scene3D(); sc.amb = V(.2, .2, .32); sc.fog = (V(10, 10, 20), 5, 24, .8); sc.sky = ((8, 8, 16),) * 3
    st = cached("stone_c", lambda: T.stone(256, 256, (140, 118, 104), 7, 6, 3)); stp = cached("stone_s", lambda: T.stone(128, 128, (166, 140, 108), 2, 2, 2)); n = 13; sh = .34; sd = .8; w = 1.6; zend = n * sd; yb = -n * sh
    for i in range(n): sc.box((0, -i * sh - sh * 1.5, i * sd + sd / 2), (w * 2, sh * 3, sd), (255,) * 3, stp, uvs=1.0)
    sc.quad([(-w, 3, 0), (-w, 3 + yb, zend), (-w, yb, zend), (-w, 0, 0)], (255,) * 3, st, uvs=(8, 1.5)); sc.quad([(w, 0, 0), (w, yb, zend), (w, 3 + yb, zend), (w, 3, 0)], (255,) * 3, st, uvs=(8, 1.5)); sc.quad([(-w, 3, 0), (w, 3, 0), (w, 3 + yb, zend), (-w, 3 + yb, zend)], (255,) * 3, st, uvs=(2, 8))
    sc.quad([(-w, yb, zend), (w, yb, zend), (w, yb + 2.8, zend), (-w, yb + 2.8, zend)], (255,) * 3, cached("plaster2", lambda: T.noise(256, 256, (180, 150, 112), 8, 2)))
    for i in (3, 7, 10): wall_torch(sc, -w + .1, -i * sh + 1.7, i * sd, tt, 1)
    f = 1 + .06 * math.sin(tt * 19); sc.light((0, yb + 1.4, zend - 1.5), (255, 186, 90), 1.5 * f, 8); sc.light((0, 2.6, -1), (90, 120, 230), .5, 12); sc.glow((0, yb + 1.4, zend - .3), 1.4, (255, 190, 90), .5 * f, ray=True); sc.shaft((0, yb + 1.4, zend - .2), (0, yb + .1, zend - 6), .2, 1.1, (255, 214, 140), .35)
    for k, (who, i, dx, pz, hd) in enumerate((("carter", 5.2, -.5, "hold", ("lantern", 1)), ("worker", 6.2, .55, "hold", ("torch", 1)), ("carnarvon", 4.2, .4, "stand", ("cane", 1)))):
        z = (i + u * 1.2) * sd; put(sc, who, (dx, -(i + u * 1.2) * sh, z), walk=tt * 4 + k, look=0, pose=pz, hold=hd, seed=k)
    zc = lerp(.6, 6.4, u) * sd; cam = Cam((.3 * math.sin(tt * .9), -zc / sd * sh + 1.9, zc - 1.2), (0, -(zc / sd + 3) * sh + 1.2, zc + 6), roll=lerp(-5, 4, u), fov=lerp(76, 58, u))
    fr = sc.render(cam, tt, focus=6.0, dof=.4, rays=1.0, bloom=.25); return fr if _ghost else grade(fr, p, tt, (1.02, .98, .96))

# ------------------------------------------------------------------ golden chamber (+ mask)
def chamber_scene(tt, v="gold"):
    sc = Scene3D(); sc.amb = V(.42, .33, .3); sc.fog = (V(30, 18, 14), 8, 34, .55); sc.sky = ((20, 12, 10),) * 3; f = 1 + .06 * math.sin(tt * 13) + .04 * math.sin(tt * 23)
    hw = cached("hiero_w", lambda: T.hiero(512, 256, (190, 140, 78))); fl = cached("gfloor", lambda: cv2.GaussianBlur(T.tiles(256, 256, (120, 88, 66), (108, 78, 60), 6, (84, 60, 48)), (0, 0), 1.2)); fig = cached("figs", lambda: T.figures_wall(512, 256))
    W_, Hh, Dp = 7.0, 4.6, 18.0; room(sc, W_, Hh, Dp, fl, hw, (50, 34, 28), -2.0, wtex2=fig, fuv=3.0)
    gold = (236, 184, 66); gt = cached("goldtex", lambda: T.grad(128, 128, [(0, (255, 214, 104)), (1, (196, 134, 44))]))
    sc.box((0, 1.5, 13.6), (4.0, 3.0, 3.2), (190, 170, 150), gt, spec=.5, shin=40); sc.box((0, 3.2, 13.6), (4.4, .4, 3.6), (200, 180, 160), gt, spec=.5, shin=40)
    for x in (-1.3, 0, 1.3): sc.box((x, 1.4, 11.97), (1.0, 2.2, .06), (214, 160, 56), spec=.6)
    for sx in (-3.9, 3.9):
        sc.cyl((sx, 1.0, 8.5), .45, 2.0, (24, 22, 28), seg=14); sc.sphere((sx, 2.3, 8.5), .42, (30, 28, 32)); sc.cyl((sx, 1.7, 8.5), .55, .3, (255,) * 3, gt, seg=14, spec=.8)
    for (x, z, c) in ((-3, 5.5, 1.0), (3.1, 6.2, .8), (-2.2, 10.6, .9), (2.4, 10.2, .7)): sc.box((x, .4 * c, z), (1.2 * c, .8 * c, .9 * c), (255,) * 3, gt, spec=.7)
    for (x, z, h) in ((-1.6, 9.2, 1.2), (1.6, 9.6, 1.1), (-5, 12.5, 1.4), (5, 12.0, 1.3), (-5.5, 6.0, 1.0), (5.5, 4.0, 1.1), (-2.6, 3.8, .9), (2.8, 3.2, .8)): vase(sc, x, z, h, (214, 150, 74))
    for k in range(9): crate(sc, -6.2 + (k % 3) * .7, 9.5 + (k // 3) * .7, .9)
    for k in range(6): sc.box((5.6, .15 + k * .08, 6.0 + k * .45), (1.2, .12, .4), (222, 176, 80), cached('goldtex', lambda: T.grad(128, 128, [(0, (255, 214, 104)), (1, (196, 134, 44))])), spec=.6)
    sarcophagus(sc, 0, 7.4 if v == "treasure" else 15.2); wall_torch(sc, -W_ + .15, 2.2, 4.0, tt, 1); wall_torch(sc, W_ - .15, 2.2, 8.0, tt, -1); wall_torch(sc, -W_ + .15, 2.2, 12.0, tt, 1)
    if v == "treasure":
        rs = np.random.RandomState(5)
        for k in range(26): sc.box((rs.uniform(-3, 3), .22, rs.uniform(3.5, 11)), (rs.uniform(.3, .75),) * 3, (255,) * 3 if k % 3 else (60, 100, 200), gt if k % 3 else None, spec=.7)
    sc.light((0, 2.2, 11.2), (255, 190, 90), .7 * f, 12); sc.light((0, 3.8, 5.0), (255, 170, 80), .35, 9); sc.glow((0, 2.0, 12.0), 3.0, (255, 190, 70), .2 * f, ray=True); sc.sunlight((.05, -.5, -.85), (255, 200, 110), .5, (0, 1.5, 8), 10, 16)
    return sc, f
def mask_tex():
    h, w = 800, 600; im = np.zeros((h, w, 3), np.uint8); im[:] = (22, 16, 26); cx, cy = w // 2, 330
    cv2.fillPoly(im, [np.array([(cx - 160, cy - 40), (cx - 110, cy - 280), (cx + 110, cy - 280), (cx + 160, cy - 40), (cx + 200, cy + 250), (cx - 200, cy + 250)])], (66, 170, 214))
    for k in range(-5, 6): x = cx + k * 28; cv2.line(im, (x, cy - 270), (x + k * 3, cy + 240), (170, 76, 40) if k % 2 == 0 else (110, 206, 240), 11)
    cv2.ellipse(im, (cx, cy + 10), (92, 124), 0, 0, 360, (96, 196, 238), -1); cv2.ellipse(im, (cx, cy + 10), (92, 124), 0, 0, 360, (28, 24, 34), 5, cv2.LINE_AA)
    for sx in (-1, 1):
        cv2.ellipse(im, (cx + sx * 38, cy - 16), (29, 12), 0, 0, 360, (240, 240, 240), -1); cv2.ellipse(im, (cx + sx * 38, cy - 16), (29, 12), 0, 0, 360, (28, 24, 34), 5, cv2.LINE_AA)
        cv2.circle(im, (cx + sx * 38, cy - 16), 9, (24, 22, 24), -1); cv2.line(im, (cx + sx * 62, cy - 16), (cx + sx * 100, cy - 8), (28, 24, 34), 6); cv2.line(im, (cx + sx * 20, cy - 44), (cx + sx * 64, cy - 46), (170, 76, 40), 10)
    cv2.line(im, (cx, cy - 8), (cx - 6, cy + 44), (40, 90, 150), 5); cv2.line(im, (cx - 24, cy + 70), (cx + 24, cy + 70), (28, 24, 34), 7)
    cv2.fillPoly(im, [np.array([(cx - 24, cy + 128), (cx + 24, cy + 128), (cx + 18, cy + 250), (cx - 18, cy + 250)])], (170, 76, 40))
    for k in range(4): cv2.ellipse(im, (cx, cy + 150 + k * 20), (250 - k * 26, 60 - k * 6), 0, 8, 172, (170, 76, 40) if k % 2 == 0 else (110, 206, 240), 12, cv2.LINE_AA)
    return im
def shot_mask(tt, dur, p, _ghost=False):
    u = ease(tt / max(dur, .1)); sc = Scene3D(); sc.amb = V(.5, .46, .46); sc.sky = ((12, 8, 18),) * 3; sc.fog = (V(8, 6, 12), 40, 80, 0)
    sc.quad([(-1.5, -.4, 6), (1.5, -.4, 6), (1.5, 3.6, 6), (-1.5, 3.6, 6)], (255,) * 3, cached("maskT", mask_tex), spec=.0, wrap=.0); sc.box((0, 1.6, 6.3), (3.4, 4.4, .3), (20, 16, 20))
    sc.light((0, 4, 3.5), (255, 220, 150), .55, 8); sc.light((0, 1.8, 3.0), (255, 200, 120), .3, 6); sc.glow((0, 1.8, 5.7), 3.0, (255, 210, 110), .25, ray=True); sc.shaft((0, 6, 3.4), (0, 1.6, 6), .2, 1.6, (255, 232, 170), .4)
    rs = np.random.RandomState(3)
    for k in range(30): sc.glow((rs.uniform(-1.6, 1.6), (rs.uniform(0, 3.8) + tt * .25 * rs.rand()) % 3.8, rs.uniform(4.6, 5.9)), .05, (255, 236, 170), .9)
    cam = orb((0, 1.7, 6.0), u, (3.0, 2.2), (-28, 26), (1.3, 2.0), (50, 38), ty=1.7, roll=(3, -3))
    fr = sc.render(cam, tt, outline=0, rays=1.0, bloom=.3); return fr if _ghost else grade(fr, p, tt, (1.04, 1, .96), .1, .62)
def shot_chamber(tt, dur, p, _ghost=False):
    v = p.get("v", "gold"); u = ease(tt / max(dur, .1)); d = p.get("dir", 1)
    if v == "mask": return shot_mask(tt, dur, p, _ghost)
    sc, f = chamber_scene(tt, v); lp = (lerp(-.4, .4, u), lerp(3.0, 6.0, u) if d > 0 else lerp(6.5, 3.2, u))
    cx, cz = (-4.3, 5.4 + u * .8) if v == "wall" else lp
    put(sc, "carter", (cx, 0, cz), walk=(tt * 3 if (d > 0 or v == "wall") else None), pose="hold", hold=("lantern", 1), look=-.3 if d > 0 else .4, expr="shock" if v != "wall" else "happy", seed=1)
    if v == "wall": put(sc, "worker", (-3.0, 0, 7.0), pose="hold", hold=("brush", 1), look=-.5, expr="happy", seed=4)
    if v == "treasure": put(sc, "worker", (2.0, 0, 6.6), look=-.4, pose="hold", hold=("basket", 1), seed=4); put(sc, "carnarvon", (-1.8, 0, 7.2), look=.3, pose="cheer", expr="shock", seed=5)
    if v == "gold": put(sc, "carnarvon", (1.8, 0, 6.2), look=-.3, pose="shock", expr="shock", seed=5)
    if v == "wall": cam = orb((-4.4, 1.4, 5.6), u, (3.6, 2.4), (55, 8), (1.6, 1.5), (64, 54), ty=1.5, roll=(-3, 3))
    elif v == "treasure": cam = orb((0, .9, 6.8), u, (6.2, 3.4), (48, -22), (3.2, 1.3), (70, 58), ty=.9, roll=(5, -3))
    elif d > 0: cam = orb((0, 1.4, 5.0), u, (5.6, 3.0), (24, -14), (1.3, 1.8), (68, 56), ty=1.5, roll=(-3, 3))
    else: cam = orb((0, 1.4, 6.0), u, (3.2, 7.5), (-30, 30), (2.4, 1.5), (56, 72), ty=1.4, roll=(3, -3))
    fr = sc.render(cam, tt, focus=5.5, dof=.4, rays=1.0, bloom=.28); return fr if _ghost else grade(fr, p, tt, (1.04, 1.0, .94))

# ------------------------------------------------------------------ camp, press, hotel, street, study, lab
def shot_camp(tt, dur, p, _ghost=False):
    u = ease(tt / max(dur, .1)); sc = Scene3D(); sc.amb = V(.24, .22, .34); sc.fog = (V(20, 16, 34), 8, 30, .6); sc.sky = ((8, 10, 38), (34, 40, 90), (14, 14, 34)); f = 1 + .06 * math.sin(tt * 15)
    cv_ = cached("canvas3", lambda: T.noise(128, 128, (150, 124, 92), 10, 5)); rg = cached("carpet", lambda: T.planks(256, 256, (110, 74, 50)))
    sc.quad([(-4, 0, -2), (4, 0, -2), (4, 0, 9), (-4, 0, 9)], (255,) * 3, rg, uvs=(4, 6)); rug(sc, 0, 4.8, 3.6, 3.0, (110, 38, 44))
    sc.quad([(-4, 0, -2), (-4, 0, 9), (-1.2, 4.2, 9), (-1.2, 4.2, -2)], (255,) * 3, cv_, uvs=(4, 3)); sc.quad([(4, 0, 9), (4, 0, -2), (1.2, 4.2, -2), (1.2, 4.2, 9)], (255,) * 3, cv_, uvs=(4, 3)); sc.quad([(-1.2, 4.2, -2), (-1.2, 4.2, 9), (1.2, 4.2, 9), (1.2, 4.2, -2)], (255,) * 3, cv_)
    sc.quad([(-1.6, .2, 9.05), (1.6, .2, 9.05), (1.0, 3.2, 9.05), (-1.0, 3.2, 9.05)], (10, 14, 40), cached("nightop", lambda: T.grad(64, 64, [(0, (6, 8, 26)), (1, (40, 54, 110))])), emit=(6, 8, 22), shadow=False); sc.glow((.6, 2.4, 9.0), .35, (230, 236, 255), .8); sc.light((.4, 2.5, 8.0), (90, 120, 230), .5, 12)
    table(sc, 0, 6.6, 2.4, 1.0, .8, (130, 84, 52)); sc.box((0, .85, 6.6), (1.6, .02, .9), (236, 216, 170)); sc.box((-.6, .9, 6.5), (.3, .05, .22), (250, 246, 232)); vase(sc, .8, 6.8, .35, (200, 140, 70), .82)
    crate(sc, -3.0, 5.0, 1.0); crate(sc, -3.1, 6.2, .8); crate(sc, 3.0, 4.2, 1.0); vase(sc, 3.2, 6.0, 1.1); sc.box((3.1, .9, 2.0), (.5, 1.8, .5), (96, 66, 44))
    sc.light((0, 1.6, 6.5), WARM, .8 * f, 9); lantern(sc, (0, 1.2, 6.5), tt, WARM, .6, 8); sc.sunlight((0, -.7, .7), (255, 180, 100), .35, (0, 1, 5), 6, 10)
    stool(sc, -.85, 4.95, .42); put(sc, "carnarvon", (-.85, 0, 4.7), look=.7, expr="angry", talk=True, pose="hands_hip", seed=1)
    stool(sc, .95, 5.15, .42); put(sc, "carter", (.95, 0, 4.9), look=-.7, expr="smug", pose="hold", hold=("paper", 1), sit=True, seed=2)
    cam = orb((0, 1.2, 4.8), u, (4.0, 2.5), (-24, 22), (1.6, 1.4), (62, 50), ty=1.25, roll=(-3, 3))
    fr = sc.render(cam, tt, focus=4.5, dof=.4, rays=1.0); return fr if _ghost else grade(fr, p, tt, (1.03, .98, .98))

def shot_press(tt, dur, p, _ghost=False):
    u = ease(tt / max(dur, .1)); sc = Scene3D(); sc.amb = V(.3, .26, .26); sc.fog = (V(34, 22, 22), 10, 34, .6); sc.sky = ((20, 14, 14),) * 3
    fl = cached("pfloor", lambda: T.planks(256, 256, (96, 70, 54), 8)); wl = cached("pwall", lambda: T.stone(256, 256, (120, 88, 76), 5, 6, 3)); room(sc, 8, 6, 16, fl, wl, (30, 22, 22), -4, fuv=4)
    iron = (110, 106, 116); sc.box((0, 1.4, 9), (5.6, 2.8, 2.4), iron, spec=.5); sc.box((0, 3.1, 9), (5.8, .5, 2.6), (84, 80, 92), spec=.5)
    for x in (-1.8, 0, 1.8): sc.cyl((x, 2.0, 7.7), .6, .4, (170, 160, 154), seg=20, axis=2, spec=.6); sc.cyl((x, 2.0, 7.55), .15, .5, (60, 56, 64), seg=12, axis=2)
    for k in range(5): sc.box((-6 + k * 1.2, .4 + (k % 2) * .4, 13), (1.1, .8, .9), (240, 230, 208)); sc.box((-6.4 + k * 1.2, .08, 11.5), (.9, .16, .6), (230, 220, 196))
    crate(sc, 5.5, 5.0, 1.2); crate(sc, 6.2, 5.2, 1.0); table(sc, -5.0, 6.0, 2.0, 1.0, .8); sc.box((-5, .87, 6), (1.2, .03, .8), (244, 236, 214)); shelf(sc, 7.6, 10.0, 2.4, 3.0, 0, -1.0)
    for x in (-4.5, -1.5, 1.5, 4.5):
        sc.cyl((x, 5.2, 6 + abs(x) * .3), .02, 1.6, (30, 26, 26), seg=4); sc.sphere((x, 4.4, 6 + abs(x) * .3), .16, (255, 220, 160), emit=(255, 210, 150), shadow=False); sc.glow((x, 4.4, 6 + abs(x) * .3), 1.2, (255, 190, 100), .4); sc.light((x, 4.2, 6), (255, 190, 100), .8, 9)
    for k in range(10): zz = 3 + ((tt * 3 + k * 1.7) % 8.0); sc.box((2.8, .72, zz), (.9, .03, .6), (244, 236, 214))
    put(sc, "newsboy", (lerp(-2.0, -.4, u), 0, 4.2), walk=tt * 7 if u < .98 else None, look=.4, expr="talk", talk=True, pose="wave", hold=("newspaper", 1), seed=2); put(sc, "worker2", (2.7, 0, 5.8), look=-.5, pose="hold", hold=("paper", 1), expr="worried", seed=4)
    sc.sunlight((.3, -.8, .4), (255, 200, 140), .45, (0, 1, 6), 9, 14); cam = orb((-1.0, 1.1, 4.4), u, (5.2, 2.8), (55, -22), (1.5, 1.7), (66, 54), ty=1.1, roll=(3, -3))
    fr = sc.render(cam, tt, focus=5.5, dof=.4, rays=1.0); return fr if _ghost else grade(fr, p, tt, (1.04, .99, .96))

def shot_hotel(tt, dur, p, _ghost=False):
    u = ease(tt / max(dur, .1)); close = p.get("close", False); sc = Scene3D(); sc.amb = V(.2, .2, .32); sc.fog = (V(18, 18, 36), 6, 24, .55); sc.sky = ((10, 12, 40),) * 3; f = 1 + .05 * math.sin(tt * 14)
    fl = cached("hfloor", lambda: T.planks(256, 256, (96, 64, 48), 8)); wl = cached("hwall", lambda: T.wallpaper(256, 256, (150, 140, 170), (120, 110, 140))); room(sc, 4, 3.6, 8, fl, wl, (40, 34, 50), -1, fuv=2.5); rug(sc, 0, 3.6, 3.4, 2.6, (70, 60, 130))
    sky = cached("hsky", lambda: T.grad(256, 256, [(0, (10, 16, 60)), (.7, (50, 70, 140)), (1, (20, 24, 60))])); sc.quad([(-1.6, .6, 7.95), (1.6, .6, 7.95), (1.6, 3.1, 7.95), (-1.6, 3.1, 7.95)], (255,) * 3, sky, emit=(10, 16, 50), shadow=False)
    for (x, w, h) in ((-1.2, .5, 1.5), (-.2, .7, 1.0), (.9, .3, 2.0)): sc.box((x, .6 + h / 2, 7.9), (w, h, .05), (8, 12, 34), emit=(8, 12, 30), shadow=False)
    sc.box((0, 1.85, 7.9), (3.4, .12, .1), (110, 80, 60)); sc.box((0, .55, 7.9), (3.4, .12, .1), (110, 80, 60)); sc.box((-1.7, 1.85, 7.9), (.1, 2.6, .1), (110, 80, 60)); sc.box((1.7, 1.85, 7.9), (.1, 2.6, .1), (110, 80, 60))
    sc.glow((1.0, 2.8, 7.8), .4, (240, 244, 255), .9, ray=True); sc.shaft((0, 2.2, 7.8), (-.4, 0, 3.0), .6, 1.4, (120, 150, 255), .35); sc.light((0, 2.2, 7.4), (110, 140, 240), 1.1, 10); sc.sunlight((-.25, -.55, -.8), (130, 160, 255), .8, (0, 1, 5), 6, 12)
    [sc.cyl((sx, .75, sz), .06, 1.5, (96, 66, 50), seg=8) for sx, sz in ((-1.0, 3.1), (1.0, 3.1), (-1.0, 6.1), (1.0, 6.1))]; [sc.box((x, 2.3, 7.9), (.7, .9, .05), (210, 190, 150)) for x in (-3.0, 3.0)]; [sc.box((x, 1.9, 7.8), (.35, 2.4, .12), (150, 60, 70)) for x in (-1.9, 1.9)]; sc.box((0, .35, 4.6), (2.0, .5, 3.2), (206, 200, 192)); sc.box((0, 1.0, 6.1), (2.1, 1.3, .12), (96, 66, 50)); sc.box((0, .5, 3.0), (2.1, .7, .12), (96, 66, 50)); sc.box((-1.5, .35, 5.8), (.6, .7, .6), (110, 80, 56)); vase(sc, 1.6, 6.8, .8, (170, 150, 200)); chair(sc, 1.6, 3.2, .45)
    sc.sphere((-1.5, 1.0, 5.8), .12, (255, 230, 170), emit=(255, 220, 150), shadow=False); sc.glow((-1.5, 1.0, 5.8), 1.1, WARM, .4 * f); sc.light((-1.5, 1.1, 5.8), WARM, 1.0 * f, 6)
    put(sc, "lord_bed", (0, .45, 5.2), Hh=1.25, look=.3, expr="worried", bust=True, arms=((3, 2), (3, 2)), seed=1); sc.box((0, .5, 4.35), (1.95, .34, 1.7), (230, 224, 216)); put(sc, "doctor", (1.5, 0, 4.3), look=-.6, expr="worried", pose="think", seed=3)
    if close:
        mx = -.15 + .35 * math.sin(tt * 3.0) + .12 * math.sin(tt * 7); my = 1.5 + .12 * math.cos(tt * 4); sc.sphere((mx, my, 4.9), .03, (20, 20, 24)); sc.glow((.15, 1.35, 4.9), .3 + .2 * abs(math.sin(tt * 5)), (255, 60, 50), .3)
        cam = orb((0, 1.3, 5.2), u, (2.8, 1.6), (28, -12), (1.3, 1.2), (50, 38), ty=1.2, roll=(4, -2))
    else: cam = orb((0, 1.0, 4.8), u, (4.6, 3.0), (-48, 26), (1.9, 1.3), (62, 52), ty=1.0, roll=(-4, 3))
    fr = sc.render(cam, tt, focus=4.5, dof=.4, rays=1.0); return fr if _ghost else grade(fr, p, tt, (.96, .98, 1.06))

def shot_street(tt, dur, p, _ghost=False):
    u = ease(tt / max(dur, .1)); sc = Scene3D(); sc.amb = V(.34, .34, .52); sc.fog = (V(34, 36, 82), 16, 80, .7); sc.sky = ((8, 10, 30), (70, 56, 120), (30, 28, 64))
    sc.quad([(-40, 0, -10), (40, 0, -10), (40, 0, 90), (-40, 0, 90)], (40, 42, 80), cached("wet", lambda: T.tiles(128, 128, (70, 72, 112), (60, 62, 100), 8, (40, 42, 70))), uvs=(14, 40), spec=.9, shin=60)
    win = cached("win", lambda: T.windows(256, 512, (50, 54, 110), 4, .4))
    for i in range(9):
        z = 2 + i * 7; h = 12 + (i * 5) % 7; sc.box((-6.5, h / 2, z), (6, h, 6.2), (255,) * 3, win, emit=(10, 10, 24)); sc.box((6.5, h / 2 - 1, z + 3), (6, h - 2, 6.2), (255,) * 3, win, emit=(10, 10, 24))
        if i % 2 == 0:
            sc.glow((-3.4, 3.6, z), 1.4, (255, 190, 100), .5); sc.glow((3.4, 3.2, z + 3), 1.3, (255, 120, 90), .4); sc.light((-3, 3.5, z), (255, 180, 100), .9, 8); sc.light((3, 3.5, z + 3), (255, 110, 160), .8, 8)
            sc.cyl((-3.2, 1.6, z), .06, 3.2, (30, 28, 40), seg=6); sc.sphere((-3.2, 3.3, z), .16, (255, 220, 160), emit=(255, 210, 150), shadow=False)
    sc.box((2.6, 1.0, 9.0), (2.6, 2.0, 1.6), (130, 84, 60)); sc.box((2.6, 2.2, 9.0), (3.0, .3, 1.9), (200, 70, 56)); sc.glow((2.6, 1.3, 8.1), 1.1, (255, 190, 110), .5); sc.light((2.6, 1.3, 7.6), (255, 190, 110), 1.2, 6)
    for k in range(5): sc.box((1.7 + k * .45, 1.4, 8.15), (.36, .5, .02), (240, 234, 214))
    crate(sc, -2.2, 6.0, 1.0); crate(sc, -2.2, 6.1, .8, y=.6); vase(sc, -2.4, 8.5, 1.0, (150, 110, 80)); [crate(sc, 3.8 + (k % 2) * .7, 3.0 + k * 3.2, 1.0) for k in range(5)]; [sc.cyl((-3.8, .5, 4.0 + k * 3.7), .35, 1.0, (120, 82, 56), seg=12) for k in range(5)]; [sc.box((-4.6 if k % 2 else 4.6, 3.0, 5 + k * 5.0), (.1, .8, 1.4), (230, 210, 140), emit=(60, 50, 30)) for k in range(5)]; sc.sunlight((.4, -.6, .5), (150, 160, 255), .5, (0, 1, 8), 10, 20)
    put(sc, "newsboy", (lerp(.4, 1.0, u), 0, lerp(5.0, 6.6, u)), walk=tt * 4 if u < .97 else None, look=.2, expr="talk", talk=True, pose="wave", hold=("newspaper", 1), seed=2)
    put(sc, "worker2", (-1.6, 0, 11.0), walk=tt * 5, look=.3, pose="hold", hold=("basket", 1), seed=5); put(sc, "carnarvon", (1.4, 0, 13.0), walk=tt * 5 + 2, look=-.3, pose="hold", hold=("cane", 1), seed=6)
    cam = orb((.8, 1.2, 6.2), u, (6.0, 3.2), (-22, 22), (1.7, 1.5), (70, 58), ty=1.25, roll=(4, -3))
    fr = sc.render(cam, tt, focus=6.5, dof=.4, rays=1.0); return fr if _ghost else grade(fr, p, tt, (.97, .98, 1.05))

def shot_study(tt, dur, p, _ghost=False):
    u = ease(tt / max(dur, .1)); who = p.get("who", "doyle"); sc = Scene3D(); sc.amb = V(.26, .2, .2); sc.fog = (V(26, 14, 14), 6, 22, .55); sc.sky = ((20, 12, 12),) * 3; f = 1 + .08 * math.sin(tt * 11) + .05 * math.sin(tt * 19)
    fl = cached("sfloor", lambda: T.planks(256, 256, (100, 62, 42), 8)); bk = cached("books", lambda: T.books(256, 256)); wl = cached("swall", lambda: T.wallpaper(256, 256, (150, 100, 84), (120, 76, 62))); room(sc, 5, 4, 9, fl, bk, (36, 24, 24), -1, wtex2=wl, fuv=2.5); rug(sc, .3, 4.5, 4.0, 3.0, (96, 34, 40))
    sc.box((0, 1.4, 8.7), (2.4, 2.8, .5), (108, 66, 52)); sc.box((0, .8, 8.5), (1.4, 1.6, .2), (12, 8, 10)); sc.glow((0, .8, 8.2), 2.4, (255, 130, 60), .45 * f, ray=True); sc.light((0, 1.0, 7.8), (255, 150, 80), 1.5 * f, 10)
    sc.box((-2.6, 2.0, 8.8), (.9, 1.2, .1), (230, 210, 170)); sc.box((2.6, 2.1, 8.8), (.8, 1.0, .1), (190, 140, 90)); vase(sc, -1.4, 8.2, .8); vase(sc, 1.4, 8.2, .7, (120, 150, 190))
    table(sc, .2, 5.3, 2.4, 1.0, .85, (120, 76, 50)); sc.box((.3, .9, 5.3), (.7, .04, .5), (250, 246, 232)); sc.box((-.4, .95, 5.2), (.3, .12, .22), (150, 60, 52)); lantern(sc, (-.8, 1.1, 5.3), tt, WARM, .55, 6); sc.sunlight((.05, -.3, -.95), (255, 150, 90), .6, (0, 1.2, 5), 6, 12)
    chair(sc, .4, 4.55, .45, (110, 66, 48))
    if who == "doyle":
        put(sc, "doyle", (.4, 0, 4.3), look=.3, expr="worried", pose="write", hold=("book", 1), sit=True, seed=1)
        for k in range(8): zz = 5.0 + .08 * k; yy = 1.0 + ((tt * .5 + k * .33) % 2.4); xx = .2 + .3 * math.sin(tt * 1.4 + k); sc.glow((xx, yy, zz), .3 + .1 * (yy - 1), (120, 150, 255), .5 * (1 - (yy - 1) / 2.4))
        cam = orb((.4, 1.2, 4.4), u, (4.4, 2.6), (-42, 28), (1.6, 1.6), (62, 50), ty=1.25, roll=(-3, 3))
    else:
        put(sc, "oldcarter", (.4, 0, 4.3), look=.2, expr="happy", pose="write", hold=("paper", 1), sit=True, seed=2); sc.box((-3.6, 2.4, 8.9), (1.4, 1.5, .05), (236, 230, 214)); sc.box((-3.6, 3.0, 8.86), (1.4, .35, .05), (200, 70, 56))
        cam = orb((.4, 1.2, 4.4), u, (3.8, 2.2), (36, -26), (1.5, 1.4), (60, 48), ty=1.25, roll=(2, -2))
    fr = sc.render(cam, tt, focus=4.2, dof=.4, rays=1.0); return fr if _ghost else grade(fr, p, tt, (1.04, .98, .95))

def shot_lab(tt, dur, p, _ghost=False):
    u = ease(tt / max(dur, .1)); sc = Scene3D(); sc.amb = V(.62, .64, .7); sc.fog = (V(214, 224, 238), 14, 36, .35); sc.sky = ((220, 230, 244),) * 3
    wl = cached("lwall", lambda: T.noise(64, 64, (230, 236, 244), 3)); fl = cached("lfloor", lambda: T.tiles(256, 256, (184, 192, 206), (172, 182, 198), 8, (150, 158, 172))); room(sc, 5, 4, 9, fl, wl, (240, 244, 250), -1, fuv=3)
    bars = np.full((256, 512, 3), 250, np.uint8)
    for k, (x, c) in enumerate(((140, (70, 120, 220)), (330, (220, 120, 70)))):
        h = int(150 * min(1, max(0, u * 1.8 - k * .15))); cv2.rectangle(bars, (x, 220 - h), (x + 90, 220), c, -1); cv2.rectangle(bars, (x, 220 - h), (x + 90, 220), (40, 30, 30), 3)
    cv2.line(bars, (40, 222), (480, 222), (40, 30, 30), 4); sc.box((0, 2.15, 8.92), (4.6, 2.5, .08), (255,) * 3); sc.quad([(-2.2, 1.0, 8.86), (2.2, 1.0, 8.86), (2.2, 3.3, 8.86), (-2.2, 3.3, 8.86)], (255,) * 3, bars, shadow=False, wrap=.8)
    for x in (-2, 2): sc.box((x, 3.9, 4), (.6, .05, 3), (255, 255, 255), emit=(200, 200, 205), shadow=False)
    table(sc, -3.2, 6.0, 2.0, 1.0, .85, (170, 160, 150)); sc.box((-3.2, .95, 6.0), (.5, .2, .3), (80, 100, 160)); vase(sc, -3.8, 6.0, .35, (150, 190, 210), .88); shelf(sc, 4.4, 8.5, 2.0, 2.6, 0, -1.0); sc.box((-4.6, 1.0, 3.0), (.5, 2.0, .5), (200, 205, 215))
    sc.light((0, 3.6, 5), (255, 255, 250), .6, 14); sc.sunlight((.4, -.8, .4), (255, 255, 250), .55, (0, 1, 5), 8, 14)
    put(sc, "analyst", (lerp(1.8, 1.2, u), 0, 6.2), look=-.6, expr="talk", talk=True, pose="point", hold=("clipboard", 0), seed=2)
    cam = orb((1.3, 1.2, 6.2), u, (5.0, 3.0), (-30, 24), (1.5, 1.6), (64, 52), ty=1.2, roll=(-2, 2))
    fr = sc.render(cam, tt, focus=6.0, dof=.35, rays=0, bloom=.12); return fr if _ghost else grade(fr, p, tt, (.98, 1, 1.04), .05, .3, 1.05)

SHOTS = {"valley": shot_valley, "dig": shot_dig, "door": shot_door, "stairs": shot_stairs, "chamber": shot_chamber, "mask": shot_mask, "camp": shot_camp, "press": shot_press, "hotel": shot_hotel, "street": shot_street, "study": shot_study, "lab": shot_lab}
