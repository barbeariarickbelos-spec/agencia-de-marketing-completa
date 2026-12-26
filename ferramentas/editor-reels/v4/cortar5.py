# Reel 1 v5 (imagem nítida e exposição igual entre tomadas). Base v4: igual ao v3, mas o recorte SEGUE O ROSTO (detectado quadro a quadro, suavizado):
# rosto sempre no centro na horizontal e com folga em cima em todo zoom e transição. + gancho (H) de 3 s no começo.
import subprocess, sys, json, numpy as np
B='/home/user/agencia/brutos/reel1'; S='/tmp/claude-0/s/335895220426/scratchpad'; O=S+'/v5'
TM="zscale=tin=arib-std-b67:min=bt2020nc:pin=bt2020:rin=tv:t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p"
SP=1.1; TY=600   # TY = altura do centro do rosto na tela (px) quando dá pra posicionar
START=[0.0,2.061,3.152,7.97,10.455,15.667,18.697,22.333,27.333,29.667,32.061,34.515,39.788,46.303,47.697,50.0,52.394,55.788]
W=1.10; M=1.22; C=1.36
# n, arquivo, ini, fim, planos [(tempo final da troca, zoom)], whip_entrada, whip_saida
SEG=[('01','IMG_3008',2.70,4.95,[(0,M)],1,0),
('02','IMG_3008',5.25,6.45,[(0,C)],0,1),
('03','IMG_3011',0.65,5.95,[(0,W),(4.66,1.36)],1,0),
('04','IMG_3015',1.70,4.45,[(0,1.16)],0,0),
('05','IMG_3015',4.95,10.70,[(0,W),(12.15,1.36)],0,1),
('06','IMG_3016',1.18,4.50,[(0,W),(16.90,1.34)],1,0),
('07','IMG_3017',1.05,5.05,[(0,1.34),(20.36,W)],0,1),
('08','IMG_3018',0.75,6.25,[(0,M),(24.58,1.36)],1,0),
('09','IMG_3019',1.40,3.95,[(0,1.12)],0,0),
('10','IMG_3019',4.45,7.10,[(0,1.26)],0,1),
('11','IMG_3020',0.70,3.40,[(0,W),(32.78,1.34)],1,0),
('12','IMG_3021',1.30,7.10,[(0,M),(37.78,1.36)],0,1),
('13','IMG_3022',0.93,8.10,[(0,W),(42.15,1.36),(44.10,M)],1,0),
('14','IMG_3023',0.85,2.40,[(0,1.30)],0,1),
('15','IMG_3023',2.80,5.35,[(0,M)],1,0),
('16','IMG_3025',1.80,4.433,[(0,1.18)],0,1),
('17','IMG_3026',8.10,11.85,[(0,1.32),(53.76,1.18)],1,0),
('18','IMG_3026',12.05,15.98,[(0,1.36),(57.48,1.20)],0,0)]
# gancho: "faturamento três vezes maior" (IMG_3020), plano fechado e corte seco mais perto no "três"
HOOK=('H','IMG_3020',0.82,0.82+99/30,'local',[(0,1.22),(0.691,1.38)],0,1)
FACES=json.load(open(S+'/v4/faces.json'))
HW=0.17
FACE={'H':106.4,'01':122.3,'02':123.0,'03':126.4,'04':106.2,'05':106.1,'06':129.1,'07':132.9,'08':131.2,'09':131.0,'10':134.3,
 '11':107.3,'12':110.3,'13':105.7,'14':108.9,'15':109.6,'16':116.8,'17':118.5,'18':118.6}
import math
def lut(n):
    K=math.log(120/255)/math.log(FACE[n]/255); K=1+0.85*(K-1)
    return f"lutyuv=y='clip(16+219*pow(max(0\\,(val-16)/219)\\,{K:.4f})\\,16\\,235)'"
def smooth(v,sig=3.0):
    v=np.asarray(v,float); k=np.arange(-9,10); g=np.exp(-k**2/(2*sig**2)); g/=g.sum()
    p=np.pad(v,9,mode='edge'); return np.convolve(p,g,'valid')
def pl(pts):  # interpolação linear por partes, sem aninhar
    terms=[f"lt(t\\,{pts[0][0]:.3f})*{pts[0][1]:.1f}"]
    for (t0,v0),(t1,v1) in zip(pts,pts[1:]):
        terms.append(f"gte(t\\,{t0:.3f})*lt(t\\,{t1:.3f})*({v0:.1f}+{(v1-v0)/(t1-t0):.2f}*(t-{t0:.3f}))")
    terms.append(f"gte(t\\,{pts[-1][0]:.3f})*{pts[-1][1]:.1f}")
    return '+'.join(terms)
def track(n,a):
    r=FACES[n]; off=(a if n=='H' else 0.0)
    t=np.array([x[0] for x in r])-off; cx=np.array([(x[2]+x[4])/2 for x in r]); cy=np.array([(x[3]+x[5])/2 for x in r])
    cx=smooth(cx); cy=smooth(cy); keep=slice(None,None,2)  # chave a cada 0,2 s
    return list(zip(t[keep],cx[keep])), list(zip(t[keep],cy[keep]))
only=sys.argv[1:]
jobs=[HOOK]+[(n,f,a,b,'final',sh,wi,wo) for n,f,a,b,sh,wi,wo in SEG]
for n,f,a,b,mode,shots,win,wout in jobs:
    if only and n not in only: continue
    D=b-a; nf=round(D*30); D=nf/30
    if mode=='final':
        s0=START[[x[0] for x in SEG].index(n)]; loc=[(0 if k==0 else (tt-s0)*SP, z) for k,(tt,z) in enumerate(shots)]
    else: loc=[(tt*SP,z) for tt,z in shots]
    Zb=str(loc[-1][1])
    for k in range(len(loc)-2,-1,-1): Zb=f"if(lt(t\\,{loc[k+1][0]:.3f})\\,{loc[k][1]}\\,{Zb})"
    push=f"(1+0.05*t/{D:.3f})"
    wi=f"(1+0.45*pow(max(0\\,1-t/{HW})\\,2))" if win else "1"
    wo=f"(1+0.45*pow(max(0\\,(t-{D-HW:.3f})/{HW})\\,2))" if wout else "1"
    Z=f"({Zb}*{push}*{wi}*{wo})"
    px,py=track(n,a)
    # (o crop não atualiza iw/ih quando o zoom muda por quadro: usar o próprio zoom Z(t))
    X=f"max(0\\,min(1080*{Z}-1080\\,({pl(px)})*{Z}-540))"
    Y=f"max(0\\,min(1920*{Z}-1920\\,({pl(py)})*{Z}-{TY}))"
    vf=(f"{TM},scale=w='trunc(1080*{Z}/2)*2':h='trunc(1920*{Z}/2)*2':eval=frame:flags=lanczos,"
        f"crop=1080:1920:'{X}':'{Y}',{lut(n)},unsharp=5:5:{min(1.0,0.55+0.9*(max(z for _,z in loc)-1)):.2f}:5:5:0,fps=30,setsar=1,format=yuv420p")
    en=[]
    if win: en.append(f"lt(t\\,{HW*0.8:.3f})")
    if wout: en.append(f"gt(t\\,{D-HW*0.8:.3f})")
    if en: vf+=f",gblur=sigma=14:steps=2:enable='{'+'.join(en)}'"
    subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-ss',str(a),'-i',f'{B}/{f}.MOV','-frames:v',str(nf),'-vf',vf,'-an',
        '-c:v','libx264','-preset','fast','-crf','14','-r','30',f'{O}/{n}.mp4'],check=True)
    print(n,nf,flush=True)
