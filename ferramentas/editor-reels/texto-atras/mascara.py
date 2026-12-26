# Recorta a pessoa (MediaPipe selfie multiclass) nos quadros das janelas de texto atrás. Saída: máscara PNG por quadro.
import mediapipe as mp, numpy as np, subprocess, os, cv2
from mediapipe.tasks.python import vision, BaseOptions
W=[(0,91),(939,980),(1075,1126)]
os.makedirs('mask',exist_ok=True)
seg=vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(base_options=BaseOptions(model_asset_path='models/selfie_multiclass_256x256.tflite'),output_confidence_masks=True,running_mode=vision.RunningMode.IMAGE))
for a,b in W:
    p=subprocess.run(['ffmpeg','-v','error','-i','base7.mp4','-vf',f"select='between(n,{a},{b-1})'",'-vsync','0','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
    fr=np.frombuffer(p,np.uint8).reshape(-1,1920,1080,3); prev=None
    for i,f in enumerate(fr):
        r=seg.segment(mp.Image(image_format=mp.ImageFormat.SRGB,data=np.ascontiguousarray(f)))
        m=1.0-r.confidence_masks[0].numpy_view().astype(np.float32)
        m=cv2.resize(m,(1080,1920),interpolation=cv2.INTER_LINEAR) if m.shape!=(1920,1080) else m
        m=np.clip((m-0.35)/0.3,0,1); m=cv2.GaussianBlur(m,(0,0),2.0)
        if prev is not None: m=0.6*m+0.4*prev
        prev=m; cv2.imwrite(f'mask/m{a+i:04d}.png',(m*255).astype(np.uint8))
    print(a,b,len(fr))
