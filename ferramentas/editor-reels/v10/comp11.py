# v11 = v10 (mesmo filtro de pele/camiseta) + nas tomadas mais claras: fundo ~20% mais escuro e pessoa ~5% (pedido do Henrique).
import numpy as np, subprocess, cv2, os, sys
import mediapipe as mp
from mediapipe.tasks.python import vision, BaseOptions
S='/tmp/claude-0/s/335895220426/scratchpad'; V=S+'/v10'; N=1871; only=[int(x) for x in sys.argv[1:]]
os.chdir(S+'/v8')
L=np.load(V+'/luts10.npy'); FB=np.load(V+'/fundo10.npy')
B=[0,90,152,185,329,404,560,651,760,910,980,1052,1125,1285,1479,1521,1590,1662,1764,1871]
REF=np.nanmedian(FB[651+4:760-4])
fb=np.ones(N); fp=np.ones(N); take=np.zeros(N,int)
for k in range(19):
    s,e=B[k],B[k+1]; b=np.nanmedian(FB[s+4:e-4]); f=float(np.clip((REF/b)**0.35,0.75,1.0))
    fb[s:e]=f; fp[s:e]=1-(1-f)*0.25; take[s:e]=k
seg=vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(base_options=BaseOptions(model_asset_path=S+'/v7/models/selfie_multiclass_256x256.tflite'),output_confidence_masks=True))
dec=subprocess.Popen(['ffmpeg','-v','error','-i','base8.mp4','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
enc=None
if not only:
    enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-i',S+'/v4/mix_final.wav','-map','0:v','-map','1:a','-t','62.366667',
      '-c:v','libx264','-preset','slow','-crf','17','-maxrate','9M','-bufsize','18M','-profile:v','high','-g','60','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart',V+'/reel1_v11_master.mp4'],stdin=subprocess.PIPE)
def rgba(p):
    im=cv2.imread(p,cv2.IMREAD_UNCHANGED); return cv2.cvtColor(im,cv2.COLOR_BGRA2RGBA).astype(np.float32)/255
def over(b,o): a=o[...,3:4]; return b*(1-a)+o[...,:3]*a
prev=None
for i in range(N):
    raw=dec.stdout.read(1080*1920*3)
    if len(raw)<1080*1920*3: break
    f8=np.frombuffer(raw,np.uint8).reshape(1920,1080,3)
    f8=np.dstack([cv2.LUT(f8[...,c],L[i,c]) for c in range(3)])
    f=f8.astype(np.float32)/255
    if fb[i]<0.999:
        sm=cv2.resize(f8,(540,960),interpolation=cv2.INTER_AREA)
        r=seg.segment(mp.Image(image_format=mp.ImageFormat.SRGB,data=np.ascontiguousarray(sm)))
        m=1.0-np.squeeze(r.confidence_masks[0].numpy_view())
        m=cv2.resize(m,(1080,1920),interpolation=cv2.INTER_LINEAR)
        m=cv2.GaussianBlur(np.clip((m-0.3)/0.4,0,1),(0,0),5)
        if prev is not None and take[i-1]==take[i]: m=0.5*m+0.5*prev
        prev=m
        gain=fp[i]*m+fb[i]*(1-m); f=f*gain[...,None]
    else: prev=None
    if os.path.exists(f'back/b{i:04d}.png'):
        mk=cv2.imread(f'mask/m{i:04d}.png',0).astype(np.float32)[...,None]/255
        out=over(f,rgba(f'back/b{i:04d}.png')); out=out*(1-mk)+f*mk
    else: out=f
    out=over(out,rgba(f'front/f{i:04d}.png'))
    o8=(np.clip(out,0,1)*255+0.5).astype(np.uint8)
    if enc: enc.stdin.write(o8.tobytes())
    if i in only: cv2.imwrite(f'{V}/c11_{i}.jpg',cv2.cvtColor(o8,cv2.COLOR_RGB2BGR))
    if only and i>=max(only): break
if enc: enc.stdin.close(); enc.wait()
dec.kill()
print('fatores fundo',[round(float(fb[B[k]]),2) for k in range(19)])
