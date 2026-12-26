# Story "A máquina de renovar a autoestima" v2 (19/12/2026)
# - com os clientes (rosto liberado pelo Henrique)
# - cortes na batida da música (m158, 120 BPM: 1 batida = 0,5 s = 15 quadros)
# - transições variadas: chicote lateral/vertical com borrão de movimento, zoom com borrão + flash, giro com borrão,
#   e separação de cor (RGB) no pico de cada transição; pulso leve de zoom nas batidas sem corte
import subprocess, numpy as np, cv2, json, os
from PIL import Image
B = '/home/user/agencia/brutos/2026-12-19_story-autoestima/'
W, H, FPS = 1080, 1920, 30
TM = ("zscale=tin=arib-std-b67:min=bt2020nc:pin=bt2020:rin=tv:t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,"
      "tonemap=tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p")
P = [("0170", 0.0, 2.0), ("0168", 0.3, 1.5), ("0173", 0.3, 1.5), ("0175", 0.2, 1.5), ("0172", 0.1, 1.5), ("0176", 0.0, 1.5),
     ("0167", 0.0, 1.5), ("0171", 0.1, 1.0), ("0177", 0.6, 2.0), ("0174", 0.5, 2.0), ("0168", 2.1, 2.0), ("0170", 2.0, 2.0)]
T = ['whipL', 'zoom', 'whipR', 'spinL', 'whipU', 'zoom', 'whipL', 'spinR', 'whipR', 'zoomflash', 'whipL']
ALVO = 122.0; K = 4
arq = lambda n: B + [f for f in os.listdir(B) if f.startswith('IMG_' + n)][0]
nfr = [round(d * FPS) for _, _, d in P]; ini = np.cumsum([0] + nfr); TOT = int(ini[-1])
TX = [('s1', 0, int(ini[2])), ('s2', int(ini[2]), int(ini[4])), ('s3', int(ini[10]), TOT)]
ov = {i: [np.asarray(Image.open(f'ov/{i}_{k}.png').convert('RGBA'), dtype=np.float32) / 255 for k in range(6)] for i, _, _ in TX}
yy = np.linspace(0, 1, H)[:, None, None]
grad = np.clip((yy - 0.42) / 0.2, 0, 1).astype(np.float32); grad2 = np.clip((yy - 0.66) / 0.12, 0, 1).astype(np.float32)

def yavg(c, a, d):
    o = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(a), '-t', str(d), '-i', arq(c), '-vf', f'{TM},scale=270:480,signalstats,metadata=print:key=lavfi.signalstats.YAVG:file=-',
                        '-an', '-f', 'null', '-'], capture_output=True, text=True).stdout
    v = [float(l.split('=')[1]) for l in o.split() if 'YAVG=' in l]; return sum(v) / len(v)

def aff(f, z=1.0, ang=0.0, dx=0.0, dy=0.0, cy=0.45):
    M = cv2.getRotationMatrix2D((W / 2, H * cy), ang, z); M[0, 2] += dx; M[1, 2] += dy
    return cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

def rgb_split(f, e):
    s = int(round(14 * e))
    if s < 1: return f
    o = f.copy(); o[..., 0] = np.roll(f[..., 0], s, axis=1); o[..., 2] = np.roll(f[..., 2], -s, axis=1); return o

def efeito(f, tipo, e, saida):
    """e = intensidade 0..1 (1 = no corte). saida=True: clipe que sai; False: clipe que entra."""
    if e <= 0: return f
    if tipo.startswith('whip'):
        d = {'whipL': (-1, 0), 'whipR': (1, 0), 'whipU': (0, -1)}[tipo]
        sg = 1 if saida else -1                       # quem sai vai pra um lado, quem entra vem do outro
        sh = 0.55 * e * (W if d[0] else H)
        g = aff(f, 1.0 + 0.04 * e, 0, d[0] * sh * sg, d[1] * sh * sg)
        L = 1 + int(240 * e)
        g = cv2.blur(g, (L, 1) if d[0] else (1, L))
    elif tipo.startswith('zoom'):
        z0 = 1 + 0.55 * e; n = 7
        acc = np.zeros_like(f, dtype=np.float32)
        for k in range(n): acc += aff(f, z0 * (1 + 0.16 * e * k / (n - 1))).astype(np.float32)
        g = (acc / n).astype(np.uint8)
        if tipo == 'zoomflash': g = (g + (255 - g.astype(np.float32)) * (0.7 * e ** 1.5)).astype(np.uint8)
    else:  # giro
        sd = -1 if tipo == 'spinL' else 1; sg = 1 if saida else -1
        a0 = sd * sg * 28 * e; n = 7; z = 1.28 + 0.15 * e
        acc = np.zeros_like(f, dtype=np.float32)
        for k in range(n): acc += aff(f, z, a0 + sd * 7 * e * (k / (n - 1) - 0.5)).astype(np.float32)
        g = (acc / n).astype(np.uint8)
    return rgb_split(g, e)

enc = subprocess.Popen(['ffmpeg', '-nostdin', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                        '-c:v', 'libx264', '-crf', '14', '-preset', 'medium', '-pix_fmt', 'yuv420p', 'master2.mp4'], stdin=subprocess.PIPE)
cortes = set(int(x) for x in ini)
n = 0; ys = []
for si, (c, a, d) in enumerate(P):
    y = yavg(c, a, d); ys.append(round(y, 1)); gam = np.log(ALVO / 255) / np.log(y / 255)
    vf = f"{TM},fps={FPS},scale={W}:{H}:flags=lanczos,eq=gamma={1/gam:.4f}:contrast=1.06:saturation=1.08,unsharp=5:5:0.35"
    raw = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-ss', str(a), '-i', arq(c), '-t', f'{d + 0.2:.3f}', '-vf', vf,
                          '-frames:v', str(nfr[si]), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
    fr = np.concatenate([fr, np.repeat(fr[-1:], nfr[si] - len(fr), 0)]) if len(fr) < nfr[si] else fr
    for k in range(nfr[si]):
        g = n  # quadro global
        z = 1.0 + 0.05 * k / max(1, nfr[si] - 1)
        b = g % 15                                     # pulso na batida (sem corte)
        if g - b not in cortes and b < 5: z += 0.022 * (1 - b / 5)
        f = aff(fr[k], z)
        if k >= nfr[si] - K and si < len(P) - 1: f = efeito(f, T[si], ((k - (nfr[si] - K) + 1) / K) ** 2, True)
        if k < K and si > 0: f = efeito(f, T[si - 1], ((K - k) / K) ** 2, False)
        f = f.astype(np.float32) / 255
        tx = [x for x in TX if x[1] <= g < x[2]]
        if tx:
            sid, s0, _ = tx[0]; kk = g - s0 + (2 if sid == 's1' else 0)
            f = f * (1 - 0.55 * min(1.0, (kk + 1) / 4) * (grad2 if sid == 's2' else grad))
            o = ov[sid][min(kk, 5)]; al = o[..., 3:4]; f = f * (1 - al) + o[..., :3] * al
        enc.stdin.write((np.clip(f, 0, 1) * 255 + 0.5).astype(np.uint8).tobytes()); n += 1
enc.stdin.close(); enc.wait()
json.dump({'P': P, 'T': T, 'ini': [int(x) for x in ini], 'TX': TX, 'Y': ys}, open('tempos2.json', 'w'))
print('quadros', n, 'dur', n / FPS, 'cortes', [round(x / FPS, 2) for x in ini], 'Y', ys)
