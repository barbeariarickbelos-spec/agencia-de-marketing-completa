# Medição robusta (não muda com o zoom): miolo da pele do rosto (máscara erodida ~18% da largura do rosto) e roupa erodida.
import mediapipe as mp, numpy as np, subprocess, cv2, sys
from mediapipe.tasks.python import vision, BaseOptions
vid,out=sys.argv[1],sys.argv[2]
seg=vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(base_options=BaseOptions(model_asset_path='/tmp/claude-0/s/335895220426/scratchpad/v7/models/selfie_multiclass_256x256.tflite'),output_confidence_masks=True))
W,H=540,960
dec=subprocess.Popen(['ffmpeg','-v','error','-i',vid,'-vf',f'scale={W}:{H}','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
R=[];i=0
while True:
    raw=dec.stdout.read(W*H*3)
    if len(raw)<W*H*3: break
    f=np.frombuffer(raw,np.uint8).reshape(H,W,3)
    r=seg.segment(mp.Image(image_format=mp.ImageFormat.SRGB,data=np.ascontiguousarray(f)))
    cm=[cv2.resize(np.squeeze(c.numpy_view()),(W,H)) for c in r.confidence_masks]
    row=[i]
    for cls,fr in ((3,0.18),(4,0.08)):
        m=(cm[cls]>0.6).astype(np.uint8)
        n,lab,st,_=cv2.connectedComponentsWithStats(m)
        if n>1:
            k=1+np.argmax(st[1:,cv2.CC_STAT_AREA]); m=(lab==k).astype(np.uint8)
            w=st[k,cv2.CC_STAT_WIDTH]; e=max(3,int(w*fr))|1
            m=cv2.erode(m,np.ones((e,e),np.uint8))
        p=f[m.astype(bool)]
        row+=(np.median(p,0).tolist() if len(p)>60 else [np.nan]*3)
    R.append(row); i+=1
np.save(out,np.array(R)); print('ok',len(R))
