# Um filtro só para o vídeo inteiro: cada tomada é casada (histograma por canal, só pixels do Henrique: rosto, cabelo, roupa)
# com a tomada de referência escolhida pelo Henrique ("QUE SABE O", ~22,5 s, como ele viu na v8).
import mediapipe as mp, numpy as np, subprocess, cv2, json, sys
from mediapipe.tasks.python import vision, BaseOptions
V8='/tmp/claude-0/s/335895220426/scratchpad/v8'; REF=675
a=json.load(open(V8+'/analise.json')); d=np.array([x['diff'] for x in a]); N=len(d)
b=[0]+[i for i in range(1,N) if d[i]>18]+[N]
segs=[]
for s,e in zip(b[:-1],b[1:]):
    if segs and e-s<12: segs[-1][1]=e
    else: segs.append([s,e])
G=np.load(V8+'/gamma.npy')
pick={}
for k,(s,e) in enumerate(segs):
    lo,hi=s+3,e-3
    if hi<=lo: lo,hi=s,e
    for f in np.linspace(lo,hi-1,6).astype(int): pick[int(f)]=k
refseg=[k for k,(s,e) in enumerate(segs) if s<=REF<e][0]
seg=vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(base_options=BaseOptions(model_asset_path='/tmp/claude-0/s/335895220426/scratchpad/v7/models/selfie_multiclass_256x256.tflite'),output_confidence_masks=True))
dec=subprocess.Popen(['ffmpeg','-v','error','-i',V8+'/base8.mp4','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
px={k:[] for k in range(len(segs))}; ref=[]
lutg=lambda g:np.stack([(np.power(np.arange(256)/255,gg)*255+0.5).clip(0,255).astype(np.uint8) for gg in g])
for i in range(N):
    raw=dec.stdout.read(1080*1920*3)
    if i not in pick: continue
    f=np.frombuffer(raw,np.uint8).reshape(1920,1080,3)
    r=seg.segment(mp.Image(image_format=mp.ImageFormat.SRGB,data=np.ascontiguousarray(f)))
    bg=np.squeeze(r.confidence_masks[0].numpy_view())
    m=cv2.resize((bg<0.3).astype(np.uint8),(1080,1920),interpolation=cv2.INTER_NEAREST).astype(bool)
    p=f[m][::7]; px[pick[i]].append(p)
    if pick[i]==refseg:
        L=lutg(G[i]); ref.append(np.stack([L[c][p[:,c]] for c in range(3)],1))
dec.kill()
q=np.linspace(0,100,201)
R=np.concatenate(ref)
rq=[np.percentile(R[:,c],q) for c in range(3)]
luts=[]
for k in range(len(segs)):
    P=np.concatenate(px[k]); lut=[]
    for c in range(3):
        sq=np.percentile(P[:,c],q)
        sq=np.maximum.accumulate(sq+np.arange(len(sq))*1e-4)
        x=np.concatenate([[0],sq[2:-2],[255]]); y=np.concatenate([[min(rq[c][0],rq[c][2])*0.5],rq[c][2:-2],[max(rq[c][-1],250)]])
        l=np.interp(np.arange(256),x,y)
        l=cv2.GaussianBlur(l.reshape(1,-1).astype(np.float32),(0,0),3).ravel()
        l=np.maximum.accumulate(l)
        lut.append(np.clip(l+0.5,0,255).astype(np.uint8))
    luts.append(np.stack(lut))
F=np.zeros((N,3,256),np.uint8)
for k,(s,e) in enumerate(segs): F[s:e]=luts[k]
np.save('luts9.npy',F); json.dump(segs,open('segs9.json','w'))
print('tomadas',len(segs),'ref',segs[refseg])
