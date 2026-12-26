# Trilha original (feita do zero, sem direitos de terceiros) para o Reel de apresentação: 26 s, 120 BPM, Lá menor.
import numpy as np, wave, sys
SR = 48000; DUR = 26.0; N = int(SR * DUR)
t = np.arange(N) / SR
rng = np.random.default_rng(7)
L = np.zeros(N); R = np.zeros(N)
BEAT = 0.5

def nf(midi): return 440.0 * 2 ** ((midi - 69) / 12)
def add(sig, start, gl=1.0, gr=1.0):
    i = int(start * SR)
    if i >= N: return
    n = min(len(sig), N - i)
    L[i:i+n] += sig[:n] * gl; R[i:i+n] += sig[:n] * gr
def env_adsr(n, a, d, s, r, sr=SR):
    e = np.ones(n) * s
    na, nd, nr = int(a*sr), int(d*sr), int(r*sr)
    na = max(na, 1)
    e[:na] = np.linspace(0, 1, na)
    if nd > 0: e[na:na+nd] = np.linspace(1, s, min(nd, max(n-na, 0)))[:len(e[na:na+nd])]
    if nr > 0: e[-nr:] *= np.linspace(1, 0, nr)
    return e
def onepole_lp(x, fc):
    # filtro passa-baixa simples via FFT (resposta de 1 polo)
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1/SR)
    return np.fft.irfft(X / np.sqrt(1 + (f/fc)**2), len(x))
def bandlimit(x, lo, hi):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1/SR)
    X[(f < lo) | (f > hi)] = 0
    return np.fft.irfft(X, len(x))

# Acordes (1 compasso = 2 s): Am  F  C  G
CH = [[57, 60, 64], [53, 57, 60], [48, 55, 60], [55, 59, 62]]
ROOT = [45, 41, 48, 43]
def chord_at(sec): return int(sec // 2) % 4

# ---------- PAD (saws desafinados, aditivo com corte suave) ----------
def pad_voice(freq, dur, bright):
    n = int(dur * SR); tt = np.arange(n) / SR; out = np.zeros(n)
    for det in (-0.006, 0.0, 0.006):
        f0 = freq * (1 + det); ph = rng.uniform(0, 2*np.pi)
        for h in range(1, 14):
            if f0*h > 9000: break
            out += np.sin(2*np.pi*f0*h*tt + ph*h) / h * (1 / (1 + (f0*h/bright)**2))
    return out / 3
for bar in range(13):
    s = bar * 2.0
    if s >= DUR: break
    ch = CH[bar % 4]
    bright = 900 if s < 3 else (1600 if s < 9.5 else (2600 if s < 22.5 else 1400))
    dur = 2.25
    sig = sum(pad_voice(nf(m), dur, bright) for m in ch)
    sig *= env_adsr(len(sig), 0.25, 0.3, 0.8, 0.35) * 0.055
    add(sig, s, 0.9, 1.0)

# ---------- BAIXO ----------
for k in range(int(DUR / 0.25)):
    s = k * 0.25
    if s < 3 or s >= 22.5: continue
    if s < 9.5 and (k % 2 == 1): continue
    root = ROOT[chord_at(s)]
    f = nf(root); n = int(0.24 * SR); tt = np.arange(n) / SR
    sig = (np.sin(2*np.pi*f*tt) + 0.35*np.sin(2*np.pi*2*f*tt) + 0.12*np.sin(2*np.pi*3*f*tt))
    sig *= env_adsr(n, 0.005, 0.08, 0.6, 0.06) * 0.16
    add(sig, s)

# ---------- PLUCK ARPEJADO (com eco estéreo) ----------
ARP = [0, 1, 2, 1, 2, 0, 1, 2]
for k in range(int(DUR / 0.25)):
    s = k * 0.25
    if s < 1.0 or (s >= 24.5): continue
    if s < 3 and k % 2 == 1: continue
    ch = CH[chord_at(s)]
    m = ch[ARP[k % 8]] + 12 + (12 if (14.5 <= s < 22.5 and k % 8 == 7) else 0)
    f = nf(m); n = int(0.45 * SR); tt = np.arange(n) / SR
    sig = np.sin(2*np.pi*f*tt) + 0.4*np.sin(2*np.pi*2*f*tt) * np.exp(-tt*18) + 0.2*np.sin(2*np.pi*3*f*tt) * np.exp(-tt*30)
    sig *= np.exp(-tt * 9) * (0.07 if s >= 9.5 else 0.05)
    sig[:120] *= np.linspace(0, 1, 120)
    pan = 0.75 if k % 2 else 1.0
    add(sig, s, pan, 1.75 - pan)
    add(sig * 0.35, s + 0.375, 0.4, 1.0)
    add(sig * 0.18, s + 0.75, 1.0, 0.4)

# ---------- BUMBO ----------
kick_env = np.zeros(N)
KICK = np.zeros(N)
def kick(s, amp=0.55):
    n = int(0.42 * SR); tt = np.arange(n) / SR
    f = 46 + 110 * np.exp(-tt * 28)
    ph = 2*np.pi*np.cumsum(f) / SR
    sig = np.sin(ph) * np.exp(-tt * 7.5) * amp
    sig[:30] *= np.linspace(0, 1, 30)
    click = rng.normal(0, 1, 240) * np.exp(-np.arange(240)/40) * 0.05
    sig[:240] += click
    i0 = int(s*SR); m0 = min(len(sig), N-i0)
    if m0 > 0: KICK[i0:i0+m0] += sig[:m0]
    i = int(s*SR); m = min(int(0.4*SR), N-i)
    if m > 0: kick_env[i:i+m] = np.maximum(kick_env[i:i+m], np.exp(-np.arange(m)/SR*9))
for b in range(int(DUR / BEAT)):
    s = b * BEAT
    if 3 <= s < 9.5 and b % 2 == 0: kick(s, 0.45)
    elif 9.5 <= s < 22.5: kick(s, 0.55)
kick(22.5, 0.6)

# ---------- CHIMBAL E PALMA ----------
noise = rng.normal(0, 1, N)
hat_src = noise - onepole_lp(noise, 6000)
for k in range(int(DUR / 0.25)):
    s = k * 0.25
    if s < 5 or s >= 22.5: continue
    off = (k % 2 == 1)
    if s < 9.5 and not off: continue
    i = int(s*SR); n = int(0.06*SR)
    seg = hat_src[i:i+n] * np.exp(-np.arange(n)/SR*70) * (0.10 if off else 0.045)
    add(seg, s, 0.85, 1.0)
clap_src = bandlimit(noise, 900, 4500)
for b in range(int(DUR / BEAT)):
    s = b * BEAT
    if 9.5 <= s < 22.5 and b % 2 == 1:
        i = int(s*SR); n = int(0.18*SR); tt = np.arange(n)/SR
        e = np.exp(-tt*22) + 0.6*np.exp(-np.maximum(tt-0.012, 0)*22)*(tt > 0.012)
        add(clap_src[i:i+n] * e * 0.16, s, 1.0, 0.92)

# ---------- SUBIDAS E IMPACTOS nas viradas de cena ----------
def riser(a, b, amp):
    i0, i1 = int(a*SR), int(b*SR); n = i1 - i0; tt = np.linspace(0, 1, n)
    seg = bandlimit(noise[i0:i1], 400, 9000) * (tt ** 2.2) * amp
    add(seg, a, 0.9, 1.0)
riser(1.2, 3.0, 0.03); riser(12.5, 14.5, 0.036); riser(21.0, 22.5, 0.027)
def impact(s, amp):
    n = int(1.6*SR); tt = np.arange(n)/SR
    boom = np.sin(2*np.pi*(38 + 40*np.exp(-tt*10))*tt) * np.exp(-tt*3.2) * amp
    wash = bandlimit(rng.normal(0, 1, n), 2000, 12000) * np.exp(-tt*5) * amp * 0.06
    add(boom + wash, s)
for s, a in ((3.0, 0.35), (9.5, 0.22), (14.5, 0.3), (22.5, 0.35)):
    impact(s, a)
for s in (16.5, 18.5, 20.5):
    n = int(0.5*SR); tt = np.arange(n)/SR
    add(bandlimit(rng.normal(0, 1, n), 3000, 12000) * np.exp(-tt*9) * 0.035, s)

# ---------- "respiração" do pad e baixo com o bumbo (sidechain leve) ----------
duck = 1 - 0.45 * kick_env
L *= duck; R *= duck
L += KICK; R += KICK

# ---------- REVERB (convolução com cauda curta) ----------
ir_n = int(1.1 * SR); it = np.arange(ir_n)/SR
irL = rng.normal(0, 1, ir_n) * np.exp(-it * 4.2); irR = rng.normal(0, 1, ir_n) * np.exp(-it * 4.2)
irL = onepole_lp(irL, 5000); irR = onepole_lp(irR, 5000)
irL /= np.sqrt(np.sum(irL**2)); irR /= np.sqrt(np.sum(irR**2))
def conv(x, h):
    m = len(x) + len(h) - 1; nfft = 1 << (m-1).bit_length()
    return np.fft.irfft(np.fft.rfft(x, nfft) * np.fft.rfft(h, nfft), nfft)[:len(x)]
L = L + 0.16 * conv(L, irL); R = R + 0.16 * conv(R, irR)

# ---------- final: fade de saída e limite ----------
fade = np.ones(N); fs = int(24.4*SR); fade[fs:] = np.linspace(1, 0, N - fs) ** 1.5
fade[:int(0.02*SR)] = np.linspace(0, 1, int(0.02*SR))
L *= fade; R *= fade
peak = max(np.abs(L).max(), np.abs(R).max())
L = np.tanh(L / peak * 1.25) * 0.89; R = np.tanh(R / peak * 1.25) * 0.89
st = np.empty(2*N); st[0::2] = L; st[1::2] = R
with wave.open(sys.argv[1], 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((st * 32767).astype('<i2').tobytes())
print('ok', peak)
