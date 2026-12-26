# Story "A máquina de renovar a autoestima a todo vapor" (19/12/2026)
# Clipes do salão (HLG -> SDR), brilho igualado por trecho, aproximação lenta, punch na entrada do texto,
# texto em 3 telas (uma camada por vez), trilha Mixkit m158 + som ambiente das máquinas.
import subprocess, numpy as np, cv2, json, wave, os
from PIL import Image
B = '/home/user/agencia/brutos/2026-12-19_story-autoestima/'
W, H, FPS = 1080, 1920, 30
TM = ("zscale=tin=arib-std-b67:min=bt2020nc:pin=bt2020:rin=tv:t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,"
      "tonemap=tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p")
P = [("0170", 0.0, 2.0, 104.8), ("0168", 0.3, 1.8, 112.1), ("0175", 0.2, 1.5, 109.8), ("0176", 0.0, 1.6, 103.9),
     ("0171", 0.1, 1.5, 104.3), ("0167", 2.7, 1.6, 104.3), ("0177", 2.8, 1.8, 102.4), ("0168", 2.1, 2.0, 112.8),
     ("0170", 2.0, 2.3, 114.9)]
ALVO = 122.0
nfr = [round(d * FPS) for _, _, d, _ in P]
ini = np.cumsum([0] + nfr)
TOT = int(ini[-1])
# texto: (id, quadro inicial, quadro final)
TX = [('s1', 0, int(ini[2])), ('s2', int(ini[2]), int(ini[4])), ('s3', int(ini[7]), TOT)]
ov = {i: [np.asarray(Image.open(f'ov/{i}_{k}.png').convert('RGBA'), dtype=np.float32) / 255 for k in range(6)] for i, _, _ in TX}
yy = np.linspace(0, 1, H)[:, None, None]
grad = np.clip((yy - 0.42) / 0.2, 0, 1).astype(np.float32)
grad2 = np.clip((yy - 0.66) / 0.12, 0, 1).astype(np.float32)
arq = lambda n: B + [f for f in os.listdir(B) if f.startswith('IMG_' + n)][0]
enc = subprocess.Popen(['ffmpeg', '-nostdin', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                        '-c:v', 'libx264', '-crf', '14', '-preset', 'medium', '-pix_fmt', 'yuv420p', 'master.mp4'], stdin=subprocess.PIPE)
n = 0
for si, (c, a, d, y) in enumerate(P):
    gam = np.log(ALVO / 255) / np.log(y / 255)       # gamma por trecho até o brilho-alvo
    vf = f"{TM},fps={FPS},scale={W}:{H}:flags=lanczos,eq=gamma={1/gam:.4f}:contrast=1.06:saturation=1.08,unsharp=5:5:0.35"
    dec = subprocess.Popen(['ffmpeg', '-nostdin', '-v', 'error', '-ss', str(a), '-i', arq(c), '-t', f'{d + 0.2:.3f}', '-vf', vf,
                            '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
    for k in range(nfr[si]):
        buf = dec.stdout.read(W * H * 3)
        if len(buf) < W * H * 3: buf = last
        last = buf
        f = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
        z = 1.0 + 0.05 * k / max(1, nfr[si] - 1)
        t = [x for x in TX if x[1] == n]
        if t or any(x[1] <= n < x[1] + 4 for x in TX):   # punch na entrada do texto
            st = max(x[1] for x in TX if x[1] <= n); z += 0.06 * (1 - (n - st) / 4)
        M = cv2.getRotationMatrix2D((W / 2, H * 0.45), 0, z)
        f = cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT).astype(np.float32) / 255
        tx = [x for x in TX if x[1] <= n < x[2]]
        if tx:
            sid, s0, _ = tx[0]; kk = n - s0
            if sid == 's1': kk += 2
            g = grad if sid != 's2' else grad2
            f = f * (1 - 0.55 * min(1.0, (kk + 1) / 4) * g)
            o = ov[sid][min(kk, 5)]; al = o[..., 3:4]
            f = f * (1 - al) + o[..., :3] * al
        enc.stdin.write((np.clip(f, 0, 1) * 255 + 0.5).astype(np.uint8).tobytes()); n += 1
    dec.stdout.close(); dec.wait()
enc.stdin.close(); enc.wait()
json.dump({'P': P, 'ini': [int(x) for x in ini], 'TX': TX}, open('tempos.json', 'w'))
print('quadros', n, 'dur', n / FPS, 'cortes', [round(x / FPS, 3) for x in ini])
