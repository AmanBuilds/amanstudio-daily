"""Minimal OpenGL 3.3 wrapper over ctypes (EGL surfaceless + Mesa llvmpipe). No third-party GL libs."""
import ctypes as C, os, numpy as np, math
os.environ.setdefault("EGL_PLATFORM", "surfaceless")
_egl = C.CDLL("libEGL.so.1"); _egl.eglGetProcAddress.restype = C.c_void_p; _egl.eglGetProcAddress.argtypes = [C.c_char_p]
_P = C.c_void_p
def _init():
    gp = C.CFUNCTYPE(_P, C.c_uint, _P, _P)(_egl.eglGetProcAddress(b"eglGetPlatformDisplayEXT")); dpy = gp(0x31DD, None, None)
    a, b = C.c_int(), C.c_int(); _egl.eglInitialize.argtypes = [_P, C.POINTER(C.c_int), C.POINTER(C.c_int)]; _egl.eglInitialize(_P(dpy), C.byref(a), C.byref(b)); _egl.eglBindAPI(0x30A2)
    attr = (C.c_int * 13)(0x3040, 0x8, 0x3033, 0x1, 0x3024, 8, 0x3023, 8, 0x3022, 8, 0x3038, 0x3038, 0); cfg = _P(); n = C.c_int()
    _egl.eglChooseConfig.argtypes = [_P, _P, _P, C.c_int, C.POINTER(C.c_int)]; _egl.eglChooseConfig(_P(dpy), attr, C.byref(cfg), 1, C.byref(n))
    ca = (C.c_int * 7)(0x3098, 3, 0x30FB, 3, 0x30FD, 1, 0x3038); _egl.eglCreateContext.restype = _P; _egl.eglCreateContext.argtypes = [_P, _P, _P, _P]
    ctx = _egl.eglCreateContext(_P(dpy), cfg, None, ca); _egl.eglMakeCurrent.argtypes = [_P] * 4; assert _egl.eglMakeCurrent(_P(dpy), None, None, _P(ctx)) == 1
_init()
_f = {}
def F(name, res=None, *args):
    if name in _f: return _f[name]
    p = _egl.eglGetProcAddress(name.encode()); assert p, name
    fn = C.CFUNCTYPE(res, *args)(p); _f[name] = fn; return fn
i32, u32, f32, vp, cp = C.c_int, C.c_uint, C.c_float, C.c_void_p, C.c_char_p
GL_TRIANGLES = 4; GL_FLOAT = 0x1406; GL_ARRAY_BUFFER = 0x8892; GL_STREAM_DRAW = 0x88E0; GL_STATIC_DRAW = 0x88E4
GL_DEPTH_TEST = 0xB71; GL_BLEND = 0xBE2; GL_CULL_FACE = 0xB44; GL_TEXTURE_2D = 0xDE1; GL_RGBA = 0x1908; GL_RGB = 0x1907; GL_UNSIGNED_BYTE = 0x1401
GL_FRAMEBUFFER = 0x8D40; GL_COLOR_BUFFER_BIT = 0x4000; GL_DEPTH_BUFFER_BIT = 0x100; GL_FRAGMENT_SHADER = 0x8B30; GL_VERTEX_SHADER = 0x8B31
GL_DEPTH_COMPONENT32F = 0x8CAC; GL_DEPTH_COMPONENT = 0x1902; GL_DEPTH_ATTACHMENT = 0x8D00; GL_COLOR_ATTACHMENT0 = 0x8CE0

def compile_program(vs, fs):
    def sh(t, src):
        s = F("glCreateShader", u32, u32)(t); b = src.encode(); arr = C.c_char_p(b); F("glShaderSource", None, u32, i32, C.POINTER(C.c_char_p), vp)(s, 1, C.byref(arr), None); F("glCompileShader", None, u32)(s)
        ok = i32(); F("glGetShaderiv", None, u32, u32, C.POINTER(i32))(s, 0x8B81, C.byref(ok))
        if not ok.value:
            buf = C.create_string_buffer(4096); F("glGetShaderInfoLog", None, u32, i32, vp, cp)(s, 4096, None, buf); raise RuntimeError(buf.value.decode())
        return s
    p = F("glCreateProgram", u32)(); F("glAttachShader", None, u32, u32)(p, sh(GL_VERTEX_SHADER, vs)); F("glAttachShader", None, u32, u32)(p, sh(GL_FRAGMENT_SHADER, fs)); F("glLinkProgram", None, u32)(p)
    ok = i32(); F("glGetProgramiv", None, u32, u32, C.POINTER(i32))(p, 0x8B82, C.byref(ok))
    if not ok.value:
        buf = C.create_string_buffer(4096); F("glGetProgramInfoLog", None, u32, i32, vp, cp)(p, 4096, None, buf); raise RuntimeError(buf.value.decode())
    return p

class Prog:
    def __init__(s, vs, fs): s.id = compile_program(vs, fs); s.loc = {}
    def use(s): F("glUseProgram", None, u32)(s.id)
    def L(s, n):
        if n not in s.loc: s.loc[n] = F("glGetUniformLocation", i32, u32, cp)(s.id, n.encode())
        return s.loc[n]
    def i(s, n, v): F("glUniform1i", None, i32, i32)(s.L(n), v)
    def f(s, n, v): F("glUniform1f", None, i32, f32)(s.L(n), v)
    def v2(s, n, a, b): F("glUniform2f", None, i32, f32, f32)(s.L(n), a, b)
    def v3(s, n, a, b, c): F("glUniform3f", None, i32, f32, f32, f32)(s.L(n), a, b, c)
    def v3a(s, n, arr):
        a = np.ascontiguousarray(arr, np.float32).reshape(-1, 3); F("glUniform3fv", None, i32, i32, vp)(s.L(n), len(a), a.ctypes.data_as(vp))
    def fa(s, n, arr):
        a = np.ascontiguousarray(arr, np.float32).reshape(-1); F("glUniform1fv", None, i32, i32, vp)(s.L(n), len(a), a.ctypes.data_as(vp))
    def m4(s, n, m): a = np.ascontiguousarray(np.asarray(m, np.float32).T); F("glUniformMatrix4fv", None, i32, i32, u32, vp)(s.L(n), 1, 0, a.ctypes.data_as(vp))

def gen(fn):
    x = u32(); F(fn, None, i32, C.POINTER(u32))(1, C.byref(x)); return x.value
def make_tex(img, mip=True, repeat=True, rgba=False, aniso=True):
    t = gen("glGenTextures"); F("glBindTexture", None, u32, u32)(GL_TEXTURE_2D, t)
    h, w = img.shape[:2]; a = np.ascontiguousarray(img[::-1])
    fmt = GL_RGBA if img.shape[2] == 4 else GL_RGB
    F("glPixelStorei", None, u32, i32)(0xCF5, 1)
    F("glTexImage2D", None, u32, i32, i32, i32, i32, i32, u32, u32, vp)(GL_TEXTURE_2D, 0, GL_RGBA, w, h, 0, fmt, GL_UNSIGNED_BYTE, a.ctypes.data_as(vp))
    P = F("glTexParameteri", None, u32, u32, i32); P(GL_TEXTURE_2D, 0x2801, 0x2703 if mip else 0x2601); P(GL_TEXTURE_2D, 0x2800, 0x2601)
    P(GL_TEXTURE_2D, 0x2802, 0x2901 if repeat else 0x812F); P(GL_TEXTURE_2D, 0x2803, 0x2901 if repeat else 0x812F)
    if mip: F("glGenerateMipmap", None, u32)(GL_TEXTURE_2D)
    if aniso: F("glTexParameterf", None, u32, u32, f32)(GL_TEXTURE_2D, 0x84FE, 8.0)
    return t
def update_tex(t, img):
    F("glBindTexture", None, u32, u32)(GL_TEXTURE_2D, t); h, w = img.shape[:2]; a = np.ascontiguousarray(img[::-1])
    F("glTexSubImage2D", None, u32, i32, i32, i32, i32, i32, u32, u32, vp)(GL_TEXTURE_2D, 0, 0, 0, w, h, GL_RGBA if img.shape[2] == 4 else GL_RGB, GL_UNSIGNED_BYTE, a.ctypes.data_as(vp))

class FBO:
    def __init__(s, w, h, ncol=2, depth_tex=True):
        s.w, s.h = w, h; s.id = gen("glGenFramebuffers"); F("glBindFramebuffer", None, u32, u32)(GL_FRAMEBUFFER, s.id); s.cols = []
        for k in range(ncol):
            t = gen("glGenTextures"); F("glBindTexture", None, u32, u32)(GL_TEXTURE_2D, t)
            F("glTexImage2D", None, u32, i32, i32, i32, i32, i32, u32, u32, vp)(GL_TEXTURE_2D, 0, GL_RGBA, w, h, 0, GL_RGBA, GL_UNSIGNED_BYTE, None)
            P = F("glTexParameteri", None, u32, u32, i32); P(GL_TEXTURE_2D, 0x2801, 0x2601); P(GL_TEXTURE_2D, 0x2800, 0x2601); P(GL_TEXTURE_2D, 0x2802, 0x812F); P(GL_TEXTURE_2D, 0x2803, 0x812F)
            F("glFramebufferTexture2D", None, u32, u32, u32, u32, i32)(GL_FRAMEBUFFER, GL_COLOR_ATTACHMENT0 + k, GL_TEXTURE_2D, t, 0); s.cols.append(t)
        s.depth = gen("glGenTextures"); F("glBindTexture", None, u32, u32)(GL_TEXTURE_2D, s.depth)
        F("glTexImage2D", None, u32, i32, i32, i32, i32, i32, u32, u32, vp)(GL_TEXTURE_2D, 0, GL_DEPTH_COMPONENT32F, w, h, 0, GL_DEPTH_COMPONENT, GL_FLOAT, None)
        P = F("glTexParameteri", None, u32, u32, i32); P(GL_TEXTURE_2D, 0x2801, 0x2600); P(GL_TEXTURE_2D, 0x2800, 0x2600); P(GL_TEXTURE_2D, 0x2802, 0x812F); P(GL_TEXTURE_2D, 0x2803, 0x812F)
        F("glFramebufferTexture2D", None, u32, u32, u32, u32, i32)(GL_FRAMEBUFFER, GL_DEPTH_ATTACHMENT, GL_TEXTURE_2D, s.depth, 0)
        if ncol: 
            arr = (u32 * ncol)(*[GL_COLOR_ATTACHMENT0 + k for k in range(ncol)]); F("glDrawBuffers", None, i32, vp)(ncol, C.cast(arr, vp))
        else: F("glDrawBuffer", None, u32)(0); F("glReadBuffer", None, u32)(0)
        st = F("glCheckFramebufferStatus", u32, u32)(GL_FRAMEBUFFER); assert st == 0x8CD5, hex(st)
    def bind(s): F("glBindFramebuffer", None, u32, u32)(GL_FRAMEBUFFER, s.id); F("glViewport", None, i32, i32, i32, i32)(0, 0, s.w, s.h)
    def read(s, k=0):
        F("glBindFramebuffer", None, u32, u32)(GL_FRAMEBUFFER, s.id); F("glReadBuffer", None, u32)(GL_COLOR_ATTACHMENT0 + k)
        buf = np.empty((s.h, s.w, 4), np.uint8); F("glReadPixels", None, i32, i32, i32, i32, u32, u32, vp)(0, 0, s.w, s.h, GL_RGBA, GL_UNSIGNED_BYTE, buf.ctypes.data_as(vp)); return buf[::-1]
    def read_depth(s):
        F("glBindFramebuffer", None, u32, u32)(GL_FRAMEBUFFER, s.id); buf = np.empty((s.h, s.w), np.float32)
        F("glReadPixels", None, i32, i32, i32, i32, u32, u32, vp)(0, 0, s.w, s.h, GL_DEPTH_COMPONENT, GL_FLOAT, buf.ctypes.data_as(vp)); return buf[::-1]

class Stream:
    """dynamic vertex stream: pos3 nrm3 uv2"""
    def __init__(s):
        s.vao = gen("glGenVertexArrays"); s.vbo = gen("glGenBuffers"); F("glBindVertexArray", None, u32)(s.vao); F("glBindBuffer", None, u32, u32)(GL_ARRAY_BUFFER, s.vbo)
        for k, (n, off) in enumerate(((3, 0), (3, 12), (2, 24))):
            F("glEnableVertexAttribArray", None, u32)(k); F("glVertexAttribPointer", None, u32, i32, u32, u8 if False else C.c_ubyte, i32, vp)(k, n, GL_FLOAT, 0, 32, off)
    def draw(s, verts):
        v = np.ascontiguousarray(verts, np.float32); F("glBindVertexArray", None, u32)(s.vao); F("glBindBuffer", None, u32, u32)(GL_ARRAY_BUFFER, s.vbo)
        F("glBufferData", None, u32, C.c_ssize_t, vp, u32)(GL_ARRAY_BUFFER, v.nbytes, v.ctypes.data_as(vp), GL_STREAM_DRAW); F("glDrawArrays", None, u32, i32, i32)(GL_TRIANGLES, 0, len(v))

def gl(name, *a):
    sig = {"glEnable": (None, u32), "glDisable": (None, u32), "glClearColor": (None, f32, f32, f32, f32), "glClear": (None, u32), "glDepthMask": (None, C.c_ubyte),
           "glDepthFunc": (None, u32), "glBlendFunc": (None, u32, u32), "glCullFace": (None, u32), "glActiveTexture": (None, u32), "glBindTexture": (None, u32, u32),
           "glPolygonOffset": (None, f32, f32), "glColorMask": (None, C.c_ubyte, C.c_ubyte, C.c_ubyte, C.c_ubyte), "glViewport": (None, i32, i32, i32, i32), "glBlendFuncSeparate": (None, u32, u32, u32, u32)}[name]
    F(name, *sig)(*a)
