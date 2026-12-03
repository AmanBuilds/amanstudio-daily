"""Voice prep + generative music + SFX + ducked mix. No sample libraries needed (everything is synthesised)."""
import numpy as np, subprocess, os
from scipy import signal
from scipy.io import wavfile

SR = 44100

def prepare_voice(src, dst, tempo=1.15, squeeze=True):
    """Trim silence, squeeze long pauses (>0.34s -> 0.27s), speed up to reference storyteller pace, mono 44.1k wav."""
    flt = "silenceremove=start_periods=1:start_threshold=-42dB:start_silence=0.02,areverse,silenceremove=start_periods=1:start_threshold=-42dB:start_silence=0.04,areverse"
    if squeeze: flt += ",silenceremove=stop_periods=-1:stop_duration=0.30:stop_threshold=-42dB:stop_silence=0.20"
    if tempo and abs(tempo - 1) > 0.01: flt += f",atempo={min(tempo, 1.25)}"
    subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error", "-y", "-i", src, "-af", flt, "-ac", "1", "-ar", str(SR), dst], check=True)
    sr, x = wavfile.read(dst); return len(x) / sr

class Mixer:
    def __init__(self, duration, seed=9):
        self.D = duration; self.N = int(SR * duration); self.t = np.arange(self.N) / SR; self.rs = np.random.RandomState(seed)
        self.L = np.zeros(self.N, np.float32); self.R = np.zeros(self.N, np.float32); self.gain = 1.0
    # ---- filters
    def noise(self): return self.rs.randn(self.N).astype(np.float32)
    def lp(self, x, f, o=2): return signal.sosfilt(signal.butter(o, f, 'lp', fs=SR, output='sos'), x)
    def hp(self, x, f, o=2): return signal.sosfilt(signal.butter(o, f, 'hp', fs=SR, output='sos'), x)
    def bp(self, x, a, b, o=2): return signal.sosfilt(signal.butter(o, [a, b], 'bp', fs=SR, output='sos'), x)
    def env(self, t0, t1, att, rel):
        t = self.t; e = np.zeros(self.N, np.float32); a = (t >= t0) & (t < t0 + att); e[a] = (t[a] - t0) / max(att, 1e-3)
        m = (t >= t0 + att) & (t < t1 - rel); e[m] = 1; r = (t >= t1 - rel) & (t < t1); e[r] = (t1 - t[r]) / max(rel, 1e-3); return e
    def dec(self, t0, k): return np.exp(-np.clip(self.t - t0, 0, None) * k) * (self.t >= t0)
    def add(self, x, pos=0.0): self.L += x * self.gain * (1 - pos * 0.1); self.R += x * self.gain * (1 + pos * 0.1)

    # ---- beds
    def ambience(self, kinds, level=1.0):
        t = self.t
        if "ocean" in kinds or "wind" in kinds:
            oc = self.lp(self.noise(), 420) * (0.55 + 0.45 * np.sin(2 * np.pi * 0.11 * t)) * 0.9 if "ocean" in kinds else 0
            wd = self.bp(self.noise(), 250, 1100) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.07 * t + 1)) * 0.25
            bed = ((oc * 0.9 + wd) * 0.9 * level).astype(np.float32); self.L += bed; self.R += bed  # near-mono like the reference
        if "city" in kinds: self.add(self.bp(self.noise(), 200, 1400) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.2 * t)) * 0.05 * level)
        if "room" in kinds: self.add(self.lp(self.noise(), 160) * 0.05 * level)

    def music(self, mood="mystery", level=1.0):
        """Generative bed: slow minor pad + deep drone + sparse bell notes (+ pulse for 'tension')."""
        t = self.t; D = self.D
        roots = {"mystery": [110.0, 98.0, 87.31, 98.0], "tension": [82.41, 77.78, 73.42, 77.78], "sad": [110.0, 87.31, 98.0, 82.41]}[mood if mood in ("mystery", "tension", "sad") else "mystery"]
        seg = 8.0; pad = np.zeros(self.N, np.float32)
        for i in range(int(D / seg) + 2):
            f0 = roots[i % len(roots)]; t0 = i * seg; e = self.env(t0, t0 + seg + 2.5, 2.5, 3.0)
            for ratio, a in ((1, .5), (1.5, .32), (2, .28), (2.4, .18), (3, .12)):
                pad += (np.sin(2 * np.pi * f0 * ratio * t + 0.3 * np.sin(2 * np.pi * 0.2 * t)) * e * a).astype(np.float32)
        pad *= 0.06 * level; drone = np.sin(2 * np.pi * 110 * t) * 0.02 * level * (0.7 + 0.3 * np.sin(2 * np.pi * 0.17 * t))
        self.add((pad + drone).astype(np.float32))
        scale = [220.0, 261.63, 293.66, 329.63, 392.0, 440.0]; k = 0; tt_ = 1.5
        while tt_ < D - 1:
            f = scale[(k * 3 + int(tt_)) % len(scale)]; self.add((np.sin(2 * np.pi * f * (t - tt_)) * self.dec(tt_, 1.6) * 0.035 * level).astype(np.float32), self.rs.uniform(-1, 1))
            tt_ += self.rs.uniform(3.0, 5.5) if mood != "tension" else self.rs.uniform(5, 8); k += 1
        if mood == "tension":
            tp = 0.0
            while tp < D: self.add((np.sin(2 * np.pi * 70 * (t - tp)) * self.dec(tp, 14) * 0.05 * level).astype(np.float32)); tp += 1.1

    # ---- SFX
    def click(self, t0, amp=0.28, f=140):
        i = int(t0 * SR); n = int(0.012 * SR)
        if i < 0 or i + n >= self.N: return
        x = np.zeros(self.N, np.float32); k = np.arange(n)
        c = (self.rs.randn(n) * np.exp(-k / (0.0018 * SR))).astype(np.float32)
        c = self.hp(c, 1500) * amp + np.sin(2 * np.pi * f * k / SR) * np.exp(-k / (0.004 * SR)) * amp * 0.6; x[i:i + n] = c; self.add(x, self.rs.uniform(-1, 1))

    def typing(self, t0, nchars, cps): 
        for k in range(nchars):
            if k % 6 != 3: self.click(t0 + k / cps, 0.2)

    def sfx(self, name, t0, dur=1.0, gain=1.0):
        self.gain = gain; self._sfx(name, t0, dur); self.gain = 1.0

    def _sfx(self, name, t0, dur=1.0):
        t = self.t
        if name == "whoosh": self.add(self.bp(self.noise(), 700, 6000) * self.env(t0 - 0.05, t0 + 0.35, 0.15, 0.15) * 0.45)
        elif name == "thud": self.add((np.sin(2 * np.pi * 85 * (t - t0)) * self.dec(t0, 30) * 0.5).astype(np.float32)); self.add((self.bp(self.noise(), 400, 3000) * self.dec(t0, 40) * 0.18).astype(np.float32))
        elif name == "boom": self.add((np.sin(2 * np.pi * 58 * (t - t0)) * self.dec(t0, 2.4) * 0.55 + self.bp(self.noise(), 90, 260) * self.dec(t0, 3) * 0.3).astype(np.float32))
        elif name == "ping": self.add((np.sin(2 * np.pi * 2480 * (t - t0)) * self.dec(t0, 8) * 0.14).astype(np.float32)); self.add((np.sin(2 * np.pi * 3120 * (t - t0)) * self.dec(t0, 9) * 0.09).astype(np.float32))
        elif name == "riser": self.add(self.hp(self.noise(), 1500) * self.env(t0, t0 + dur, dur * 0.9, 0.02) * 0.24)
        elif name == "heartbeat":
            for k in range(int(dur / 0.9) + 1):
                for off, a in ((0, .55), (0.28, .45)): self.add((np.sin(2 * np.pi * 68 * (t - (t0 + k * 0.9 + off))) * self.dec(t0 + k * 0.9 + off, 18) * a).astype(np.float32))
        elif name == "alarm": self.add((np.sin(2 * np.pi * (120 + 30 * (np.sin(2 * np.pi * 3 * t) > 0)) * t) * self.env(t0, t0 + dur, 0.4, 0.4) * 0.06).astype(np.float32))
        elif name == "scribble": self.add(self.bp(self.noise(), 2200, 5500) * self.env(t0, t0 + dur, 0.05, 0.15) * (0.5 + 0.5 * np.sin(2 * np.pi * 14 * t)) * 0.16, 0.4)
        elif name == "paper": self.add(self.bp(self.noise(), 400, 3000) * self.dec(t0, 25) * 0.2)
        elif name == "ticks":
            for k in range(int(dur * 14)): self.click(t0 + self.rs.uniform(0, dur), 0.12, 900)
        elif name == "gull":
            for k in range(max(1, int(dur / 0.9))):
                a = t0 + self.rs.uniform(0, dur); f0 = self.rs.uniform(2200, 3200); d = self.rs.uniform(0.18, 0.35); e = self.env(a, a + d, 0.02, d * 0.7)
                self.add((np.sin(2 * np.pi * np.cumsum(f0 + 600 * np.sin(2 * np.pi * self.rs.uniform(8, 14) * (t - a))) / SR) * e * 0.05).astype(np.float32), self.rs.uniform(-1, 1))
        elif name == "crowd": self.add(self.bp(self.noise(), 300, 1600) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.35 * t)) * self.env(t0, t0 + dur, 0.8, 1.0) * 0.1)
        elif name == "horn":
            h = sum(np.sin(2 * np.pi * f * t) * a for f, a in ((98, 1), (147, .6), (196, .4), (245, .2))) * self.env(t0, t0 + 2.5, 0.15, 1.2) * 0.1; self.add(self.lp(h.astype(np.float32), 900))
        elif name == "rush": self.add(self.hp(self.noise(), 600) * self.env(t0, t0 + dur, 0.5, 0.4) * 0.16); self.add(self.bp(self.noise(), 100, 500) * self.env(t0, t0 + dur, 0.5, 0.4) * 0.25)

    def mix(self, voice_wav, voice_start, out_wav, voice_gain=1.0):
        bed = np.stack([self.hp(self.L, 95), self.hp(self.R, 95)], 1)  # keep sub-bass out (reference has ~3% below 100 Hz)
        sr, v = wavfile.read(voice_wav); v = v.astype(np.float32) / 32768
        if v.ndim > 1: v = v.mean(1)
        act = v[np.abs(v) > 0.02]; v = np.clip(v * (0.16 / (np.sqrt((act ** 2).mean()) + 1e-6)) * voice_gain, -0.95, 0.95)
        vv = np.zeros(self.N, np.float32); p = int(voice_start * SR); n = min(len(v), self.N - p); vv[p:p + n] = v[:n]
        ve = self.lp(np.abs(vv), 5, 1); ve = np.clip(ve / 0.1, 0, 1); duck = (1 - 0.55 * ve)[:, None]
        mix = bed * duck * 0.8 + vv[:, None]
        mix *= (0.9 / (np.max(np.abs(mix)) + 1e-9)); mix = np.tanh(mix * 1.1)
        fade = np.ones(self.N); fade[-int(0.4 * SR):] = np.linspace(1, 0, int(0.4 * SR)); mix *= fade[:, None]
        wavfile.write(out_wav, SR, (mix * 32767 * 0.9).astype(np.int16))
