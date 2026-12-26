# Brilho só do FUNDO (fora da pessoa) por tomada, com o filtro v10.
import mediapipe as mp, numpy as np, subprocess, cv2
from mediapipe.tasks.python import vision, BaseOptions
seg=vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(base_options=BaseOptions(model_asset_path='/tmp/claude-0/s/335895220426/scratchpad/v7/models/selfie_multiclass_256x256.tflite'),output_confidence_masks=True))
L=np.load('luts10.npy'); W,H=270,480
B=[0,90,152,185,329,404,560,651,760,910,980,1052,1125,1285,1479,1521,1590,1662,1764,1871]
dec=subprocess.Popen(['ffmpeg','-v','error','-i','../v8/base8.mp4','-vf',f'scale={W}:{H}','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
R=np.full(1871,np.nan)
for i in range(1871):
    f=np.frombuffer(dec.stdout.read(W*H*3),np.uint8).reshape(H,W,3)
    if i%4: continue
    g=np.stack([L[i,c][f[...,c]] for c in range(3)],-1)
    r=seg.segment(mp.Image(image_format=mp.ImageFormat.SRGB,data=np.ascontiguousarray(g)))
    bg=cv2.resize(np.squeeze(r.confidence_masks[0].numpy_view()),(W,H))>0.8
    y=(0.299*g[...,0]+0.587*g[...,1]+0.114*g[...,2]).astype(np.float32)
    R[i]=np.median(y[bg]) if bg.sum()>500 else np.nan
np.save('fundo10.npy',R)
for k in range(19):
    s,e=B[k]+4,B[k+1]-4; print(k,B[k],'fundo %.1f'%np.nanmedian(R[s:e]))
