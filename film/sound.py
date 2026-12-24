import numpy as np, wave, sys
sys.argv = ['x']
import render as R
SR = 48000; N = int(SR * R.T); t = np.arange(N) / SR; rng = np.random.default_rng(21)
out = np.zeros(N)
def lp(x, k): ker = np.ones(k) / k; return np.convolve(x, ker, 'same')
def add(sig, st, g=1.0):
    i = int(st * SR); j = min(N, i + len(sig)); out[i:j] += sig[:j - i] * g
# cave: low wind + drip
out += lp(rng.standard_normal(N), 300) * 0.25 * (0.7 + 0.3 * np.sin(2 * np.pi * 0.05 * t))
out += sum(np.sin(2 * np.pi * f * t) for f in (49, 73.5)) * 0.03 * np.clip(t / 3, 0, 1) * np.clip((R.T - t) / 2, 0, 1)
for d in (1.7, 4.9, 9.3, 14.1):
    x = np.arange(int(SR * 0.4)) / SR; add(np.sin(2 * np.pi * (1800 - 900 * x / 0.4) * x) * np.exp(-x / 0.05), d, 0.05)
def whoosh(st, d=1.2, g=0.22):
    x = np.arange(int(SR * d)) / SR; n = lp(rng.standard_normal(len(x)), 4); add(n * np.sin(np.pi * x / d) ** 2, st, g)
def tick(st, g=0.06, f=2400):
    x = np.arange(int(SR * 0.03)) / SR; add(np.sin(2 * np.pi * f * x) * np.exp(-x / 0.005), st, g)
whoosh(2.8, 3.0, 0.2)
for k in range(23): tick(R.MEAS0 + k * 1.4 / 22, 0.03, 3000)
for j in range(4): tick(R.HOLE0 + j * 0.35, 0.09, 1600)
def flute(f, dur):
    x = np.arange(int(SR * (dur + 0.35))) / SR
    vib = 1 + 0.004 * np.sin(2 * np.pi * 5.5 * x) * np.clip((x - 0.25) / 0.3, 0, 1)
    ph = 2 * np.pi * np.cumsum(f * vib) / SR
    tone = np.sin(ph) + 0.22 * np.sin(2 * ph) + 0.07 * np.sin(3 * ph)
    br = rng.standard_normal(len(x)); br = br - lp(br, 6); br = lp(br, 2) * 0.25
    chiff = rng.standard_normal(len(x)) * np.exp(-x / 0.03) * 0.5
    env = np.clip(x / 0.07, 0, 1) * np.clip((dur + 0.35 - x) / 0.3, 0, 1)
    return (tone + br + chiff) * env
for k, s in enumerate(R.SCALE_T): add(flute(R.NOTES[k][2], 0.85), s, 0.22 if k < 4 else 0.12)
for s, n, d in R.MELT: add(flute(R.NOTES[n][2], d * 0.92), s, 0.24)
x = np.arange(int(SR * 4)) / SR
add(np.sin(2 * np.pi * (45 * np.exp(-x) + 30) * x) * np.exp(-x / 1.2), R.V0 + 0.8, 0.5)
add(sum(np.sin(2 * np.pi * f * x) for f in (98, 116.5, 146.8, 196)) * np.exp(-x / 1.6) * np.clip(x / 0.1, 0, 1), R.V0 + 0.8, 0.06)
# cave reverb: long, dark
ir_n = int(SR * 3.5); ir = lp(rng.standard_normal(ir_n), 3) * np.exp(-np.arange(ir_n) / (SR * 0.9)); ir[0] = 0
wet = np.fft.irfft(np.fft.rfft(out, 2 * N) * np.fft.rfft(ir, 2 * N))[:N]
out = out + wet / np.abs(wet).max() * np.abs(out).max() * 0.55
out = np.tanh(out * 1.2); out = out / np.abs(out).max() * 0.89
with wave.open('sound.wav', 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.stack([out, out], 1) * 32767).astype('<i2').tobytes())
print('ok')
