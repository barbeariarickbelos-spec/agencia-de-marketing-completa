import numpy as np, subprocess, sys
f = sys.argv[1]; SR = 22050
x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '1', '-ar', str(SR), '-f', 's16le', '-'], capture_output=True).stdout, np.int16).astype(np.float32) / 32768
hop, nf = 256, 1024
fr = np.lib.stride_tricks.sliding_window_view(x, nf)[::hop] * np.hanning(nf)
S = np.log1p(30 * np.abs(np.fft.rfft(fr, axis=1)))
flux = np.maximum(0, np.diff(S, axis=0)).sum(1); flux = np.r_[0, flux]
flux -= np.convolve(flux, np.ones(16) / 16, 'same'); flux = np.maximum(flux, 0)
fps = SR / hop
ac = np.correlate(flux, flux, 'full')[len(flux) - 1:]
lags = np.arange(len(ac)); bpm = 60 * fps / np.maximum(lags, 1)
ok = (bpm > 80) & (bpm < 180); L = lags[ok][np.argmax(ac[ok])]
# refina o período
cands = np.linspace(L - 1.5, L + 1.5, 61); sc = []
for p in cands:
    best = 0
    for ph in np.linspace(0, p, 40, endpoint=False):
        idx = (ph + p * np.arange(int((len(flux) - ph) / p))).astype(int); best = max(best, flux[idx].sum())
    sc.append(best)
p = cands[int(np.argmax(sc))]
phs = np.linspace(0, p, 200, endpoint=False)
ph = phs[int(np.argmax([flux[(q + p * np.arange(int((len(flux) - q) / p))).astype(int)].sum() for q in phs]))]
per = p / fps; t0 = ph / fps
print(f'dur {len(x)/SR:.2f}s  BPM {60/per:.2f}  periodo {per:.4f}s  primeira batida {t0:.3f}s')
# energia por trecho de 4 s
e = np.sqrt(np.convolve(x ** 2, np.ones(SR) / SR, 'same'))
for s in range(0, int(len(x) / SR) - 3, 4): print(f'{s:3d}s energia {e[s*SR:(s+4)*SR].mean():.3f}')
