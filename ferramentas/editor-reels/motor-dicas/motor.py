# Motor de Reel de dicas SEM fala (21/12/2026): cenas do salão / fotos do Henrique + textos (uma camada por vez)
# + transições variadas + cortes na batida + borrão de preços (0173/0174). Lê spec.json da pasta atual.
import subprocess, numpy as np, cv2, json, os, sys
from PIL import Image, ImageOps
M_DIR = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, M_DIR)
from cartao import caixas, borrar, caixas_p, alfas, borrar_fundo
S = json.load(open('spec.json'))
W, H, FPS = 1080, 1920, 30
BR = '/home/user/agencia/brutos/'
def arq(c):
    if c.lower().endswith('.jpg'): return c
    for d in ('2026-12-19_story-autoestima', '2026-12-10_7coisas'):
        for f in os.listdir(BR + d):
            if f.upper().startswith('IMG_' + c): return BR + d + '/' + f
    raise FileNotFoundError(c)
def info(c):
    j = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=r_frame_rate,color_transfer', '-of', 'json', arq(c)], capture_output=True, text=True).stdout)['streams'][0]
    n, d = j['r_frame_rate'].split('/'); return float(n) / float(d), j.get('color_transfer') == 'arib-std-b67'
TM = ("zscale=tin=arib-std-b67:min=bt2020nc:pin=bt2020:rin=tv:t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,"
      "tonemap=tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p")
BPM = S['bpm']; TB = 60 / BPM; SEG = S['segs']
cum = np.cumsum([0] + [s['beats'] for s in SEG]); INI = [int(round(b * TB * FPS)) for b in cum]; NF = [INI[i + 1] - INI[i] for i in range(len(SEG))]
T = S['T']; K = S.get('K', 4); ALVO = 122.0
CAN = {'0173': 0.0, '0174': 1.0}   # o rastreio do borrão só foi calibrado nesses inícios
yy = np.linspace(0, 1, H)[:, None, None]
def grad(cy=0.43): return (0.55 + 0.45 * np.exp(-((yy - cy) / 0.28) ** 2)).astype(np.float32)
ovc = {}
def ov(i):
    if i not in ovc: ovc[i] = [np.asarray(Image.open(f'ov/{i}_{k}.png').convert('RGBA'), dtype=np.float32) / 255 for k in range(6)]
    return ovc[i]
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
        if tipo == 'zoomflash': g = (g + (255 - g.astype(np.float32)) * (0.7 * e ** 1.5)).astype(np.uint8)
    else:
        sd = -1 if tipo == 'spinL' else 1; sg = 1 if saida else -1
        a0 = sd * sg * 28 * e; n = 7; z = 1.28 + 0.15 * e; acc = np.zeros_like(f, dtype=np.float32)
        for k in range(n): acc += aff(f, z, a0 + sd * 7 * e * (k / (n - 1) - 0.5)).astype(np.float32)
        g = (acc / n).astype(np.uint8)
    return rgb_split(g, e)
def yavg(c, a, d, hlg):
    vf = (TM + ',' if hlg else '') + 'scale=270:480,signalstats,metadata=print:key=lavfi.signalstats.YAVG:file=-'
    o = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(a), '-t', str(max(d, 0.1)), '-i', arq(c), '-vf', vf, '-an', '-f', 'null', '-'], capture_output=True, text=True).stdout
    v = [float(l.split('=')[1]) for l in o.split() if 'YAVG=' in l]; return sum(v) / len(v)
def quadros_clip(s, nf):
    c, a, sp = s['src'], s['a'], s['sp']; fps, hlg = info(c)
    y = yavg(c, a, nf / FPS * sp, hlg); gam = np.log(ALVO / 255) / np.log(y / 255)
    rate = 'framerate=fps=30' if (fps < 45 and (sp < 0.9 or fps < 29)) else f'fps={FPS}'
    vf = ((TM + ',') if hlg else '') + (f"setpts=(PTS-STARTPTS)/{sp},{rate},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
          f"eq=gamma={1/gam:.4f}:contrast=1.06:saturation=1.08,unsharp=5:5:0.35")
    raw = subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-ss', str(a), '-i', arq(c), '-an', '-vf', vf, '-frames:v', str(nf), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
    if len(fr) < nf: print('  aviso: clipe curto', c, len(fr), nf); fr = np.concatenate([fr, np.repeat(fr[-1:], nf - len(fr), 0)])
    fr = list(fr)
    if c in CAN:
        assert abs(a - CAN[c]) < 1e-6, f'{c} precisa começar em {CAN[c]} (borrão calibrado)'
        al = alfas(fr); bp = caixas_p(fr, c); bx = caixas(fr, c)
        fr = [borrar_fundo(borrar(f, b), q, a_) for f, b, q, a_ in zip(fr, bx, bp, al)]
    if c == '0167':   # tabela de preços na parede (0 a 2,6 s): borrão rastreado (cartaz_0167.json, quadros a 30 fps desde 0 s)
        bx = {int(k): v for k, v in json.load(open(os.path.join(M_DIR, 'cartaz_0167.json'))).items()}
        for i in range(len(fr)):
            k = int(round((a + i * sp / FPS) * 30))
            if k in bx:
                x0, y0, x1, y1 = bx[k]; x0, y0 = max(0, x0), max(0, y0)
                if x1 > 0: f = fr[i].copy(); f[y0:y1, x0:x1] = cv2.GaussianBlur(f[y0:y1, x0:x1], (0, 0), 18); fr[i] = f
    return fr, round(y, 1)
def quadros_foto(s, nf):
    im = ImageOps.exif_transpose(Image.open(s['src'])).convert('RGB'); w, h = im.size
    fx, fy = s.get('foco', [0.5, 0.5]); z0 = s.get('z', 1.0)
    sc = max(W / w, H / h) * z0 * 1.12; im = im.resize((int(w * sc), int(h * sc)), Image.LANCZOS); a = np.asarray(im)
    # recorte 9:16 centrado no foco (com sobra de 12% para a aproximação lenta)
    cw, ch = int(W * 1.12), int(H * 1.12); x0 = int(np.clip(fx * a.shape[1] - cw / 2, 0, a.shape[1] - cw)); y0 = int(np.clip(fy * a.shape[0] - ch / 2, 0, a.shape[0] - ch))
    base = a[y0:y0 + ch, x0:x0 + cw]; out = []
    for k in range(nf):
        zi, zf = s.get('kb', [1.0, 1.07]); z = zi + (zf - zi) * k / max(1, nf - 1); sw, sh = cw / (1.12 * z), ch / (1.12 * z)
        cx, cy = cw / 2, ch / 2
        M = np.float32([[W / sw, 0, -(cx - sw / 2) * W / sw], [0, H / sh, -(cy - sh / 2) * H / sh]])
        if 'kbay' in s:  # ponto fixo na altura kbay (fração da tela): ex. queixo, para o texto embaixo nunca encostar no rosto
            A = s['kbay']; sh0 = ch / (1.12 * zi); yb = (cy - sh0 / 2) + A * sh0
            M[1][2] = -(yb - A * sh) * H / sh
        out.append(cv2.warpAffine(base, M, (W, H), flags=cv2.INTER_LINEAR))
    return out, 0
TS = S.get('TS', ['zoom', 'whipR', 'whipL', 'whipU']); K2 = S.get('K2', 3)
enc = subprocess.Popen(['ffmpeg', '-nostdin', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                        '-c:v', 'libx264', '-crf', '14', '-preset', 'medium', '-pix_fmt', 'yuv420p', 'master.mp4'], stdin=subprocess.PIPE)
# v2 (21/12, pedido do Henrique: "trocar as imagens", vídeos parecidos): cada tela de texto pode ter várias cenas ('cenas'),
# cortadas na batida, com o texto parado por cima. Transição curta entre as cenas (TS) e a transição grande entre as telas (T).
cortes = set(INI); subs = []; n = 0; ys = []; ts_i = 0
for si, s in enumerate(SEG):
    nf = NF[si]
    cenas = s.get('cenas') or [dict(s)]
    tot = sum(c.get('beats', s['beats']) for c in cenas)
    assert len(cenas) == 1 or abs(tot - s['beats']) < 1e-6, f"{s['id']}: soma das batidas das cenas {tot} != {s['beats']}"
    fr, zs, kk0, bnd = [], [], [], []
    acc = 0.0
    for j, c in enumerate(cenas):
        b0 = acc; acc += c.get('beats', s['beats']) if len(cenas) > 1 else s['beats']
        f0 = int(round((cum[si] + b0) * TB * FPS)) - INI[si]; f1 = int(round((cum[si] + acc) * TB * FPS)) - INI[si]
        if j == len(cenas) - 1: f1 = nf
        cc = dict(c); cc.setdefault('sp', 1.0)
        q, y = (quadros_foto if cc['src'].lower().endswith('.jpg') else quadros_clip)(cc, f1 - f0); ys.append(y)
        fr += list(q); zs += [cc.get('zoom')] * (f1 - f0); kk0 += [(k, f1 - f0, cc.get('push', s.get('push', 0.05))) for k in range(f1 - f0)]
        if j > 0: bnd.append(f0); subs.append(INI[si] + f0); cortes.add(INI[si] + f0)
        print('  ', s['id'], j, cc['src'].split('/')[-1], cc.get('a'), 'Y', y, flush=True)
    tipos = {}
    for b in bnd: tipos[b] = TS[ts_i % len(TS)]; ts_i += 1
    for k in range(nf):
        g = n; kl, nl, pu = kk0[k]; z = 1.0 + pu * kl / max(1, nl - 1)
        tt = g / FPS; ph = (tt % (2 * TB)) * FPS; ult = int(round((tt - ph / FPS) * FPS))
        if si > 0 and ph < 5 and min(abs(ult - c_) for c_ in cortes) > 2: z += 0.018 * (1 - ph / 5)
        zc = zs[k]
        f = aff(fr[k], z * zc[2], cx=zc[0], cy=zc[1]) if zc else aff(fr[k], z)
        if k >= nf - K and si < len(SEG) - 1: f = efeito(f, T[si], ((k - (nf - K) + 1) / K) ** 2, True)
        if k < K and si > 0: f = efeito(f, T[si - 1], ((K - k) / K) ** 2, False)
        for b in bnd:   # transição curta entre as cenas da mesma tela
            if b - K2 <= k < b: f = efeito(f, tipos[b], 0.7 * ((k - (b - K2) + 1) / K2) ** 2, True)
            elif b <= k < b + K2: f = efeito(f, tipos[b], 0.7 * ((b + K2 - k) / K2) ** 2, False)
        f = f.astype(np.float32) / 255
        if s.get('dim'):
            ramp = 1.0 if si == 0 else min(1.0, (k + 1) / 4); f = f * (1 - s['dim'] * ramp * grad(s.get('dimcy', 0.43)))
        if s.get('ov'):
            kk = k + (2 if si == 0 else 0); o = ov(s['ov'])[min(kk, 5)]; al = o[..., 3:4]; f = f * (1 - al) + o[..., :3] * al
        enc.stdin.write((np.clip(f, 0, 1) * 255 + 0.5).astype(np.uint8).tobytes()); n += 1
    print(s['id'], 'cenas', len(cenas), flush=True)
enc.stdin.close(); enc.wait()
json.dump({'ini': INI, 'ids': [s['id'] for s in SEG], 'Y': ys, 'sub': subs}, open('tempos.json', 'w'))
print('quadros', n, 'dur', round(n / FPS, 2), 'cortes', [round(x / FPS, 2) for x in INI], 'sub', [round(x / FPS, 2) for x in subs])
