# Som do teste: voz (0-12 s) + trilha m158 com ducking + whoosh nos chicotes + impacto no logo.
import numpy as np, wave, subprocess, json
R10='/tmp/claude-0/s/335895220426/scratchpad/r10/'
SR=48000; DUR=13.5; N=int(SR*DUR); VZ=int(12.0*SR)
def rd(p):
    w=wave.open(p); x=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
    return x.reshape(-1,w.getnchannels())
voz=np.zeros(N,np.float32); v=rd(R10+'voz.wav')[:VZ,0]; voz[:len(v)]=v
for f,a,b in json.load(open(R10+'tempos.json')):
    i0,i1=int(a*SR),min(int(b*SR),VZ); seg=voz[i0:i1]
    if len(seg)==0: continue
    act=np.abs(seg)>0.01
    if act.any(): voz[i0:i1]=seg/(np.sqrt((seg[act]**2).mean())+1e-9)*0.1
k=int(0.03*SR); voz[VZ-k:VZ]*=np.linspace(1,0,k)
act=np.abs(voz)>1e-3; voz*=10**(-19/20)/np.sqrt((voz[act]**2).mean())
mus=rd(R10+'mus.wav')[:N]
env=np.convolve((np.abs(voz)>0.003).astype(np.float32),np.ones(int(0.25*SR))/int(0.25*SR),'same')>0.02
g=np.where(env,10**(-31/20),10**(-23/20)).astype(np.float32); k=int(0.12*SR); g=np.convolve(g,np.ones(k)/k,'same')
m=mus/(np.sqrt((mus**2).mean())+1e-9); m[-int(0.9*SR):]*=np.linspace(1,0,int(0.9*SR))[:,None]
L=m[:,0]*g+voz; Rr=m[:,1]*g+voz
src=open('/home/user/agencia/ferramentas/editor-reels/sfx.py').read()
ns={'np':np,'SR':SR,'N':N,'L':np.zeros(N),'R':np.zeros(N),'rng':np.random.default_rng(11)}
exec(src[src.index('def bp'):src.index('for c in')],ns)
for c in [4.2,6.967,12.0]: ns['whoosh'](c,amp=0.2,dur=0.36)
ns['hit'](0.03,0.45); ns['hit'](12.12,0.6)
L+=ns['L']*0.4; Rr+=ns['R']*0.4
st=np.stack([L,Rr],1); st/=max(1.0,np.abs(st).max()/0.95)
w=wave.open('mix_t.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st*32767).astype('<i2').tobytes()); w.close()
r=subprocess.run(['ffmpeg','-nostdin','-i','mix_t.wav','-af','loudnorm=I=-14:TP=-1.5:LRA=9:print_format=json','-f','null','-'],capture_output=True,text=True).stderr
j=json.loads(r[r.rindex('{'):r.rindex('}')+1])
af=(f"loudnorm=I=-14:TP=-1.5:LRA=9:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}"
    f":measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")
subprocess.run(['ffmpeg','-nostdin','-y','-v','error','-i','mix_t.wav','-af',af,'-ar','48000','mix_tn.wav'],check=True); print('audio ok',j['input_i'])
