# Detecta o rosto do Henrique em cada trecho de origem (10 quadros/s) com UltraFace (onnxruntime).
import subprocess, json, sys, numpy as np, onnxruntime as ort
from PIL import Image
S='/tmp/claude-0/s/335895220426/scratchpad'; B='/home/user/agencia/brutos/reel1'
TM="zscale=tin=arib-std-b67:min=bt2020nc:pin=bt2020:rin=tv:t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p"
sess=ort.InferenceSession(f'{S}/facemodel/ultraface-rfb-320_raspberry_onnx_original.onnx',providers=['CPUExecutionProvider'])
FW=(40,20,10,5); FH=(30,15,8,4); MB=((10,16,24),(32,48),(64,96),(128,192,256))
pr=[]
for l,(wc,hc) in enumerate(zip(FW,FH)):
    for j in range(hc):
        for i in range(wc):
            for m in MB[l]: pr.append([(i+.5)/wc,(j+.5)/hc,m/320,m/240])
PR=np.clip(np.array(pr,np.float32),0,1)
def detect(img):  # img: PIL RGB of any size, 4:3 -> returns list of (score, x1,y1,x2,y2) in img px
    W,H=img.size; a=np.asarray(img.resize((320,240),Image.BILINEAR),np.float32)
    a=((a-127)/128).transpose(2,0,1)[None]
    c,l=sess.run(None,{'input':np.ascontiguousarray(a)}); c=c[0]; l=l[0]
    e=np.exp(c-c.max(1,keepdims=True)); sc=(e/e.sum(1,keepdims=True))[:,1]
    ctr=l[:,:2]*0.1*PR[:,2:]+PR[:,:2]; sz=np.exp(l[:,2:]*0.2)*PR[:,2:]
    bx=np.concatenate([ctr-sz/2,ctr+sz/2],1)
    k=sc>0.6
    if not k.any(): return []
    bx=bx[k]; sc=sc[k]; i=sc.argmax()
    b=bx[i]*[W,H,W,H]; return [(float(sc[i]),*map(float,b))]
SEG=json.load(open(f'{S}/v4/segs.json'))
out={}
FPS=10; w,h=540,960
for n,f,a,b in SEG:
    D=b-a
    p=subprocess.run(['ffmpeg','-nostdin','-v','error','-ss',str(a),'-t',f'{D:.3f}','-i',f'{B}/{f}.MOV','-vf',f'{TM},fps={FPS},scale={w}:{h}',
        '-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True,check=True).stdout
    fr=np.frombuffer(p,np.uint8).reshape(-1,h,w,3); res=[]
    for k,F in enumerate(fr):
        best=None
        for y0 in (0,185,370,555):  # janelas 540x405 (4:3)
            im=Image.fromarray(F[y0:y0+405])
            for s,x1,y1,x2,y2 in detect(im):
                if best is None or s>best[0]: best=(s,x1*2,(y1+y0)*2,x2*2,(y2+y0)*2)
        res.append([round(k/FPS,2)]+([round(v,1) for v in best] if best else []))
    out[n]=res
    miss=sum(1 for r in res if len(r)==1)
    cx=[ (r[2]+r[4])/2 for r in res if len(r)>1]; cy=[(r[3]+r[5])/2 for r in res if len(r)>1]; fw=[r[4]-r[2] for r in res if len(r)>1]
    print(n,f,len(res),'miss',miss,'cx %.0f-%.0f cy %.0f-%.0f fw %.0f'%(min(cx),max(cx),min(cy),max(cy),np.median(fw)) if cx else '',flush=True)
json.dump(out,open(f'{S}/v4/faces.json','w'))
