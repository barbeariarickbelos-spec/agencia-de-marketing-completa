# Story de Natal 22/12 (IMG_0270 a 0273): barbeiros de gorro de Natal atendendo. Sem música, sem texto, transições variadas.
import subprocess, numpy as np, cv2, json, sys
W, H, FPS = 1080, 1920, 30
BR = '/home/user/agencia/brutos/2026-12-22_story/IMG_'
TM = ("zscale=tin=arib-std-b67:min=bt2020nc:pin=bt2020:rin=tv:t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,"
      "tonemap=tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p")
ALVO = 72.0   # v3 (22/12): 'escurece mais, uns 40 a 50%'; v2 104, v1 122
# (clipe, início, fim, zoom-base, centro x, centro y)  0273: zoom 1,2 para a direita tira a garrafa de uísque da prateleira à esquerda
CL = [('0272', 0.05, 2.50, 1.00, 0.5, 0.45),
      ('0270', 0.05, 2.70, 1.00, 0.5, 0.45),
      ('0271', 0.05, 1.72, 1.00, 0.5, 0.45),
      ('0273', 0.05, 2.36, 1.20, 0.62, 0.45)]
T = ['whipR', 'zoom', 'spinL']   # transição na saída do clipe i para o i+1
K = 5
def aff(f, z=1.0, ang=0.0, dx=0.0, dy=0.0, cx=0.5, cy=0.45):
    M = cv2.getRotationMatrix2D((W * cx, H * cy), ang, z); M[0, 2] += dx; M[1, 2] += dy
    return cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
def rgb_split(f, e):
    s = int(round(12 * e))
    if s < 1: return f
    o = f.copy(); o[..., 0] = np.roll(f[..., 0], s, axis=1); o[..., 2] = np.roll(f[..., 2], -s, axis=1); return o
def efeito(f, tipo, e, saida):
    if e <= 0: return f
    if tipo.startswith('whip'):
        d = {'whipL': (-1, 0), 'whipR': (1, 0), 'whipU': (0, -1), 'whipD': (0, 1)}[tipo]; sg = 1 if saida else -1
        sh = 0.55 * e * (W if d[0] else H); g = aff(f, 1.0 + 0.04 * e, 0, d[0] * sh * sg, d[1] * sh * sg)
        L = 1 + int(240 * e); g = cv2.blur(g, (L, 1) if d[0] else (1, L))
    elif tipo.startswith('zoom'):
        z0 = 1 + 0.55 * e; n = 7; acc = np.zeros_like(f, dtype=np.float32)
        for k in range(n): acc += aff(f, z0 * (1 + 0.16 * e * k / (n - 1))).astype(np.float32)
        g = (acc / n).astype(np.uint8)
    else:
        sd = -1 if tipo == 'spinL' else 1; sg = 1 if saida else -1
        a0 = sd * sg * 28 * e; n = 7; z = 1.28 + 0.15 * e; acc = np.zeros_like(f, dtype=np.float32)
        for k in range(n): acc += aff(f, z, a0 + sd * 7 * e * (k / (n - 1) - 0.5)).astype(np.float32)
        g = (acc / n).astype(np.uint8)
    return rgb_split(g, e)
def yavg(c, a, d):
    vf = TM + ',scale=270:480,signalstats,metadata=print:key=lavfi.signalstats.YAVG:file=-'
    o = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(a), '-t', str(d), '-i', BR + c + '.mov', '-vf', vf, '-an', '-f', 'null', '-'], capture_output=True, text=True).stdout
    v = [float(l.split('=')[1]) for l in o.split() if 'YAVG=' in l]; return sum(v) / len(v)
def quadros(c, a, b):
    nf = int(round((b - a) * FPS)); y = yavg(c, a, b - a); gam = np.log(ALVO / 255) / np.log(y / 255)
    vf = (TM + f",fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
          f"eq=gamma={1/gam:.4f}:contrast=1.10:saturation=1.12,curves=all='0/0 0.25/0.17 0.5/0.37 0.75/0.57 1/0.80',unsharp=5:5:0.35")
    raw = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-ss', str(a), '-i', BR + c + '.mov', '-an', '-vf', vf, '-frames:v', str(nf),
                          '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3); print(c, 'quadros', len(fr), 'Y', round(y, 1), flush=True); return list(fr)
enc = subprocess.Popen(['ffmpeg', '-nostdin', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                        '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo', '-shortest',
                        '-c:v', 'libx265', '-crf', '20', '-preset', 'medium', '-tag:v', 'hvc1', '-pix_fmt', 'yuv420p',
                        '-c:a', 'aac', '-b:a', '128k', '-movflags', '+faststart', 'final.mp4'], stdin=subprocess.PIPE)
n = 0; cortes = []
for i, (c, a, b, zb, cx, cy) in enumerate(CL):
    fr = quadros(c, a, b); nf = len(fr)
    for k in range(nf):
        z = zb * (1.0 + 0.06 * k / max(1, nf - 1))                        # aproximação lenta
        if i > 0 and k < 6: z *= 1 + 0.05 * (1 - k / 6)                    # "punch" na entrada
        if i == 0 and k < 8: z *= 1 + 0.18 * (1 - k / 8) ** 2              # abertura: entra de perto
        f = aff(fr[k], z, cx=cx, cy=cy)
        if k >= nf - K and i < len(CL) - 1: f = efeito(f, T[i], ((k - (nf - K) + 1) / K) ** 2, True)
        if k < K and i > 0: f = efeito(f, T[i - 1], ((K - k) / K) ** 2, False)
        if i == 0 and k < 4: f = (f.astype(np.float32) * (0.4 + 0.15 * k)).astype(np.uint8)   # sai do escuro
        enc.stdin.write(f.tobytes()); n += 1
    cortes.append(round(n / FPS, 2))
enc.stdin.close(); enc.wait()
print('dur', round(n / FPS, 2), 'cortes', cortes)
