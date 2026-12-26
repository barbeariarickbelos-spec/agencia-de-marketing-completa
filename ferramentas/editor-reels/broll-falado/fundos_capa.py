# Fundos limpos (sem texto) para as capas, com a mesma cor do vídeo; 0174 com os preços borrados.
import subprocess, numpy as np, cv2, sys, os
sys.path.insert(0, '.'); from cartao import caixas, borrar, caixas_p, alfas, borrar_fundo
B = '/home/user/agencia/brutos/2026-12-19_story-autoestima/'
TM = ("zscale=tin=arib-std-b67:min=bt2020nc:pin=bt2020:rin=tv:t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,"
      "tonemap=tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p")
def le(c, a, n, sp, gam):
    vf = f"{TM},setpts=(PTS-STARTPTS)/{sp},fps=30,scale=1080:1920:flags=lanczos,eq=gamma={gam:.4f}:contrast=1.06:saturation=1.08,unsharp=5:5:0.35"
    raw = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-ss', str(a), '-i', B + f'IMG_{c}.mov', '-an', '-vf', vf, '-frames:v', str(n), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    return list(np.frombuffer(raw, np.uint8).reshape(-1, 1920, 1080, 3))
g = lambda y: 1 / (np.log(122 / 255) / np.log(y / 255))
def sobe(f, dy, z):   # sobe a imagem dy px e amplia z (abre espaço embaixo para o texto)
    M = np.float32([[z, 0, 540 - 540 * z], [0, z, -dy]]); return cv2.warpAffine(f, M, (1080, 1920), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT)
a = le('0170', 2.0, 1, 1.0, g(114.1))[0]
b = sobe(le('0176', 0.9, 1, 1.0, g(105.3))[0], 110, 1.06)
fr = le('0174', 1.0, 40, 1.0, g(102.5)); al = alfas(fr); bp = caixas_p(fr, '0174'); bx = caixas(fr, '0174')
k = 36; c = sobe(borrar_fundo(borrar(fr[k], bx[k]), bp[k], al[k]), 170, 1.08)
for n, im in [('A', a), ('B', b), ('C', c)]: cv2.imwrite(f'fundo_{n}.png', cv2.cvtColor(im, cv2.COLOR_RGB2BGR))
