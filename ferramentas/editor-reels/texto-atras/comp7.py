# Monta o vídeo final: base (câmera + desfoque) + texto de trás + Henrique recortado por cima + camada da frente.
import numpy as np, subprocess, cv2, os, sys
S='/tmp/claude-0/s/335895220426/scratchpad'
N=1871; only=[int(x) for x in sys.argv[1:]]
dec=subprocess.Popen(['ffmpeg','-v','error','-i','base7.mp4','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
enc=None
if not only:
    enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-i',S+'/v4/mix_final.wav','-map','0:v','-map','1:a','-t','62.366667',
      '-c:v','libx264','-preset','slow','-crf','17','-maxrate','9M','-bufsize','18M','-profile:v','high','-g','60','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart','reel1_v7_master.mp4'],stdin=subprocess.PIPE)
def rgba(p):
    im=cv2.imread(p,cv2.IMREAD_UNCHANGED); return cv2.cvtColor(im,cv2.COLOR_BGRA2RGBA).astype(np.float32)/255
def over(base,o):
    a=o[...,3:4]; return base*(1-a)+o[...,:3]*a
for i in range(N):
    raw=dec.stdout.read(1080*1920*3)
    if len(raw)<1080*1920*3: break
    f=np.frombuffer(raw,np.uint8).reshape(1920,1080,3).astype(np.float32)/255
    mp=f'mask/m{i:04d}.png'
    if os.path.exists(mp):
        m=cv2.imread(mp,0).astype(np.float32)[...,None]/255
        out=over(f,rgba(f'back/b{i:04d}.png')); out=out*(1-m)+f*m; out=over(out,rgba(f'front/f{i:04d}.png'))
    else:
        out=over(f,rgba(f'{S}/v6/ovf/o{i:04d}.png'))
    o8=(np.clip(out,0,1)*255+0.5).astype(np.uint8)
    if enc: enc.stdin.write(o8.tobytes())
    if i in only: cv2.imwrite(f'chk_{i}.jpg',cv2.cvtColor(o8,cv2.COLOR_RGB2BGR))
    if only and i>=max(only): break
if enc: enc.stdin.close(); enc.wait()
dec.kill()
