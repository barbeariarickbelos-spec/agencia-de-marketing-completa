import os
# v8: base + correção de cor do rosto por tomada (gamma por canal) + texto de trás + Henrique recortado + camada da frente.
import numpy as np, subprocess, cv2, os, sys
S='/tmp/claude-0/s/335895220426/scratchpad'; N=1871; only=[int(x) for x in sys.argv[1:]]
G=np.load('/tmp/claude-0/s/335895220426/scratchpad/v10/luts10.npy'); os.chdir('/tmp/claude-0/s/335895220426/scratchpad/v8')
dec=subprocess.Popen(['ffmpeg','-v','error','-i','base8.mp4','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
enc=None
if not only:
    enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-i',S+'/v4/mix_final.wav','-map','0:v','-map','1:a','-t','62.366667',
      '-c:v','libx264','-preset','slow','-crf','17','-maxrate','9M','-bufsize','18M','-profile:v','high','-g','60','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart','/tmp/claude-0/s/335895220426/scratchpad/v10/reel1_v10_master.mp4'],stdin=subprocess.PIPE)
lut_cache={}
def lut(g):
    k=tuple(np.round(g,3))
    if k not in lut_cache: lut_cache[k]=[(np.power(np.arange(256)/255,gg)*255+0.5).clip(0,255).astype(np.uint8) for gg in g]
    return lut_cache[k]
def rgba(p):
    im=cv2.imread(p,cv2.IMREAD_UNCHANGED); return cv2.cvtColor(im,cv2.COLOR_BGRA2RGBA).astype(np.float32)/255
def over(b,o): a=o[...,3:4]; return b*(1-a)+o[...,:3]*a
for i in range(N):
    raw=dec.stdout.read(1080*1920*3)
    if len(raw)<1080*1920*3: break
    f=np.frombuffer(raw,np.uint8).reshape(1920,1080,3)
    L=G[i]; f=np.dstack([cv2.LUT(f[...,c],L[c]) for c in range(3)]).astype(np.float32)/255
    if os.path.exists(f'back/b{i:04d}.png'):
        m=cv2.imread(f'mask/m{i:04d}.png',0).astype(np.float32)[...,None]/255
        out=over(f,rgba(f'back/b{i:04d}.png')); out=out*(1-m)+f*m
    else: out=f
    out=over(out,rgba(f'front/f{i:04d}.png'))
    o8=(np.clip(out,0,1)*255+0.5).astype(np.uint8)
    if enc: enc.stdin.write(o8.tobytes())
    if i in only: cv2.imwrite(f'/tmp/claude-0/s/335895220426/scratchpad/v10/chk_{i}.jpg',cv2.cvtColor(o8,cv2.COLOR_RGB2BGR))
    if only and i>=max(only): break
if enc: enc.stdin.close(); enc.wait()
dec.kill()
