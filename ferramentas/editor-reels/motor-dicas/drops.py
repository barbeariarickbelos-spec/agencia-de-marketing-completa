import numpy as np, subprocess, sys
SR=22050; hop=220; fps=SR/hop
def ld(f,af=None):
    a=['ffmpeg','-v','error','-i',f]+(['-af',af] if af else [])+['-ac','1','-ar',str(SR),'-f','f32le','-']
    return np.frombuffer(subprocess.run(a,capture_output=True).stdout,np.float32)
for f in sys.argv[1:]:
    x=ld(f); lo=ld(f,'lowpass=f=150,lowpass=f=150'); n=min(len(x),len(lo))//hop
    r=20*np.log10(np.sqrt((x[:n*hop].reshape(n,hop)**2).mean(1))+1e-9)
    rl=20*np.log10(np.sqrt((lo[:n*hop].reshape(n,hop)**2).mean(1))+1e-9)
    # smoothed 0.5s windows
    k=int(0.5*fps); sm=np.convolve(10**(rl/10),np.ones(k)/k,'same'); sl=10*np.log10(sm+1e-12)
    smt=10*np.log10(np.convolve(10**(r/10),np.ones(k)/k,'same')+1e-12)
    # drop = rise of low band: mean(next 1.5s) - mean(prev 1.5s)
    w=int(1.5*fps); cand=[]
    for i in range(w, min(n-w, int(60*fps))):
        rise=sl[i:i+w].mean()-sl[i-w:i].mean()
        cand.append((rise,i))
    cand.sort(reverse=True); picks=[]
    for rise,i in cand:
        if all(abs(i-j)>3*fps for _,j in picks): picks.append((rise,i))
        if len(picks)==3: break
    # refine each pick to the onset: first frame where rl jumps
    out=[]
    for rise,i in sorted(picks,key=lambda p:p[1]):
        seg=rl[i-int(0.6*fps):i+int(0.6*fps)]; d=np.diff(seg); j=i-int(0.6*fps)+int(np.argmax(d))+1
        out.append(f'{j/fps:6.2f}s(+{rise:4.1f}dB, {smt[j-int(fps)]:.0f}->{smt[j+int(fps)]:.0f})')
    print(f.split('/')[-1], ' | '.join(out))
