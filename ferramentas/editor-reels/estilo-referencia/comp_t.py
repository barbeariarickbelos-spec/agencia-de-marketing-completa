# Teste "edição da referência" (25/12): palavra gigante atrás + legenda cinética (frase pequena + palavra grande),
# caixa vermelha, texto em arco, cartão com pop, eco no "a mesma coisa", chicote (whip) nos cortes e logo com glitch.
import numpy as np, cv2, subprocess, json, sys, math
FPS=30; NB=360; NE=45; N=NB+NE; W,H=1080,1920
only=[int(x) for x in sys.argv[1:]]
def ld(k):
    im=cv2.imread(f'el/{k}.png',cv2.IMREAD_UNCHANGED).astype(np.float32)/255
    return np.dstack([im[...,2],im[...,1],im[...,0],im[...,3]])
E={}
def el(k):
    if k not in E: E[k]=ld(k)
    return E[k]
def blit(img,k,cx,cy,s=1.0,a=1.0,maxw=720,dx=0):
    if a<=0.01 or s<=0.02: return
    e=el(k); s0=min(1.0,maxw/e.shape[1]); sc=s0*s
    e=cv2.resize(e,(max(1,int(e.shape[1]*sc)),max(1,int(e.shape[0]*sc))),interpolation=cv2.INTER_AREA if sc<1 else cv2.INTER_CUBIC)
    h,w=e.shape[:2]; x0=int(round(cx-w/2+dx)); y0=int(round(cy-h/2))
    xa,ya=max(0,x0),max(0,y0); xb,yb=min(W,x0+w),min(H,y0+h)
    if xa>=xb or ya>=yb: return
    sub=e[ya-y0:yb-y0,xa-x0:xb-x0]; al=sub[...,3:4]*a
    img[ya:yb,xa:xb]=img[ya:yb,xa:xb]*(1-al)+sub[...,:3]*al
def back_ease(p,o=1.7): p=min(max(p,0),1); return 1+(o+1)*(p-1)**3+o*(p-1)**2
def cub(p): p=min(max(p,0),1); return 1-(1-p)**3
# (elemento, início s, fim s, cx, cy, tipo, maxw)
IT=[('box_bom',0.40,1.10,540,1300,'pop',720),
    ('l_nao_fica',1.10,2.80,540,1090,'lead',720),('b_paga_mais',2.02,2.80,540,1215,'pop',720),
    ('a_ele_fica',2.80,4.20,540,1075,'pop',720),('b_cresce',3.50,4.20,540,1200,'pop',720),
    ('c_motivo',4.26,5.30,540,1185,'pop',720),
    ('l_enxerga',5.30,6.967,540,1100,'lead',720),('b_futuro',6.28,6.967,540,1225,'pop',720),
    ('l_tempo',7.04,9.533,540,1075,'lead',720),('b_mesma',8.62,9.533,540,1200,'echo',720),
    ('a_sem_saber',9.58,12.0,540,1050,'pop',720),('l_pode',11.10,12.0,540,1145,'lead',720),('b_chegar',11.38,12.0,540,1262,'pop',720)]
BACK=[('g_barbeiro',0.0,1.30,540,470,900)]   # palavra gigante atrás (topo das letras em y ~270)
def anim(i,t0,t1,kind):
    t=i/FPS; f=(t-t0)*FPS; fo=(t1-t)*FPS
    if t<t0 or t>=t1: return None
    out=min(1.0,fo/3.0); s_out=0.92+0.08*out
    if kind=='lead': return dict(s=s_out,a=min(1,f/4)*out,dy=40*(1-cub(f/6)))
    return dict(s=(0.55+0.45*back_ease(f/7))*s_out,a=min(1,f/3)*out,dy=0)
def whip(img,i):
    # chicote: sai acelerando pra esquerda (4 quadros) e entra da direita freando (4 quadros)
    for c in (126,209,360):
        if c-4<=i<c: p=(i-(c-4)+1)/4; dx=-0.9*W*p*p; dp=-0.9*W*(p*p-((p-0.25)**2 if p>0.25 else 0))
        elif c<=i<c+4: p=(c+4-i)/4; dx=0.9*W*p*p; dp=0.9*W*(p*p-(p-0.25)**2)
        else: continue
        M=np.float32([[1,0,dx],[0,1,0]]); img=cv2.warpAffine(img,M,(W,H),borderMode=cv2.BORDER_REFLECT)
        k=int(abs(dp)*0.9)+1
        if k>2: img=cv2.blur(img,(k,1))
        return img
    return img
# fundo do logo: preto da marca + brilho vermelho
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); rr=np.sqrt((xx-540)**2+((yy-900)*0.8)**2)
GLOW=np.exp(-(rr/520)**2)[...,None]*np.array([0.93,0.16,0.21],np.float32)
BG=np.ones((H,W,3),np.float32)*np.array([13,13,13],np.float32)/255
rng=np.random.default_rng(3)
def logo(t):
    g=0.35+0.25*math.exp(-((t-8)/5)**2); img=BG+GLOW*g
    lay=np.zeros((H,W,4),np.float32); tmp=np.zeros((H,W,3),np.float32); a0=np.zeros((H,W,3),np.float32)
    # camada do nome em RGBA para o glitch
    nm=el('fim_nome'); s=min(1.0,880/nm.shape[1])*(1.0+0.03*min(1,t/44)); 
    e=cv2.resize(nm,(int(nm.shape[1]*s),int(nm.shape[0]*s)),interpolation=cv2.INTER_AREA); h,w=e.shape[:2]
    x0,y0=540-w//2,870-h//2; lay[y0:y0+h,x0:x0+w]=e
    if t<14:
        A=130*(1-t/14); y=y0
        while y<y0+h:
            bh=int(rng.integers(18,90)); band=lay[y:y+bh].copy()
            if t<8 and rng.random()<0.18: band[...,3]*=0.0
            sh=int(rng.uniform(-A,A)); lay[y:y+bh]=np.roll(band,sh,axis=1); y+=bh
        sp=int(A/6)+2; r=np.roll(lay,sp,axis=1); b=np.roll(lay,-sp,axis=1)
        al=np.maximum(lay[...,3],np.maximum(r[...,3],b[...,3]))[...,None]
        col=np.dstack([r[...,0]*r[...,3],lay[...,1]*lay[...,3],b[...,2]*b[...,3]])/np.maximum(al,1e-4)
        fl=1.0 if (t>3 or t%2==0) else 0.35
        img=img*(1-al*fl)+col*al*fl
    else:
        al=lay[...,3:4]; img=img*(1-al)+lay[...,:3]*al
    if t>=16:
        f=t-16; blit(img,'fim_arroba',540,1150,s=0.55+0.45*back_ease(f/7),a=min(1,f/3))
    return img
dec=subprocess.Popen(['ffmpeg','-v','error','-i','base12.mp4','-frames:v',str(NB),'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
enc=None
if not only:
    enc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-i','mix_tn.wav',
        '-map','0:v','-map','1:a','-t',str(N/FPS),'-c:v','libx265','-preset','medium','-crf','22','-tag:v','hvc1','-pix_fmt','yuv420p',
        '-c:a','aac','-b:a','160k','-movflags','+faststart','teste_edicao-referencia.mp4'],stdin=subprocess.PIPE)
last=None
for i in range(N):
    if i<NB:
        raw=dec.stdout.read(W*H*3); f=np.frombuffer(raw,np.uint8).reshape(H,W,3).astype(np.float32)/255; last=f
        m=cv2.imread(f'mask/m{min(i,359):04d}.png',0).astype(np.float32)[...,None]/255
        t=i/FPS; SH=300.0 if t<0.8 else 300.0*(1-cub((t-0.8)/0.5))
        if SH>0.5:
            M=np.float32([[1,0,0],[0,1,SH]]); f=cv2.warpAffine(f,M,(W,H),borderMode=cv2.BORDER_REFLECT)
            m=cv2.warpAffine(m[...,0],M,(W,H),borderMode=cv2.BORDER_CONSTANT,borderValue=0)[...,None]
            b=int(SH)+40; band=cv2.GaussianBlur(f[:b],(0,0),22)*0.55
            wgt=np.clip((np.arange(b,dtype=np.float32)-(SH-40))/80,0,1)[:,None,None]; f[:b]=band*(1-wgt)+f[:b]*wgt
            gr=np.clip(1-np.arange(H,dtype=np.float32)/(SH+260),0,1)[:,None,None]*0.6; f=f*(1-gr)
        bg=f*0.84                                    # fundo um pouco mais escuro: a pessoa e o texto saltam
        for k,t0,t1,cx,cy,mw in BACK:
            t=i/FPS
            if t0<=t<t1:
                fr=(t-t0)*FPS; fo=(t1-t)*FPS; a=min(1,fr/5)*min(1,fo/3)
                blit(bg,k,cx,cy+160*(1-cub(fr/8))-(300-SH),s=1.0+0.04*(t-t0),a=a,maxw=mw)
        out=bg*(1-m)+f*m
        for k,t0,t1,cx,cy,kind,mw in IT:
            an=anim(i,t0,t1,kind)
            if not an: continue
            if kind=='echo':
                fr=(i/FPS-t0)*FPS
                for j,(off,aa) in enumerate([(160,0.18),(80,0.40)]):
                    if fr>=2*(2-j): blit(out,k,cx,cy+off,s=an['s'],a=an['a']*aa,maxw=mw)
            blit(out,k,cx,cy+an['dy'],s=an['s'],a=an['a'],maxw=mw)
    else:
        out=logo(i-NB)
    out=whip(out,i)
    o8=(np.clip(out,0,1)*255+0.5).astype(np.uint8)
    if enc: enc.stdin.write(o8.tobytes())
    if i in only: cv2.imwrite(f'chk_{i}.jpg',cv2.cvtColor(o8,cv2.COLOR_RGB2BGR))
    if only and i>=max(only) and i>=NB-1: break
    if only and i>=max(only) and max(only)<NB: break
if enc: enc.stdin.close(); enc.wait()
dec.kill(); print('ok')
