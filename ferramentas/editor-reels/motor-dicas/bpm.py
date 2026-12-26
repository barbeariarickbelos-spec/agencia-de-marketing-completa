import numpy as np, subprocess, sys
SR=22050; hop=64; fps=SR/hop
for arg in sys.argv[1:]:
    f,drop=arg.split('@'); drop=float(drop)
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,np.float32)
    n=len(x)//hop; e=np.sqrt((x[:n*hop].reshape(n,hop)**2).mean(1)); o=np.maximum(np.diff(np.log(e+1e-4),prepend=0),0)
    a,b=int(drop*fps),int(min(drop+40,n/fps-2)*fps); seg=o[a:b]
    best=None
    for bpm in np.arange(70,180,0.05):
        T=60/bpm; 
        # comb score with phase fixed at drop
        idx=((np.arange(0,(b-a)/fps,T/2))*fps).astype(int); idx=idx[idx<len(seg)]
        s=seg[idx].mean() if len(idx) else 0
        s2=np.mean([seg[np.clip(idx+d,0,len(seg)-1)].mean() for d in (-1,1)])
        sc=s+0.5*s2
        if best is None or sc>best[0]: best=(sc,bpm)
    bpm=best[1]; bar=4*60/bpm
    print(f"{f.split('/')[-1]} bpm {bpm:.2f}  drop {drop:.2f}s = {drop/bar:.3f} compassos desde 0  (beat {60/bpm:.4f})")
