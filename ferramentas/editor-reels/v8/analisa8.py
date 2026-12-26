# Passa por todos os quadros: cor média da pele do rosto (para igualar as tomadas), corte de cena e máscara da pessoa nas janelas do texto atrás.
import mediapipe as mp, numpy as np, subprocess, cv2, os, json
from mediapipe.tasks.python import vision, BaseOptions
WIN=[(0,91),(599,628),(799,829),(939,980),(1075,1126),(1246,1285)]
os.makedirs('mask',exist_ok=True)
seg=vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(base_options=BaseOptions(model_asset_path='../v7/models/selfie_multiclass_256x256.tflite'),output_confidence_masks=True))
dec=subprocess.Popen(['ffmpeg','-v','error','-i','base8.mp4','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
res=[];prevs=None;prevm=None;i=0
while True:
    raw=dec.stdout.read(1080*1920*3)
    if len(raw)<1080*1920*3: break
    f=np.frombuffer(raw,np.uint8).reshape(1920,1080,3)
    r=seg.segment(mp.Image(image_format=mp.ImageFormat.SRGB,data=np.ascontiguousarray(f)))
    cm=[np.squeeze(c.numpy_view()) for c in r.confidence_masks]
    small=cv2.resize(f,(cm[0].shape[1],cm[0].shape[0]),interpolation=cv2.INTER_AREA).astype(np.float32)
    face=cm[3]>0.6
    rgb=small[face].mean(0).tolist() if face.sum()>50 else None
    sm=cv2.resize(f,(64,114)).astype(np.float32)
    diff=float(np.abs(sm-prevs).mean()) if prevs is not None else 0.0; prevs=sm
    res.append({'rgb':rgb,'diff':diff})
    if any(a<=i<b for a,b in WIN):
        m=1.0-cm[0]; m=cv2.resize(m,(1080,1920),interpolation=cv2.INTER_LINEAR)
        m=np.clip((m-0.35)/0.3,0,1); m=cv2.GaussianBlur(m,(0,0),2.0)
        if prevm is not None and any(a<i<b for a,b in WIN): m=0.6*m+0.4*prevm
        prevm=m; cv2.imwrite(f'mask/m{i:04d}.png',(m*255).astype(np.uint8))
    else: prevm=None
    i+=1
json.dump(res,open('analise.json','w'))
print('quadros',i)
