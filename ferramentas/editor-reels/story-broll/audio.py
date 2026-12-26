# Som do Story: trilha Mixkit m158 (a mesma elogiada) + som ambiente das máquinas + whoosh/impacto nas telas de texto.
# Gera mix_musica.wav (padrão) e mix_ambiente.wav (sem música, para escolher música no app).
import numpy as np, wave, subprocess, json, os
SR = 48000
T = json.load(open('tempos.json')); P = T['P']; ini = T['ini']; FPS = 30
N = int(round(ini[-1] / FPS * SR))
B = '/home/user/agencia/brutos/2026-12-19_story-autoestima/'
arq = lambda n: B + [f for f in os.listdir(B) if f.startswith('IMG_' + n)][0]
def aac(f):
    j = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_streams', '-of', 'json', f], capture_output=True, text=True).stdout)
    return [s['index'] for s in j['streams'] if s.get('codec_name') == 'aac'][0]
def rd(p):
    w = wave.open(p); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    return x.reshape(-1, w.getnchannels())
amb = np.zeros((N, 2), np.float32)
for si, (c, a, d, y) in enumerate(P):
    f = arq(c); i0 = int(round(ini[si] / FPS * SR)); i1 = int(round(ini[si + 1] / FPS * SR))
    raw = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-ss', str(a), '-i', f, '-t', f'{d:.3f}', '-map', f'0:{aac(f)}',
                          '-ac', '2', '-ar', str(SR), '-af', 'highpass=f=90,lowpass=f=9000', '-f', 's16le', '-'], capture_output=True).stdout
    x = np.frombuffer(raw, np.int16).astype(np.float32).reshape(-1, 2) / 32768
    x = x[:i1 - i0]; x = np.pad(x, ((0, i1 - i0 - len(x)), (0, 0)))
    x /= (np.sqrt((x ** 2).mean()) + 1e-9)                    # mesmo volume em todos os trechos
    fd = int(0.02 * SR); x[:fd] *= np.linspace(0, 1, fd)[:, None]; x[-fd:] *= np.linspace(1, 0, fd)[:, None]
    amb[i0:i1] = x
mus = rd('/tmp/claude-0/s/335895220426/scratchpad/r10/mus.wav')[:N]
mus = mus / (np.sqrt((mus ** 2).mean()) + 1e-9)
mus[:int(0.05 * SR)] *= np.linspace(0, 1, int(0.05 * SR))[:, None]
mus[-int(1.0 * SR):] *= np.linspace(1, 0, int(1.0 * SR))[:, None]
src = open('/home/user/agencia/ferramentas/editor-reels/sfx.py').read()
ns = {'np': np, 'SR': SR, 'N': N, 'L': np.zeros(N), 'R': np.zeros(N), 'rng': np.random.default_rng(7)}
exec(src[src.index('def bp'):src.index('for c in')], ns)
for c in [ini[2] / FPS, ini[7] / FPS]: ns['whoosh'](c, amp=0.16)
ns['hit'](0.03, 0.45); ns['hit'](ini[7] / FPS + 0.03, 0.45)
sfx = np.stack([ns['L'], ns['R']], 1).astype(np.float32)
def salva(nome, st):
    st = st / max(1.0, np.abs(st).max() / 0.95)
    w = wave.open(nome + '_pre.wav', 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((st * 32767).astype('<i2').tobytes()); w.close()
    r = subprocess.run(['ffmpeg', '-nostdin', '-i', nome + '_pre.wav', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=9:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
    j = json.loads(r[r.rindex('{'):r.rindex('}') + 1])
    af = (f"loudnorm=I=-14:TP=-1.5:LRA=9:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}"
          f":measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")
    subprocess.run(['ffmpeg', '-nostdin', '-y', '-v', 'error', '-i', nome + '_pre.wav', '-af', af, '-ar', '48000', nome + '.wav'], check=True)
    print(nome, 'entrada', j['input_i'], 'LUFS')
salva('mix_musica', mus * 10 ** (-20 / 20) + amb * 10 ** (-33 / 20) + sfx * 0.35)
salva('mix_ambiente', amb * 10 ** (-24 / 20))
