# Máscara da pessoa (MediaPipe selfie multiclass) + medidas da cabeça por quadro.
import mediapipe as mp, numpy as np, subprocess, os, cv2, json
from mediapipe.tasks.python import vision, BaseOptions
M='/home/user/agencia/ferramentas/editor-reels/modelos/selfie_multiclass_256x256.tflite'
os.makedirs('mask',exist_ok=True)
seg=vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(base_options=BaseOptions(model_asset_path=M),output_confidence_masks=True,running_mode=vision.RunningMode.IMAGE))
p=subprocess.run(['ffmpeg','-v','error','-i','base12.mp4','-frames:v','360','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
fr=np.frombuffer(p,np.uint8).reshape(-1,1920,1080,3); prev=None; info=[]
for i,f in enumerate(fr):
    r=seg.segment(mp.Image(image_format=mp.ImageFormat.SRGB,data=np.ascontiguousarray(f)))
    cm=r.confidence_masks
    m=1.0-cm[0].numpy_view().astype(np.float32)           # tudo que não é fundo
    hair=cm[1].numpy_view().astype(np.float32); face=cm[3].numpy_view().astype(np.float32)
    if m.shape!=(1920,1080):
        m=cv2.resize(m,(1080,1920)); hair=cv2.resize(hair,(1080,1920)); face=cv2.resize(face,(1080,1920))
    m=np.clip((m-0.35)/0.3,0,1); m=cv2.GaussianBlur(m,(0,0),2.0)
    if prev is not None: m=0.6*m+0.4*prev
    prev=m; cv2.imwrite(f'mask/m{i:04d}.png',(m*255).astype(np.uint8))
    hd=((hair+face)>0.5)
    ys,xs=np.nonzero(hd)
    if len(ys): info.append([int(ys.min()),int(ys.max()),int(np.median(xs)),int(xs.min()),int(xs.max())])
    else: info.append(info[-1] if info else [400,800,540,400,680])
json.dump(info,open('cabeca.json','w'))
print(len(fr), info[0], info[150], info[300])
