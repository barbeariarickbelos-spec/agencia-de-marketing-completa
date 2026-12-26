# Junta: você (recorte RVM) na frente do cenário 3D + luz vermelha na borda + textos do Reel. python3 comp3d.py qA saida.mp4 [N]
import subprocess, json, sys, numpy as np
from PIL import Image, ImageFilter
BG, OUT = sys.argv[1], sys.argv[2]; N = int(sys.argv[3]) if len(sys.argv) > 3 else 300
W, H, FPS = 1080, 1920, 30
T = json.load(open('../r10/tempos.json')); ST = [round(a * FPS) for f, a, b in T]
Z = [1.10, 1.15, 1.27, 1.37, 1.33, 1.38, 1.06, 1.18, 1.06, 1.20]          # zoom de cada pedaço (corte do r10)
BL = [('gancho', 0.0), ('m1', 4.2), ('m1b', 9.533)]; BS = [round(t * FPS) for _, t in BL]
ov = {i: [np.asarray(Image.open(f'../r10/ov/{i}_{k}.png').convert('RGBA'), np.float32) / 255 for k in range(6)] for i, _ in BL}
yy = np.linspace(0, 1, H)[:, None, None]; grad = np.clip((yy - 0.45) / 0.2, 0, 1).astype(np.float32)
xx = np.abs(np.linspace(-1, 1, W))[None, :, None].astype(np.float32)
RED = np.array([0xED, 0x29, 0x36], np.float32) / 255
rng = np.random.default_rng(3)
def rd(cmd, sz):
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    while True:
        b = p.stdout.read(sz)
        if len(b) < sz: return
        yield b
fg = rd(['ffmpeg', '-nostdin', '-v', 'error', '-i', 'r50_fgr.mkv', '-frames:v', str(N), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], W * H * 3)
ph = rd(['ffmpeg', '-nostdin', '-v', 'error', '-i', 'r50_pha.mkv', '-frames:v', str(N), '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], W * H)
enc = subprocess.Popen(['ffmpeg', '-nostdin', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                        '-ss', '0', '-i', '../r10/mixn.wav', '-t', f'{N / FPS:.3f}', '-af', f'afade=t=out:st={max(0, N / FPS - 0.6):.2f}:d=0.6',
                        '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
for n, (bf, bp) in enumerate(zip(fg, ph)):
    f = np.frombuffer(bf, np.uint8).reshape(H, W, 3).astype(np.float32) / 255
    a = (np.frombuffer(bp, np.uint8).reshape(H, W, 1).astype(np.float32) / 255)
    s = max(i for i in range(len(ST)) if ST[i] <= n); sc = Z[s] / Z[0]
    im = Image.open(f'{BG}/{n:04d}.png').convert('RGB')
    bw, bh = round(W * sc), round(H * sc); im = im.resize((bw, bh), Image.LANCZOS)
    x0, y0 = (bw - W) // 2, int((bh - H) * 0.31 / 1.0) if sc > 1 else 0
    im = im.crop((x0, y0, x0 + W, y0 + H)).filter(ImageFilter.GaussianBlur(3.5))          # fundo levemente fora de foco
    bg = np.asarray(im, np.float32) / 255
    bg = np.clip(bg + rng.normal(0, 0.012, (H, W, 1)).astype(np.float32), 0, 1)          # grão de câmera
    wrap = np.asarray(Image.fromarray((bg * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(24)), np.float32) / 255
    ab = np.asarray(Image.fromarray((a[..., 0] * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(10)), np.float32)[..., None] / 255
    edge = np.clip(a - ab, 0, 1) * 2.2 + np.clip(a * (1 - ab), 0, 1) * 0.0                  # faixa fina na borda de dentro
    p = np.clip(f * 0.94, 0, 1) ** 1.04                                                     # pessoa um pouco mais escura (cenário escuro)
    p = p + edge * (RED * 0.55 * (0.35 + 0.65 * xx)) + edge * wrap * 0.6                     # luz vermelha de recorte + luz do fundo na borda
    out = p * a + bg * (1 - a)
    sid = BL[max(i for i in range(len(BS)) if BS[i] <= n)][0]; k = n - BS[[b for b, _ in BL].index(sid)]
    if sid == 'gancho': k += 2; out = out * (1 - 0.55 * grad)
    o = ov[sid][min(k, 5)]; oa = o[..., 3:4]; out = out * (1 - oa) + o[..., :3] * oa
    enc.stdin.write((np.clip(out, 0, 1) * 255 + .5).astype(np.uint8).tobytes())
    if n % 60 == 0: print(BG, n, flush=True)
enc.stdin.close(); enc.wait(); print('pronto', OUT)
