# Efeitos sonoros do Reel 1 v4 (gancho de 3 s na frente) (sintetizados): whoosh nas transições de zoom e "impacto" nos destaques.
import numpy as np, wave
SR=48000; DUR=62.37; N=int(SR*DUR); L=np.zeros(N); R=np.zeros(N); rng=np.random.default_rng(5)
def bp(x,lo,hi):
    X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR); X[(f<lo)|(f>hi)]=0; return np.fft.irfft(X,len(x))
def add(sig,st,gl=1,gr=1):
    i=int(st*SR); n=min(len(sig),N-i)
    if n>0: L[i:i+n]+=sig[:n]*gl; R[i:i+n]+=sig[:n]*gr
def whoosh(c,amp=0.22,dur=0.42):
    n=int(dur*SR); tt=np.linspace(0,1,n); src=rng.normal(0,1,n); o=np.zeros(n); seg=1024
    for i in range(0,n,seg):
        fc=400+6000*np.sin(np.pi*tt[i])**2; ch=src[i:i+seg]
        if len(ch)>64: o[i:i+seg]=bp(ch,fc*0.6,fc*1.6)
    env=np.sin(np.pi*tt)**2; pan=np.linspace(0.3,1.0,n)
    add(o*env*amp*pan[::-1],c-dur/2,1,0); add(o*env*amp*pan,c-dur/2,0,1)
def hit(t,amp=0.5):
    n=int(0.9*SR); tt=np.arange(n)/SR
    boom=np.sin(2*np.pi*(48+110*np.exp(-tt*30))*tt)*np.exp(-tt*6)
    click=bp(rng.normal(0,1,n),2000,9000)*np.exp(-tt*120)*0.5
    snap=bp(rng.normal(0,1,n),800,4000)*np.exp(-tt*35)*0.25
    add((boom+click+snap)*amp,t-0.005)
HD=3.0
for c in [HD]+[x+HD for x in [3.152,15.667,22.333,32.061,39.788,47.697,52.394]]: whoosh(c)
hit(0.69,.6)  # gancho: 3X
for t,a in [(x+HD,y) for x,y in [(2.30,.5),(7.0,.38),(9.86,.38),(16.96,.38),(21.66,.38),(23.62,.42),(28.30,.42),(32.82,.6),(38.52,.55),(46.36,.45),(57.0,.55)]]: hit(t,a)
pk=max(abs(L).max(),abs(R).max()); L/=pk/0.9; R/=pk/0.9
st=np.empty(2*N); st[0::2]=L; st[1::2]=R
w=wave.open('sfx.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st*32767).astype('<i2').tobytes()); w.close(); print('ok')
