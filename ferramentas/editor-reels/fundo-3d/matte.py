# Recorte com RobustVideoMatting (ONNX, CPU). Lê base.mp4 do r10, zera a memória em cada corte.
import subprocess, json, sys, time, numpy as np, onnxruntime as ort
MOD = sys.argv[1]; NF = int(sys.argv[2]); OUT = sys.argv[3]
W, H = 1080, 1920
so = ort.SessionOptions(); so.intra_op_num_threads = 4
s = ort.InferenceSession(f'/home/user/agencia/ferramentas/editor-reels/modelos/rvm/rvm_{MOD}_fp32.onnx', so, providers=['CPUExecutionProvider'])
cuts = {round(a * 30) for f, a, b in json.load(open('../r10/tempos.json'))}
dec = subprocess.Popen(['ffmpeg', '-nostdin', '-v', 'error', '-i', '../r10/base.mp4', '-frames:v', str(NF), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
ea = subprocess.Popen(['ffmpeg', '-nostdin', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'gray', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-c:v', 'ffv1', f'{OUT}_pha.mkv'], stdin=subprocess.PIPE)
ef = subprocess.Popen(['ffmpeg', '-nostdin', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-c:v', 'ffv1', f'{OUT}_fgr.mkv'], stdin=subprocess.PIPE)
z = np.zeros((1, 1, 1, 1), np.float32); rec = [z] * 4; dr = np.array([0.25], np.float32); t0 = time.time(); n = 0
while True:
    b = dec.stdout.read(W * H * 3)
    if len(b) < W * H * 3: break
    if n in cuts: rec = [z] * 4
    x = np.frombuffer(b, np.uint8).reshape(H, W, 3).astype(np.float32).transpose(2, 0, 1)[None] / 255
    fgr, pha, *rec = s.run(None, {'src': x, 'r1i': rec[0], 'r2i': rec[1], 'r3i': rec[2], 'r4i': rec[3], 'downsample_ratio': dr})
    ea.stdin.write((np.clip(pha[0, 0], 0, 1) * 255 + .5).astype(np.uint8).tobytes())
    ef.stdin.write((np.clip(fgr[0].transpose(1, 2, 0), 0, 1) * 255 + .5).astype(np.uint8).tobytes())
    n += 1
    if n % 30 == 0: print(n, f'{(time.time() - t0) / n:.2f}s/quadro', flush=True)
for e in (ea, ef): e.stdin.close(); e.wait()
print('fim', n, f'{time.time() - t0:.0f}s')
