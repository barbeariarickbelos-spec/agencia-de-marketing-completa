# Som do Story curto (20/12): só "Try Me" (Arulo, Mixkit 235) a partir de 10,588 s (drop no 1º corte) + whoosh + impacto. -14 LUFS.
import numpy as np, wave, subprocess, json
SR = 48000; J = json.load(open('tempos.json')); T = [c / 30 for c in J['ini']]; DUR = T[-1]; N = int(round(DUR * SR))
raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', '10.5882', '-i', '../mixkit2/m235.mp3', '-t', f'{DUR + 0.1:.3f}', '-ac', '2', '-ar', str(SR), '-f', 's16le', '-'], capture_output=True).stdout
m = np.frombuffer(raw, np.int16).astype(np.float32).reshape(-1, 2)[:N] / 32768; m = np.pad(m, ((0, N - len(m)), (0, 0)))
m = m / (np.sqrt((m ** 2).mean()) + 1e-9) * 10 ** (-20 / 20)
m[:int(T[1] * SR)] *= 10 ** (4 / 20)
m[-int(0.8 * SR):] *= np.linspace(1, 0, int(0.8 * SR))[:, None] ** 1.5
L = m[:, 0].copy(); R = m[:, 1].copy()
src = open('/home/user/agencia/ferramentas/editor-reels/sfx.py').read()
ns = {'np': np, 'SR': SR, 'N': N, 'L': np.zeros(N), 'R': np.zeros(N), 'rng': np.random.default_rng(11)}
exec(src[src.index('def bp'):src.index('for c in')], ns)
for i, c in enumerate(T[1:-1], 1): ns['whoosh'](c, amp=0.08 if 2 <= i <= 6 else 0.14, dur=0.3 if 2 <= i <= 6 else 0.42)
for t, a in [(0.03, 0.40), (T[1], 0.55), (T[7], 0.45)]: ns['hit'](t, a)
L += ns['L'] * 0.35; R += ns['R'] * 0.35
st = np.stack([L, R], 1); st /= max(1.0, np.abs(st).max() / 0.95)
w = wave.open('mix_pre.wav', 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st * 32767).astype('<i2').tobytes()); w.close()
r = subprocess.run(['ffmpeg', '-nostdin', '-i', 'mix_pre.wav', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=9:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
j = json.loads(r[r.rindex('{'):r.rindex('}') + 1])
af = (f"loudnorm=I=-14:TP=-1.5:LRA=9:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}"
      f":measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")
subprocess.run(['ffmpeg', '-nostdin', '-y', '-v', 'error', '-i', 'mix_pre.wav', '-af', af, '-ar', '48000', 'mix.wav'], check=True)
print('entrada', j['input_i'], 'LUFS', 'dur', DUR)
