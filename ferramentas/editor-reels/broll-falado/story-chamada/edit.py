# Reel "Gestão, cultura e padrão" v3 (19/12/2026): mesmas falas e textos da v2, cenas TROCADAS pelos clipes de 19/12
# (time trabalhando, uniforme, técnica, cliente satisfeito). Nada de celular/jogo/sofá.
# v3b (19/12): música trocada (antes) para "Basketball Training" (Arulo, Mixkit 349, 90 BPM = 20 quadros); cortes na batida nova.
# Transições variadas. Preços borrados em 0173/0174:
# cartão do Clube no espelho e tabela "Serviços & valores" da parede (só o fundo; a pessoa fica nítida).
import subprocess, numpy as np, cv2, json, os, sys
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from cartao import caixas, borrar, caixas_p, alfas, borrar_fundo
B = '/home/user/agencia/brutos/2026-12-19_story-autoestima/'; OV = '../r9/ov/'
W, H, FPS = 1080, 1920, 30
TM = ("zscale=tin=arib-std-b67:min=bt2020nc:pin=bt2020:rin=tv:t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,"
      "tonemap=tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p")
# (texto, clipe, início, quadros, velocidade)  — cada cena prova a frase
# STORY curto (20/12) do Reel v5: gancho em suspense -> DROP -> 6 cenas do time na batida (sem texto) -> fecho -> chamada.
BPM = 136; TB = 60 / BPM; BEATS = [8, 2, 2, 2, 2, 2, 2, 6, 6]
cum = np.cumsum([0] + BEATS); INI = [int(round(b * TB * FPS)) for b in cum]
NF = [INI[i + 1] - INI[i] for i in range(len(BEATS))]
P = [('gancho',  '0170', 1.05, NF[0], 0.92),
     ('m1',      '0168', 0.40, NF[1], 0.675),  # time trabalhando
     ('m2',      '0175', 0.30, NF[2], 1.0),    # degradê na máquina
     ('m3',      '0173', 0.00, NF[3], 0.82),   # pente e tesoura (preços borrados)
     ('m4',      '0177', 2.40, NF[4], 1.0),    # nuca
     ('m5',      '0174', 1.00, NF[5], 1.0),    # cliente sorrindo (preços borrados)
     ('m6',      '0176', 0.30, NF[6], 0.82),   # barbeiro concentrado
     ('fecho',   '0170', 0.00, NF[7], 0.45),   # GESTÃO É CULTURA E PADRÃO.
     ('chamada', '0168', 2.40, NF[8], 0.5)]    # VÍDEO NOVO NO PERFIL
T = ['zoomflash', 'whipL', 'whipU', 'whipR', 'spinL', 'whipL', 'zoom', 'whipR']   # flash no drop
DIM = {'gancho': 0.40, 'fecho': 0.42, 'chamada': 0.30}
ALVO = 122.0; K = 4
nfr = [p[3] for p in P]; ini = np.cumsum([0] + nfr); TOT = int(ini[-1])
def _ov(i):
    d = 'ov/' if os.path.exists(f'ov/{i}_0.png') else OV
    return [np.asarray(Image.open(f'{d}{i}_{k}.png').convert('RGBA'), dtype=np.float32) / 255 for k in range(6)]
ov = {p[0]: _ov(p[0]) for p in P if p[0] in ('gancho', 'fecho', 'chamada')}
yy = np.linspace(0, 1, H)[:, None, None]
grad = (0.55 + 0.45 * np.exp(-((yy - 0.43) / 0.28) ** 2)).astype(np.float32)
arq = lambda c: B + [f for f in os.listdir(B) if f.startswith('IMG_' + c)][0]

def yavg(c, a, d):
    o = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(a), '-t', str(d), '-i', arq(c), '-vf', f'{TM},scale=270:480,signalstats,metadata=print:key=lavfi.signalstats.YAVG:file=-',
                        '-an', '-f', 'null', '-'], capture_output=True, text=True).stdout
    v = [float(l.split('=')[1]) for l in o.split() if 'YAVG=' in l]; return sum(v) / len(v)

def aff(f, z=1.0, ang=0.0, dx=0.0, dy=0.0, cy=0.45):
    M = cv2.getRotationMatrix2D((W / 2, H * cy), ang, z); M[0, 2] += dx; M[1, 2] += dy
    return cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

def rgb_split(f, e):
    s = int(round(12 * e))
    if s < 1: return f
    o = f.copy(); o[..., 0] = np.roll(f[..., 0], s, axis=1); o[..., 2] = np.roll(f[..., 2], -s, axis=1); return o

def efeito(f, tipo, e, saida):
    if e <= 0: return f
    if tipo.startswith('whip'):
        d = {'whipL': (-1, 0), 'whipR': (1, 0), 'whipU': (0, -1)}[tipo]; sg = 1 if saida else -1
        sh = 0.55 * e * (W if d[0] else H)
        g = aff(f, 1.0 + 0.04 * e, 0, d[0] * sh * sg, d[1] * sh * sg)
        L = 1 + int(240 * e); g = cv2.blur(g, (L, 1) if d[0] else (1, L))
    elif tipo.startswith('zoom'):
        z0 = 1 + 0.55 * e; n = 7; acc = np.zeros_like(f, dtype=np.float32)
        for k in range(n): acc += aff(f, z0 * (1 + 0.16 * e * k / (n - 1))).astype(np.float32)
        g = (acc / n).astype(np.uint8)
        if tipo == 'zoomflash': g = (g + (255 - g.astype(np.float32)) * (0.7 * e ** 1.5)).astype(np.uint8)
    else:
        sd = -1 if tipo == 'spinL' else 1; sg = 1 if saida else -1
        a0 = sd * sg * 28 * e; n = 7; z = 1.28 + 0.15 * e; acc = np.zeros_like(f, dtype=np.float32)
        for k in range(n): acc += aff(f, z, a0 + sd * 7 * e * (k / (n - 1) - 0.5)).astype(np.float32)
        g = (acc / n).astype(np.uint8)
    return rgb_split(g, e)

enc = subprocess.Popen(['ffmpeg', '-nostdin', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                        '-c:v', 'libx264', '-crf', '14', '-preset', 'medium', '-pix_fmt', 'yuv420p', 'master.mp4'], stdin=subprocess.PIPE)
cortes = set(int(x) for x in ini); n = 0; ys = []
for si, (sid, c, a, nf, sp) in enumerate(P):
    y = yavg(c, a, nf / FPS * sp); ys.append(round(y, 1)); gam = np.log(ALVO / 255) / np.log(y / 255)
    rate = 'framerate=fps=30' if (sp < 0.9 and c not in ('0167', '0168', '0170')) else f'fps={FPS}'   # 30 fps em câmera lenta: mistura quadros
    vf = (f"{TM},setpts=(PTS-STARTPTS)/{sp},{rate},scale={W}:{H}:flags=lanczos,"
          f"eq=gamma={1/gam:.4f}:contrast=1.06:saturation=1.08,unsharp=5:5:0.35")
    raw = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-ss', str(a), '-i', arq(c), '-an', '-vf', vf,
                          '-frames:v', str(nf), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
    if len(fr) < nf: fr = np.concatenate([fr, np.repeat(fr[-1:], nf - len(fr), 0)])
    fr = list(fr)
    if c in ('0173', '0174'):
        al = alfas(fr); bp = caixas_p(fr, c); bx = caixas(fr, c)
        fr = [borrar_fundo(borrar(f, b), q, a_) for f, b, q, a_ in zip(fr, bx, bp, al)]   # cartão do Clube + tabela da parede
    for k in range(nf):
        g = n; z = 1.0 + 0.05 * k / max(1, nf - 1)
        tt = g / FPS; ph = (tt % (2 * TB)) * FPS; ult = int(round((tt - ph / FPS) * FPS))   # pulso a cada 2 tempos, só depois do drop
        if si > 0 and ph < 5 and min(abs(ult - c_) for c_ in cortes) > 2: z += 0.018 * (1 - ph / 5)
        if sid == 'm2':   # tira do quadro o celular do cliente (canto de baixo à esquerda)
            M = cv2.getRotationMatrix2D((W * 0.90, H * 0.10), 0, 1.50 * z); f = cv2.warpAffine(fr[k], M, (W, H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT)
        else: f = aff(fr[k], z)
        if k >= nf - K and si < len(P) - 1: f = efeito(f, T[si], ((k - (nf - K) + 1) / K) ** 2, True)
        if k < K and si > 0: f = efeito(f, T[si - 1], ((K - k) / K) ** 2, False)
        f = f.astype(np.float32) / 255
        kk = k + (2 if sid == 'gancho' else 0)
        if sid in DIM:
            ramp = 1.0 if sid == 'gancho' else min(1.0, (k + 1) / 4)
            f = f * (1 - DIM[sid] * ramp * grad)
        if sid in ov: o = ov[sid][min(kk, 5)]; al = o[..., 3:4]; f = f * (1 - al) + o[..., :3] * al
        enc.stdin.write((np.clip(f, 0, 1) * 255 + 0.5).astype(np.uint8).tobytes()); n += 1
    print(sid, c, 'Y', ys[-1], flush=True)
enc.stdin.close(); enc.wait()
json.dump({'P': P, 'T': T, 'ini': [int(x) for x in ini], 'Y': ys}, open('tempos.json', 'w'))
print('quadros', n, 'dur', n / FPS, 'cortes', [round(x / FPS, 2) for x in ini])
