# Trilha do Reel de dicas: só música (drop no 1º corte) + whoosh nas transições + impacto. -14 LUFS.
import numpy as np, wave, subprocess, json
S = json.load(open('spec.json')); MU = S['music']; SR = 48000
J = json.load(open('tempos.json')); T = [c / 30 for c in J['ini']]; DUR = T[-1]; N = int(round(DUR * SR))
TB = 60 / S['bpm']; ini = MU['drop'] - T[1] if MU.get('no_drop_align') is None else MU['start']
pad = max(0.0, -ini); ini = max(0.0, ini)
raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{ini:.4f}', '-i', MU['file'], '-t', f'{DUR + 0.2:.3f}', '-ac', '2', '-ar', str(SR), '-f', 's16le', '-'], capture_output=True).stdout
m = np.frombuffer(raw, np.int16).astype(np.float32).reshape(-1, 2) / 32768
m = np.concatenate([np.zeros((int(pad * SR), 2), np.float32), m])[:N]; m = np.pad(m, ((0, N - len(m)), (0, 0)))
m = m / (np.sqrt((m ** 2).mean()) + 1e-9) * 10 ** (-20 / 20)
if MU.get('pre_db'): m[:int(T[1] * SR)] *= 10 ** (MU['pre_db'] / 20)
fd = MU.get('fade', 0.8); m[-int(fd * SR):] *= np.linspace(1, 0, int(fd * SR))[:, None] ** 1.5
L = m[:, 0].copy(); R = m[:, 1].copy()
src = open('/home/user/agencia/ferramentas/editor-reels/sfx.py').read()
ns = {'np': np, 'SR': SR, 'N': N, 'L': np.zeros(N), 'R': np.zeros(N), 'rng': np.random.default_rng(13)}
exec(src[src.index('def bp'):src.index('for c in')], ns)
for c in T[1:-1]: ns['whoosh'](c, amp=MU.get('whoosh', 0.12), dur=0.38)
for c in J.get('sub', []): ns['whoosh'](c / 30, amp=MU.get('whoosh', 0.12) * 0.45, dur=0.22)   # cortes entre cenas: whoosh curto e baixo
for i in [0] + MU.get('hits', [1]): ns['hit'](0.03 if i == 0 else T[i], 0.40 if i == 0 else 0.5)
L += ns['L'] * 0.35; R += ns['R'] * 0.35
st = np.stack([L, R], 1); st /= max(1.0, np.abs(st).max() / 0.95)
w = wave.open('mix_pre.wav', 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st * 32767).astype('<i2').tobytes()); w.close()
r = subprocess.run(['ffmpeg', '-nostdin', '-i', 'mix_pre.wav', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=9:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
j = json.loads(r[r.rindex('{'):r.rindex('}') + 1])
af = (f"loudnorm=I=-14:TP=-1.5:LRA=9:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}"
      f":measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")
subprocess.run(['ffmpeg', '-nostdin', '-y', '-v', 'error', '-i', 'mix_pre.wav', '-af', af, '-ar', '48000', 'mix.wav'], check=True)
print('música a partir de', round(ini, 3), 's; entrada', j['input_i'], 'LUFS; dur', DUR)
