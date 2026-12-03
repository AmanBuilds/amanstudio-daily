"""OpenGL toon-lit scene renderer: per-pixel coloured lights, shadow map, fog, toon outlines, DOF, god-rays, bloom + billboard toon characters."""
import sys; sys.path.insert(0, '.')
import math, numpy as np, cv2
from glcore import *
import os
W, H = int(os.environ.get('RW', 1080)), int(os.environ.get('RH', 1920))
def V(*a): return np.array(a, np.float32)
def norm(v): n = np.linalg.norm(v); return v / n if n > 1e-9 else v
def lerp(a, b, t): return a + (b - a) * t
def sm(t): t = min(1, max(0, t)); return t * t * (3 - 2 * t)

class Cam:
    def __init__(s, pos, target, roll=0.0, fov=62.0, near=0.1, far=220.0):
        s.pos = V(*pos); f = norm(V(*target) - s.pos); r = norm(np.cross(V(0, 1, 0), f)); u = np.cross(f, r); a = math.radians(roll)
        s.fwd = f; s.right = r * math.cos(a) + u * math.sin(a); s.up = -r * math.sin(a) + u * math.cos(a); s.fov = fov; s.near = near; s.far = far
        s.f = (H / 2) / math.tan(math.radians(fov) / 2)
    def view(s):
        m = np.eye(4, dtype=np.float32); m[0, :3] = s.right; m[1, :3] = s.up; m[2, :3] = -s.fwd; m[0, 3] = -s.right @ s.pos; m[1, 3] = -s.up @ s.pos; m[2, 3] = s.fwd @ s.pos; return m
    def proj(s):
        f = 1 / math.tan(math.radians(s.fov) / 2); a = W / H; n, fr = s.near, s.far; m = np.zeros((4, 4), np.float32)
        m[0, 0] = f / a; m[1, 1] = f; m[2, 2] = (fr + n) / (n - fr); m[2, 3] = 2 * fr * n / (n - fr); m[3, 2] = -1; return m
    def vp(s): return s.proj() @ s.view()
    def to_screen(s, P):
        v = np.asarray(P, np.float32) - s.pos; z = v @ s.fwd
        if z < 0.05: return None
        return (W / 2 + s.f * (v @ s.right) / z, H / 2 - s.f * (v @ s.up) / z, z)

VS = """#version 330 core
layout(location=0) in vec3 aP; layout(location=1) in vec3 aN; layout(location=2) in vec2 aUV;
uniform mat4 uVP; uniform mat4 uLVP; out vec3 vW; out vec3 vN; out vec2 vUV; out vec4 vL;
void main(){ vW=aP; vN=aN; vUV=aUV; vL=uLVP*vec4(aP,1.0); gl_Position=uVP*vec4(aP,1.0); }"""
FS = """#version 330 core
in vec3 vW; in vec3 vN; in vec2 vUV; in vec4 vL;
uniform sampler2D uTex; uniform int uUseTex; uniform vec3 uAlb; uniform vec3 uEmit; uniform float uSpec; uniform float uShin;
uniform vec3 uAmb; uniform vec3 uCam; uniform vec3 uFogC; uniform vec2 uFogR; uniform float uFogK;
uniform int uNL; uniform vec3 uLP[10]; uniform vec3 uLC[10]; uniform float uLR[10];
uniform int uSunOn; uniform vec3 uSunD; uniform vec3 uSunC; uniform sampler2D uSh; uniform float uShBias;
uniform float uWrap;
layout(location=0) out vec4 oC; layout(location=1) out vec4 oN;
float shadow(vec4 l){ vec3 p=l.xyz/l.w*0.5+0.5; if(p.z>1.0||p.x<0.0||p.x>1.0||p.y<0.0||p.y>1.0) return 1.0; float s=0.0; vec2 ts=1.0/vec2(textureSize(uSh,0));
  for(int i=-1;i<=1;i++) for(int j=-1;j<=1;j++){ float d=texture(uSh,p.xy+vec2(i,j)*ts*1.6).r; s+=(p.z-uShBias>d)?0.0:1.0; } return s/9.0; }
void main(){
  vec3 N=normalize(vN); vec3 Vv=normalize(uCam-vW); if(dot(N,Vv)<0.0) N=-N;
  vec3 alb=uAlb; if(uUseTex==1) alb*=texture(uTex,vUV).rgb;
  vec3 lit=uAmb; vec3 spec=vec3(0.0);
  for(int i=0;i<uNL;i++){ vec3 d=uLP[i]-vW; float dist=length(d); vec3 L=d/max(dist,1e-4); float q=dist/uLR[i]; float att=1.0/(1.0+q*q);
    float nd=max(dot(N,L),0.0)*(1.0-uWrap)+uWrap*(dot(N,L)*0.5+0.5); lit+=uLC[i]*att*nd;
    if(uSpec>0.0){ vec3 Hh=normalize(L+Vv); spec+=uLC[i]*att*pow(max(dot(N,Hh),0.0),uShin)*uSpec; } }
  if(uSunOn==1){ float nd=max(dot(N,-uSunD),0.0); float sh=shadow(vL); lit+=uSunC*(0.25+0.75*nd)*mix(0.35,1.0,sh)*mix(1.0,sh,step(0.01,nd)*0.0+1.0)*1.0;
    if(uSpec>0.0){ vec3 Hh=normalize(-uSunD+Vv); spec+=uSunC*pow(max(dot(N,Hh),0.0),uShin)*uSpec*sh; } }
  vec3 col=alb*lit+spec;  col=col/(1.0+0.5*col)*1.45+uEmit;
  float fd=length(uCam-vW); float f=clamp((fd-uFogR.x)/max(uFogR.y-uFogR.x,0.001),0.0,1.0)*uFogK; col=mix(col,uFogC,f);
  oC=vec4(col,1.0); oN=vec4(N*0.5+0.5,1.0);
}"""
VSD = """#version 330 core
layout(location=0) in vec3 aP; uniform mat4 uVP; void main(){ gl_Position=uVP*vec4(aP,1.0); }"""
FSD = """#version 330 core
void main(){ }"""
VSS = """#version 330 core
layout(location=0) in vec3 aP; layout(location=1) in vec3 aN; layout(location=2) in vec2 aUV; uniform mat4 uVP; out vec2 vUV; void main(){ vUV=aUV; gl_Position=uVP*vec4(aP,1.0); }"""
FSS = """#version 330 core
in vec2 vUV; uniform sampler2D uTex; uniform int uMode; uniform vec3 uCol; uniform float uK; uniform float uA;
layout(location=0) out vec4 oC; layout(location=1) out vec4 oN;
void main(){
  if(uMode==0){ vec2 p=vUV*2.0-1.0; float r=length(p); float g=clamp(1.0-r,0.0,1.0); g=g*g*g*(0.6+0.4*g); oC=vec4(uCol*uK*g,1.0); oN=vec4(0.0); }
  else if(uMode==1){ vec4 t=texture(uTex,vUV); if(t.a<0.35) discard; oC=vec4(t.rgb,1.0); oN=vec4(0.5,0.5,1.0,1.0); }
  else if(uMode==2){ vec2 p=vUV*2.0-1.0; float g=exp(-p.x*p.x*3.0)*clamp(1.0-vUV.y*0.9,0.0,1.0); oC=vec4(uCol*uK*g,1.0); oN=vec4(0.0); }
  else { vec2 p=vUV*2.0-1.0; float g=clamp(1.0-length(p),0.0,1.0); g=g*g*uA; oC=vec4(0.03,0.02,0.05,g); oN=vec4(0.0); }
}"""
VSK = """#version 330 core
out vec2 vP; void main(){ vec2 p=vec2((gl_VertexID<<1)&2, gl_VertexID&2); vP=p*2.0-1.0; gl_Position=vec4(vP,0.9999,1.0); }"""
FSK = """#version 330 core
in vec2 vP; uniform vec3 uR; uniform vec3 uU; uniform vec3 uF; uniform vec2 uT; uniform vec3 uTop; uniform vec3 uHor; uniform vec3 uBot;
layout(location=0) out vec4 oC; layout(location=1) out vec4 oN;
void main(){ vec3 d=normalize(uF+uR*vP.x*uT.x+uU*vP.y*uT.y); float t=d.y; vec3 c=t>0.0? mix(uHor,uTop,pow(clamp(t*1.6,0.0,1.0),0.7)) : mix(uHor,uBot,clamp(-t*3.0,0.0,1.0)); oC=vec4(c,1.0); oN=vec4(0.0); }"""

_G = {}
def G():
    if not _G:
        _G["main"] = Prog(VS, FS); _G["depth"] = Prog(VSD, FSD); _G["spr"] = Prog(VSS, FSS); _G["sky"] = Prog(VSK, FSK); _G["st"] = Stream(); _G["fbo"] = FBO(W, H, 2); _G["sh"] = FBO(1536, 1536, 0)
        _G["white"] = make_tex(np.full((4, 4, 3), 255, np.uint8)); _G["texc"] = {}; _G["vao0"] = gen("glGenVertexArrays")
    return _G
def tex_of(img):
    g = G(); k = id(img)
    if k not in g["texc"]: g["texc"][k] = (make_tex(img[..., ::-1].copy()), img)
    return g["texc"][k][0]

# ---------------------------------------------------------------- geometry builders: world-space [x y z nx ny nz u v] triangles
def _tri(p, n, uv): return np.concatenate([p, np.tile(n, (len(p), 1)), uv], 1).astype(np.float32)
def quad_geo(P, uvs=(1, 1)):
    P = np.asarray(P, np.float32); n = norm(np.cross(P[1] - P[0], P[3] - P[0])); n = -n
    uv = np.array([[0, 0], [uvs[0], 0], [uvs[0], uvs[1]], [0, uvs[1]]], np.float32); idx = [0, 1, 2, 0, 2, 3]
    return _tri(P[idx], n, uv[idx])
def box_geo(c, size, uvs=1.0):
    cx, cy, cz = c; sx, sy, sz = size[0] / 2, size[1] / 2, size[2] / 2; out = []
    F_ = [([-1, -1, -1], [1, -1, -1], [1, 1, -1], [-1, 1, -1]), ([1, -1, 1], [-1, -1, 1], [-1, 1, 1], [1, 1, 1]), ([-1, -1, 1], [-1, -1, -1], [-1, 1, -1], [-1, 1, 1]),
          ([1, -1, -1], [1, -1, 1], [1, 1, 1], [1, 1, -1]), ([-1, 1, -1], [1, 1, -1], [1, 1, 1], [-1, 1, 1]), ([-1, -1, 1], [1, -1, 1], [1, -1, -1], [-1, -1, -1])]
    for k, f in enumerate(F_):
        P = np.array([[cx + x * sx, cy + y * sy, cz + z * sz] for x, y, z in f], np.float32); g = quad_geo(P, (uvs, uvs))
        # outward normal
        cen = P.mean(0) - np.array([cx, cy, cz]); 
        if np.dot(g[0, 3:6], cen) < 0: g[:, 3:6] *= -1
        out.append(g)
    return np.concatenate(out)
def cyl_geo(c, r, h, seg=18, top_r=None, axis=1, caps=True):
    top_r = r if top_r is None else top_r; out = []; cx, cy, cz = c
    for i in range(seg):
        a0, a1 = 2 * math.pi * i / seg, 2 * math.pi * (i + 1) / seg
        def pt(a, rr, y): return np.array([cx + math.cos(a) * rr, cy + y, cz + math.sin(a) * rr], np.float32)
        p = [pt(a0, r, -h / 2), pt(a1, r, -h / 2), pt(a1, top_r, h / 2), pt(a0, top_r, h / 2)]; am = (a0 + a1) / 2; n = V(math.cos(am), (r - top_r) / max(h, 1e-3), math.sin(am)); n = norm(n)
        uv = np.array([[i / seg, 0], [(i + 1) / seg, 0], [(i + 1) / seg, 1], [i / seg, 1]], np.float32); idx = [0, 1, 2, 0, 2, 3]
        out.append(_tri(np.array(p)[idx], n, uv[idx]))
        if caps:
            for yy, rr, nn in ((h / 2, top_r, V(0, 1, 0)), (-h / 2, r, V(0, -1, 0))):
                tp = np.array([[cx, cy + yy, cz], pt(a0, rr, yy), pt(a1, rr, yy)], np.float32); out.append(_tri(tp, nn, np.array([[.5, .5], [.5, .5], [.5, .5]], np.float32)))
    g = np.concatenate(out)
    if axis != 1:   # rotate so the cylinder axis lies along x (0) or z (2) around its centre
        R = np.eye(3, dtype=np.float32)
        if axis == 0: R = np.array([[0, -1, 0], [1, 0, 0], [0, 0, 1]], np.float32)
        if axis == 2: R = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], np.float32)
        cc = np.array(c, np.float32); g[:, :3] = (g[:, :3] - cc) @ R.T + cc; g[:, 3:6] = g[:, 3:6] @ R.T
    return g
def sphere_geo(c, r, seg=14, ry=None):
    ry = ry or r; out = []; cx, cy, cz = c
    for i in range(seg):
        for j in range(seg // 2):
            a0, a1 = 2 * math.pi * i / seg, 2 * math.pi * (i + 1) / seg; b0, b1 = math.pi * j / (seg // 2), math.pi * (j + 1) / (seg // 2)
            def pt(a, b): return np.array([cx + math.cos(a) * math.sin(b) * r, cy + math.cos(b) * ry, cz + math.sin(a) * math.sin(b) * r], np.float32)
            p = [pt(a0, b0), pt(a1, b0), pt(a1, b1), pt(a0, b1)]; idx = [0, 1, 2, 0, 2, 3]; pp = np.array(p)[idx]; n = norm(pp.mean(0) - np.array([cx, cy, cz], np.float32))
            nn = np.array([norm((q - np.array([cx, cy, cz], np.float32)) / np.array([r, ry, r], np.float32)) for q in pp], np.float32)
            g = _tri(pp, n, np.zeros((6, 2), np.float32)); g[:, 3:6] = nn; out.append(g)
    return np.concatenate(out)
def prism_geo(c, w, h, d, roof):
    cx, cy, cz = c; x0, x1, z0, z1 = cx - w / 2, cx + w / 2, cz - d / 2, cz + d / 2; y0, y1 = cy - h / 2, cy + h / 2; ry = y1 + roof; out = []
    out.append(box_geo((cx, cy, cz), (w, h, d)))
    def Q(a, b, c_, d_): out.append(quad_geo([a, b, c_, d_]))
    Q((x0, y1, z0), (x1, y1, z0), (cx, ry, z0), (cx, ry, z0)); Q((x1, y1, z1), (x0, y1, z1), (cx, ry, z1), (cx, ry, z1)); Q((x0, y1, z1), (x0, y1, z0), (cx, ry, z0), (cx, ry, z1)); Q((x1, y1, z0), (x1, y1, z1), (cx, ry, z1), (cx, ry, z0))
    g = np.concatenate(out); return g
def terrain_geo(x0, x1, z0, z1, nx, nz, hfn, uvs=0.1):
    xs = np.linspace(x0, x1, nx + 1); zs = np.linspace(z0, z1, nz + 1); Y = np.array([[hfn(x, z) for x in xs] for z in zs], np.float32); out = []
    for j in range(nz):
        for i in range(nx):
            p = [(xs[i], Y[j, i], zs[j]), (xs[i + 1], Y[j, i + 1], zs[j]), (xs[i + 1], Y[j + 1, i + 1], zs[j + 1]), (xs[i], Y[j + 1, i], zs[j + 1])]; P = np.array(p, np.float32); n = np.cross(P[1] - P[0], P[3] - P[0]); n = norm(n)
            if n[1] < 0: n = -n
            uv = np.array([[xs[i] * uvs, zs[j] * uvs], [xs[i + 1] * uvs, zs[j] * uvs], [xs[i + 1] * uvs, zs[j + 1] * uvs], [xs[i] * uvs, zs[j + 1] * uvs]], np.float32); idx = [0, 1, 2, 0, 2, 3]
            out.append(_tri(P[idx], n, uv[idx]))
    return np.concatenate(out)

from toon3 import draw_toon3 as draw_toon
OUTL = np.array([34, 24, 40], np.float32)
class Scene3D:
    def __init__(s):
        s.items = []; s.lights = []; s.amb = V(.4, .4, .5); s.fog = (V(20, 20, 40), 20.0, 90.0, .7); s.sky = ((10, 12, 30), (60, 50, 100), (20, 20, 40)); s.sun = None
        s.glows = []; s.shafts = []; s.chars = []; s.rays = []
    def mesh(s, geo, col=(255, 255, 255), tex=None, emit=(0, 0, 0), spec=0.0, shin=32.0, wrap=0.25, shadow=True):
        s.items.append(dict(g=geo, col=V(*col) / 255, tex=tex, emit=V(*emit) / 255, spec=spec, shin=shin, wrap=wrap, sh=shadow)); return s.items[-1]
    def quad(s, pts, col=(255, 255, 255), tex=None, uvs=(1, 1), **kw): return s.mesh(quad_geo(pts, uvs), col, tex, **kw)
    def box(s, c, size, col=(255, 255, 255), tex=None, uvs=1.0, **kw): return s.mesh(box_geo(c, size, uvs), col, tex, **kw)
    def cyl(s, c, r, h, col=(255, 255, 255), tex=None, seg=18, top_r=None, axis=1, **kw): return s.mesh(cyl_geo(c, r, h, seg, top_r, axis), col, tex, **kw)
    def sphere(s, c, r, col=(255, 255, 255), tex=None, ry=None, **kw): return s.mesh(sphere_geo(c, r, 14, ry), col, tex, **kw)
    def prism(s, c, w, h, d, roof, col=(255, 255, 255), tex=None, **kw): return s.mesh(prism_geo(c, w, h, d, roof), col, tex, **kw)
    def terrain(s, x0, x1, z0, z1, nx, nz, hfn, col=(255, 255, 255), tex=None, uvs=0.1, **kw): return s.mesh(terrain_geo(x0, x1, z0, z1, nx, nz, hfn, uvs), col, tex, **kw)
    def light(s, pos, col, k, rng=12.0): s.lights.append((V(*pos), V(*col) / 255 * k, rng))
    def sunlight(s, d, col, k, center=(0, 0, 8), extent=14.0, dist=30.0): s.sun = dict(d=norm(V(*d)), c=V(*col) / 255 * k, ctr=V(*center), ext=extent, dist=dist)
    def glow(s, pos, rad, col, k=1.0, ray=False): s.glows.append(dict(p=V(*pos), r=rad, c=V(*col) / 255, k=k, ray=ray))
    def shaft(s, a, b, w0, w1, col, k): s.shafts.append((V(*a), V(*b), w0, w1, V(*col) / 255, k))
    def char(s, pos, Hh, spec, **pose): s.chars.append(dict(p=V(*pos), H=Hh, spec=spec, pose=pose))

    def _amb_at(s, p):
        a = s.amb.copy()
        for (lp, lc, rng) in s.lights:
            d = lp - p; dist = np.linalg.norm(d); a = a + lc * 0.65 / (1 + (dist / rng) ** 2)
        if s.sun: a = a + s.sun["c"] * 0.7
        return a
    def render(s, cam, tt=0.0, focus=None, dof=1.0, fx=None, rays=1.0, outline=1.0, tone=(1, 1, 1), bloom=0.35):
        g = G(); main = g["main"]; fbo = g["fbo"]; st = g["st"]; F("glBindVertexArray", None, u32)(g["vao0"])
        nl = min(10, len(s.lights)); LP = np.zeros((10, 3), np.float32); LC = np.zeros((10, 3), np.float32); LR = np.ones(10, np.float32)
        ls = sorted(s.lights, key=lambda l: np.linalg.norm(l[0] - cam.pos))[:10]
        for i, (p, c, r) in enumerate(ls): LP[i] = p; LC[i] = c; LR[i] = r
        nl = len(ls); LVP = np.eye(4, dtype=np.float32)
        if s.sun:   # shadow pass
            d = s.sun["d"]; up = V(0, 1, 0) if abs(d[1]) < .95 else V(1, 0, 0); pos = s.sun["ctr"] - d * s.sun["dist"]; f = norm(d); r_ = norm(np.cross(up, f)); u_ = np.cross(f, r_)
            Vm = np.eye(4, dtype=np.float32); Vm[0, :3] = r_; Vm[1, :3] = u_; Vm[2, :3] = -f; Vm[0, 3] = -r_ @ pos; Vm[1, 3] = -u_ @ pos; Vm[2, 3] = f @ pos
            e = s.sun["ext"]; n_, f_ = 1.0, s.sun["dist"] * 2.2; Pm = np.zeros((4, 4), np.float32); Pm[0, 0] = 1 / e; Pm[1, 1] = 1 / e; Pm[2, 2] = -2 / (f_ - n_); Pm[2, 3] = -(f_ + n_) / (f_ - n_); Pm[3, 3] = 1
            LVP = Pm @ Vm; g["sh"].bind(); gl("glEnable", GL_DEPTH_TEST); gl("glClear", GL_DEPTH_BUFFER_BIT); gl("glEnable", 0x8037); gl("glPolygonOffset", 2.0, 4.0)
            dp = g["depth"]; dp.use(); dp.m4("uVP", LVP)
            for it in s.items:
                if it["sh"]: st.draw(it["g"])
            gl("glDisable", 0x8037)
        fbo.bind(); gl("glClearColor", 0.0, 0.0, 0.0, 1.0); gl("glClear", GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT); gl("glEnable", GL_DEPTH_TEST); gl("glDepthFunc", 0x203)
        sk = g["sky"]; sk.use(); sk.v3("uR", *cam.right); sk.v3("uU", *cam.up); sk.v3("uF", *cam.fwd); tn = math.tan(math.radians(cam.fov) / 2); sk.v2("uT", tn * W / H, tn)
        top, hor, bot = [np.array(c, np.float32) / 255 for c in s.sky]; sk.v3("uTop", *top); sk.v3("uHor", *hor); sk.v3("uBot", *bot); gl("glDepthMask", 0); F("glDrawArrays", None, u32, i32, i32)(GL_TRIANGLES, 0, 3); gl("glDepthMask", 1)
        main.use(); main.m4("uVP", cam.vp()); main.m4("uLVP", LVP); main.v3("uCam", *cam.pos); main.v3("uAmb", *s.amb); main.v3("uFogC", *(s.fog[0] / 255)); main.v2("uFogR", s.fog[1], s.fog[2]); main.f("uFogK", s.fog[3])
        main.i("uNL", nl); main.v3a("uLP", LP); main.v3a("uLC", LC); main.fa("uLR", LR)
        main.i("uSunOn", 1 if s.sun else 0)
        if s.sun: main.v3("uSunD", *s.sun["d"]); main.v3("uSunC", *s.sun["c"])
        main.f("uShBias", 0.0015); main.i("uTex", 0); main.i("uSh", 1)
        gl("glActiveTexture", 0x84C1); F("glBindTexture", None, u32, u32)(GL_TEXTURE_2D, g["sh"].depth); gl("glActiveTexture", 0x84C0)
        for it in s.items:
            tid = tex_of(it["tex"]) if it["tex"] is not None else g["white"]; F("glBindTexture", None, u32, u32)(GL_TEXTURE_2D, tid)
            main.i("uUseTex", 1 if it["tex"] is not None else 0); main.v3("uAlb", *it["col"]); main.v3("uEmit", *it["emit"]); main.f("uSpec", it["spec"]); main.f("uShin", it["shin"]); main.f("uWrap", it["wrap"])
            st.draw(it["g"])
        spr = g["spr"]; spr.use(); spr.m4("uVP", cam.vp()); spr.i("uTex", 0); del_t = []
        gl("glEnable", GL_BLEND); gl("glDepthMask", 0); gl("glBlendFunc", 1, 1); spr.i("uMode", 0)
        for gw in s.glows:
            c_ = gw["p"]; r = gw["r"]; spr.v3("uCol", *gw["c"]); spr.f("uK", gw["k"])
            R, U = cam.right * r, cam.up * r; st.draw(_tri(np.array([c_ - R - U, c_ + R - U, c_ + R + U, c_ - R - U, c_ + R + U, c_ - R + U], np.float32), V(0, 0, 1), np.array([[0, 0], [1, 0], [1, 1], [0, 0], [1, 1], [0, 1]], np.float32)))
        spr.i("uMode", 2)
        for (a, b, w0, w1, col, k) in s.shafts:
            spr.v3("uCol", *col); spr.f("uK", k); dd = norm(b - a); mid = (a + b) / 2; side_ = norm(np.cross(dd, norm(cam.pos - mid)))
            P = np.array([a - side_ * w0, a + side_ * w0, b + side_ * w1, a - side_ * w0, b + side_ * w1, b - side_ * w1], np.float32); st.draw(_tri(P, V(0, 0, 1), np.array([[0, 0], [1, 0], [1, 1], [0, 0], [1, 1], [0, 1]], np.float32)))
        gl("glDisable", GL_BLEND); gl("glDepthMask", 1)
        # character billboards
        camxz = norm(V(cam.fwd[0], 0, cam.fwd[2])); rgt = norm(np.cross(V(0, 1, 0), camxz))
        for ch in s.chars:
            sc = cam.to_screen(ch["p"] + V(0, ch["H"] * .5, 0))
            if sc is None: continue
            Hpx = int(min(1500, max(220, ch["H"] * cam.f / sc[2]))); amb = np.clip(s._amb_at(ch["p"] + V(0, ch["H"] * .5, 0)), 0, 1.7)
            best = None
            for (lp, lc, rng) in s.lights:
                d = lp - ch["p"]; w = float(lc.max()) / (1 + (np.linalg.norm(d) / rng) ** 2)
                if best is None or w > best[0]: best = (w, lc, d)
            if s.sun and (best is None or float(s.sun["c"].max()) > best[0]): best = (float(s.sun["c"].max()), s.sun["c"], -s.sun["d"])
            rimcol = tuple(int(min(255, v * 255 * 1.2)) for v in (best[1][::-1] if best else (1, .8, .6))); side = 1 if (best and float(best[2] @ cam.right) > 0) else -1
            lay = draw_toon(None, 0, 0, Hpx, ch["spec"], tt, amb, rimcol, side, ret_layer=True, **ch["pose"]); L, ox, oy = lay
            if ch["pose"].get("lie"): L = np.ascontiguousarray(np.rot90(L, 1)); ox, oy = oy, L.shape[0] - 1 - ox + 0.16 * Hpx
            lh, lw = L.shape[:2]; k = ch["H"] / Hpx; tid = make_tex(L[..., [2, 1, 0, 3]].copy(), mip=False, repeat=False, aniso=False); del_t.append(tid); F("glBindTexture", None, u32, u32)(GL_TEXTURE_2D, tid)
            p = ch["p"]; bl = p - rgt * ox * k - V(0, (lh - oy) * k, 0); br = p + rgt * (lw - ox) * k - V(0, (lh - oy) * k, 0); tl = bl + V(0, lh * k, 0); tr_ = br + V(0, lh * k, 0)
            spr.i("uMode", 1); st.draw(np.concatenate([_tri(np.array([bl, br, tr_, bl, tr_, tl], np.float32), V(0, 0, 1), np.array([[0, 0], [1, 0], [1, 1], [0, 0], [1, 1], [0, 1]], np.float32))]))
        # contact shadows
        gl("glEnable", GL_BLEND); gl("glBlendFunc", 0x302, 0x303); gl("glDepthMask", 0); spr.i("uMode", 3); spr.f("uA", .55)
        for ch in s.chars:
            p = ch["p"]; w = ch["H"] * .26; st.draw(_tri(np.array([[p[0] - w, p[1] + .02, p[2] - w * .5], [p[0] + w, p[1] + .02, p[2] - w * .5], [p[0] + w, p[1] + .02, p[2] + w * .5], [p[0] - w, p[1] + .02, p[2] - w * .5], [p[0] + w, p[1] + .02, p[2] + w * .5], [p[0] - w, p[1] + .02, p[2] + w * .5]], np.float32), V(0, 1, 0), np.array([[0, 0], [1, 0], [1, 1], [0, 0], [1, 1], [0, 1]], np.float32)))
        gl("glDisable", GL_BLEND); gl("glDepthMask", 1)
        for t in del_t: x = u32(t); F("glDeleteTextures", None, i32, C.POINTER(u32))(1, C.byref(x))
        col = fbo.read(0)[..., :3][..., ::-1].copy(); nrm = None; dep = fbo.read_depth()
        return s._post(cam, col, nrm, dep, focus, dof, rays, outline, tone, bloom)
    def _post(s, cam, col, nrm, dep, focus, dof, rays, outline, tone, bloom):
        n_, f_ = cam.near, cam.far; z = 2 * n_ * f_ / (f_ + n_ - (2 * dep - 1) * (f_ - n_)); z = np.where(dep >= 0.9999, f_, z).astype(np.float32)
        img = col
        if outline > 0:
            zi = 1.0 / (z + .05); lap = np.abs(cv2.Laplacian(zi, cv2.CV_32F, ksize=1)); gx = cv2.Sobel(zi, cv2.CV_32F, 1, 0, ksize=3); gy = cv2.Sobel(zi, cv2.CV_32F, 0, 1, ksize=3)
            e = (lap * 2.5 + np.sqrt(gx * gx + gy * gy) * 0.5) / (zi + 1e-3) ; m = np.clip((e - .03) * 10.0, 0, 1) * np.clip(1.25 - z / 70, .2, 1); m = cv2.dilate(m, np.ones((3, 3), np.uint8)) if W > 900 else m; m = (m * outline * .95)[..., None]
            img = (img.astype(np.float32) * (1 - m) + OUTL[::-1][None, None, :] * m)
        else: img = img.astype(np.float32)
        if focus is not None and dof > 0:
            coc = np.clip((np.abs(z - focus) - focus * .35) / (focus * 1.1 + 1e-3) * dof, 0, 1)[..., None]; iu = np.clip(img, 0, 255).astype(np.uint8); b1 = cv2.GaussianBlur(iu, (0, 0), 2.2).astype(np.float32); b2 = cv2.GaussianBlur(cv2.resize(iu, (W // 2, H // 2)), (0, 0), 3.0); b2 = cv2.resize(b2, (W, H)).astype(np.float32)
            img = np.where(coc < .5, img * (1 - coc * 2) + b1 * (coc * 2), b1 * (2 - coc * 2) + b2 * (coc * 2 - 1))
        src = s.rays_src(cam)
        if rays > 0 and src:
            small = cv2.resize(img, (W // 2, H // 2)); lum = small.mean(2) / 255.0; small = small * np.clip((lum - .62) / .38, 0, 1)[..., None]; acc = np.zeros_like(small)
            for (sx, sy, k) in src:
                a_ = np.zeros_like(small); cx, cy = sx / 2, sy / 2
                for i in range(1, 15):
                    sc = 1 - i * .03; M = np.float32([[sc, 0, cx * (1 - sc)], [0, sc, cy * (1 - sc)]]); a_ += cv2.warpAffine(small, M, (W // 2, H // 2)) * (1 - i / 16.0)
                acc += a_ / 12.0 * k
            img = img + cv2.resize(acc, (W, H)) * .55 * rays
        if bloom > 0:
            sm_ = cv2.resize(img, (W // 4, H // 4)); br_ = np.clip(sm_ - 170, 0, 255); bl = cv2.GaussianBlur(br_, (0, 0), 6); img = img + cv2.resize(bl, (W, H)) * bloom * 1.6
        if tone != (1, 1, 1): img = img * np.array(tone[::-1], np.float32)[None, None, :]
        img = np.clip(img, 0, 255).astype(np.uint8)
        bl_ = cv2.GaussianBlur(img, (0, 0), 1.2); img = cv2.addWeighted(img, 1.9, bl_, -0.9, 0)
        return img
    def rays_src(s, cam):
        out = []
        for gw in s.glows:
            if gw["ray"]:
                sc = cam.to_screen(gw["p"])
                if sc: out.append((sc[0], sc[1], gw["k"]))
        return out
