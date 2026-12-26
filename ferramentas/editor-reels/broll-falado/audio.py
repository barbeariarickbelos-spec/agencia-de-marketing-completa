# Som do Reel "Gestão, cultura e padrão" v5: mesma voz da v2 (gravações de 08/12) + "Try Me" (Arulo, Mixkit 235, 136 BPM)
# a partir de 10,588 s (compasso 7): 2 compassos de suspense no gancho e o DROP (14,118 s) cai no 1º corte.
# Termina no break da música (37,9 a 38,8 s), logo antes do drop voltar.
# + whoosh em todas as transições + impacto no gancho e no fecho. -14 LUFS.
import numpy as np, wave, subprocess, json
SR = 48000; V = '../r9/'; J = json.load(open('tempos.json')); ini = J['ini']; FPS = 30
T = [c / FPS for c in ini]; DUR = T[-1]; N = int(round(DUR * SR))
def rd(p):
    w = wave.open(p); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    return x.reshape(-1, w.getnchannels())
raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', '10.5882', '-i', '../mixkit2/m235.mp3', '-t', f'{DUR + 0.1:.3f}', '-ac', '2', '-ar', str(SR), '-f', 's16le', '-'], capture_output=True).stdout
mus = np.frombuffer(raw, np.int16).astype(np.float32).reshape(-1, 2)[:N] / 32768; mus = np.pad(mus, ((0, N - len(mus)), (0, 0)))
voz = np.zeros(N, np.float32)
def put(f, s0, s1, t, fade=0.025):
    x = rd(f'{V}v_{f}.wav')[:, 0][int(s0 * SR):int(s1 * SR)].copy(); nf = int(fade * SR)
    x /= np.sqrt((x ** 2).mean()) + 1e-9
    x[:nf] *= np.linspace(0, 1, nf); x[-nf:] *= np.linspace(1, 0, nf)
    i = int(t * SR); n = min(len(x), N - i); voz[i:i + n] += x[:n]
put('IMG_3015', 6.85, 10.72, T[1] + 0.03)   # "pra barbearia crescer, não precisa o dono cortar mais"
put('IMG_3016', 1.40, 4.45, T[2] + 0.03)    # "a barbearia cresce com cultura e regra clara"
put('IMG_3017', 0.70, 2.98, T[3] + 0.03)    # "com o time que sabe o que fazer"
put('IMG_3017', 2.98, 4.98, T[4] + 0.0)     # "e o cliente que volta todo mês"
act = np.abs(voz) > 1e-4
voz *= 10 ** (-19 / 20) / np.sqrt((voz[act] ** 2).mean())
env = np.convolve((np.abs(voz) > 0.003).astype(np.float32), np.ones(int(0.25 * SR)) / int(0.25 * SR), 'same') > 0.02
g = np.where(env, 10 ** (-26 / 20), 10 ** (-20 / 20)).astype(np.float32)
g[:int(T[1] * SR)] *= 10 ** (4 / 20)   # suspense do gancho um pouco mais alto
k = int(0.12 * SR); g = np.convolve(g, np.ones(k) / k, 'same')
m = mus / (np.sqrt((mus ** 2).mean()) + 1e-9)
m[:int(0.02 * SR)] *= np.linspace(0, 1, int(0.02 * SR))[:, None]
m[-int(0.25 * SR):] *= np.linspace(1, 0, int(0.25 * SR))[:, None]   # o break da música já fecha o vídeo
L = m[:, 0] * g + voz; R = m[:, 1] * g + voz
src = open('/home/user/agencia/ferramentas/editor-reels/sfx.py').read()
ns = {'np': np, 'SR': SR, 'N': N, 'L': np.zeros(N), 'R': np.zeros(N), 'rng': np.random.default_rng(7)}
exec(src[src.index('def bp'):src.index('for c in')], ns)
for i, c in enumerate(T[1:-1], 1): ns['whoosh'](c, amp=0.11 if i in (1, 2, 3, 4) else 0.15)
for t, a in [(0.03, 0.40), (T[1], 0.55), (T[7], 0.45)]: ns['hit'](t, a)   # abertura, DROP e fecho
L += ns['L'] * 0.35; R += ns['R'] * 0.35
st = np.stack([L, R], 1); st /= max(1.0, np.abs(st).max() / 0.95)
w = wave.open('mix_pre.wav', 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st * 32767).astype('<i2').tobytes()); w.close()
r = subprocess.run(['ffmpeg', '-nostdin', '-i', 'mix_pre.wav', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=9:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
j = json.loads(r[r.rindex('{'):r.rindex('}') + 1])
af = (f"loudnorm=I=-14:TP=-1.5:LRA=9:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}"
      f":measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")
subprocess.run(['ffmpeg', '-nostdin', '-y', '-v', 'error', '-i', 'mix_pre.wav', '-af', af, '-ar', '48000', 'mix.wav'], check=True)
print('entrada', j['input_i'], 'LUFS', 'dur', DUR)
