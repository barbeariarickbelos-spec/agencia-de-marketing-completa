# Som v2: só a música (Mixkit m158, começando numa batida: 12,027 s) + whoosh suave nas transições maiores.
import numpy as np, wave, subprocess, json
SR = 48000; T = json.load(open('tempos2.json')); ini = T['ini']; FPS = 30; DUR = ini[-1] / FPS; N = int(round(DUR * SR))
raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', '12.027', '-i', '../mixkit/m158.mp3', '-t', f'{DUR + 0.1:.3f}', '-ac', '2', '-ar', str(SR), '-f', 's16le', '-'], capture_output=True).stdout
mus = np.frombuffer(raw, np.int16).astype(np.float32).reshape(-1, 2)[:N] / 32768
mus = np.pad(mus, ((0, N - len(mus)), (0, 0)))
mus[:int(0.02 * SR)] *= np.linspace(0, 1, int(0.02 * SR))[:, None]
mus[-int(1.2 * SR):] *= np.linspace(1, 0, int(1.2 * SR))[:, None] ** 1.5
src = open('/home/user/agencia/ferramentas/editor-reels/sfx.py').read()
ns = {'np': np, 'SR': SR, 'N': N, 'L': np.zeros(N), 'R': np.zeros(N), 'rng': np.random.default_rng(7)}
exec(src[src.index('def bp'):src.index('for c in')], ns)
for i, t in enumerate(T['T']):
    if not t.startswith('whip'): ns['whoosh'](ini[i + 1] / FPS, amp=0.13)
sfx = np.stack([ns['L'], ns['R']], 1).astype(np.float32)
st = mus / (np.sqrt((mus ** 2).mean()) + 1e-9) * 0.1 + sfx * 0.3
st /= max(1.0, np.abs(st).max() / 0.95)
w = wave.open('mix2_pre.wav', 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st * 32767).astype('<i2').tobytes()); w.close()
r = subprocess.run(['ffmpeg', '-nostdin', '-i', 'mix2_pre.wav', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=9:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
j = json.loads(r[r.rindex('{'):r.rindex('}') + 1])
af = (f"loudnorm=I=-14:TP=-1.5:LRA=9:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}"
      f":measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")
subprocess.run(['ffmpeg', '-nostdin', '-y', '-v', 'error', '-i', 'mix2_pre.wav', '-af', af, '-ar', '48000', 'mix2.wav'], check=True)
print('entrada', j['input_i'], 'LUFS', 'dur', DUR)
