# Borrar o cartão de preços do Clube (START/FLEX/VIP) que aparece no espelho nos clipes 0173 e 0174.
# Rastreia o cartão quadro a quadro (CSRT do OpenCV) a partir de uma caixa inicial e borra com folga.
import cv2, numpy as np
INI = {'0173': (190, 1080, 370, 300), '0174': (100, 1090, 370, 275)}   # x, y, w, h no 1º quadro (1080x1920)
def caixas(frames, clip):
    tr = cv2.TrackerCSRT_create(); tr.init(cv2.cvtColor(frames[0], cv2.COLOR_RGB2BGR), INI[clip]); out = [INI[clip]]
    for f in frames[1:]:
        ok, b = tr.update(cv2.cvtColor(f, cv2.COLOR_RGB2BGR))
        out.append(tuple(int(v) for v in b) if ok else out[-1])
    # suaviza (média móvel de 5 quadros)
    a = np.array(out, np.float32); k = 5; pad = np.pad(a, ((k // 2, k // 2), (0, 0)), mode='edge')
    a = np.stack([pad[i:i + len(a)].mean(0) for i in range(k)]).mean(0) if False else np.array([pad[i:i + k].mean(0) for i in range(len(a))])
    return a
def borrar(f, b, folga=34):
    x, y, w, h = b; H, W = f.shape[:2]
    x0, y0 = max(0, int(x - folga)), max(0, int(y - folga)); x1, y1 = min(W, int(x + w + folga)), min(H, int(y + h + folga))
    if x1 <= x0 or y1 <= y0: return f
    r = f[y0:y1, x0:x1]
    p = cv2.resize(cv2.resize(r, (max(1, (x1 - x0) // 22), max(1, (y1 - y0) // 22)), interpolation=cv2.INTER_AREA), (x1 - x0, y1 - y0), interpolation=cv2.INTER_LINEAR)
    p = cv2.GaussianBlur(p, (0, 0), 9)
    m = np.zeros((y1 - y0, x1 - x0), np.float32); e = 14
    m[e:-e, e:-e] = 1; m = cv2.GaussianBlur(m, (0, 0), 7)[..., None]
    g = f.copy(); g[y0:y1, x0:x1] = (r * (1 - m) + p * m).astype(np.uint8); return g

# Tabela "Serviços & valores" da parede (reflexo no espelho, atrás do barbeiro): rastreia e borra SÓ o fundo
# (a pessoa fica nítida: máscara do RobustVideoMatting).
INI_P = {'0173': (228, 112, 290, 405), '0174': (362, 86, 250, 390)}
def caixas_p(frames, clip):
    tr = cv2.TrackerCSRT_create(); tr.init(cv2.cvtColor(frames[0], cv2.COLOR_RGB2BGR), INI_P[clip]); out = [INI_P[clip]]
    for f in frames[1:]:
        ok, b = tr.update(cv2.cvtColor(f, cv2.COLOR_RGB2BGR)); out.append(tuple(int(v) for v in b) if ok else out[-1])
    a = np.array(out, np.float32); k = 5; pad = np.pad(a, ((k // 2, k // 2), (0, 0)), mode='edge')
    return np.array([pad[i:i + k].mean(0) for i in range(len(a))])
def alfas(frames):
    import onnxruntime as ort
    so = ort.SessionOptions(); so.intra_op_num_threads = 4
    s = ort.InferenceSession('/home/user/agencia/ferramentas/editor-reels/modelos/rvm/rvm_mobilenetv3_fp32.onnx', so, providers=['CPUExecutionProvider'])
    z = np.zeros((1, 1, 1, 1), np.float32); rec = [z] * 4; dr = np.array([0.25], np.float32); out = []
    for f in frames:
        x = f.astype(np.float32).transpose(2, 0, 1)[None] / 255
        fgr, pha, *rec = s.run(None, {'src': x, 'r1i': rec[0], 'r2i': rec[1], 'r3i': rec[2], 'r4i': rec[3], 'downsample_ratio': dr})
        out.append(np.clip(pha[0, 0], 0, 1))
    return out
def borrar_fundo(f, b, alfa, folga=30):
    x, y, w, h = b; H, W = f.shape[:2]
    x0, y0 = max(0, int(x - folga)), max(0, int(y - folga)); x1, y1 = min(W, int(x + w + folga)), min(H, int(y + h + folga))
    if x1 <= x0 or y1 <= y0: return f
    r = f[y0:y1, x0:x1]
    p = cv2.resize(cv2.resize(r, (max(1, (x1 - x0) // 20), max(1, (y1 - y0) // 20)), interpolation=cv2.INTER_AREA), (x1 - x0, y1 - y0), interpolation=cv2.INTER_LINEAR)
    p = cv2.GaussianBlur(p, (0, 0), 8)
    m = np.zeros((y1 - y0, x1 - x0), np.float32); e = 12; m[e:-e, e:-e] = 1; m = cv2.GaussianBlur(m, (0, 0), 6)
    pa = cv2.dilate(alfa[y0:y1, x0:x1], np.ones((7, 7), np.uint8)); pa = cv2.GaussianBlur(pa, (0, 0), 2)
    m = (m * (1 - pa))[..., None]
    g = f.copy(); g[y0:y1, x0:x1] = (r * (1 - m) + p * m).astype(np.uint8); return g
