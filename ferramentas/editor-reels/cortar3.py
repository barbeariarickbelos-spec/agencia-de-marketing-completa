# Reel 1 v3: cortes com planos alternados (aberto/fechado), troca de plano no meio das frases longas
# e transição de zoom com desfoque (whip) na saída/entrada. Mesmos tempos do v2 (o áudio continua sincronizado).
import subprocess, sys
B='/home/user/agencia/brutos/reel1'; O='/tmp/claude-0/s/335895220426/scratchpad/v3'
TM="zscale=tin=arib-std-b67:min=bt2020nc:pin=bt2020:rin=tv:t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p"
SP=1.1  # aceleração aplicada depois; os tempos de troca abaixo estão no tempo FINAL e são convertidos
START=[0.0,2.061,3.152,7.97,10.455,15.667,18.697,22.333,27.333,29.667,32.061,34.515,39.788,46.303,47.697,50.0,52.394,55.788]
W=(1.00,0.50); M=(1.18,0.22); C=(1.45,0.20)
# n, arquivo, ini, fim, planos [(tempo final da troca, (zoom, altura))], whip_entrada, whip_saida
SEG=[('01','IMG_3008',2.70,4.95,[(0,M)],0,0),
('02','IMG_3008',5.25,6.45,[(0,C)],0,1),
('03','IMG_3011',0.65,5.95,[(0,W),(4.66,(1.42,0.20))],1,0),
('04','IMG_3015',1.70,4.45,[(0,(1.10,0.12))],0,0),
('05','IMG_3015',4.95,10.70,[(0,W),(12.15,(1.40,0.18))],0,1),
('06','IMG_3016',1.18,4.50,[(0,W),(16.90,(1.36,0.14))],1,0),
('07','IMG_3017',1.05,5.05,[(0,(1.36,0.18)),(20.36,W)],0,1),
('08','IMG_3018',0.75,6.25,[(0,M),(24.58,(1.42,0.18))],1,0),
('09','IMG_3019',1.40,3.95,[(0,(1.06,0.12))],0,0),
('10','IMG_3019',4.45,7.10,[(0,(1.22,0.06))],0,1),
('11','IMG_3020',0.70,3.40,[(0,W),(32.78,(1.38,0.18))],1,0),
('12','IMG_3021',1.30,7.10,[(0,M),(37.78,(1.42,0.18))],0,1),
('13','IMG_3022',0.93,8.10,[(0,W),(42.15,(1.40,0.18)),(44.10,M)],1,0),
('14','IMG_3023',0.85,2.40,[(0,(1.30,0.10))],0,1),
('15','IMG_3023',2.80,5.35,[(0,M)],1,0),
('16','IMG_3025',1.80,4.433,[(0,(1.00,0.0))],0,1),
('17','IMG_3026',8.10,11.85,[(0,(1.10,0.10)),(53.76,(1.32,0.06))],1,0),
('18','IMG_3026',12.05,15.98,[(0,(1.00,0.30)),(57.48,(1.30,0.06))],0,0)]
HW=0.17  # duração da meia-transição (tempo de origem)
only=sys.argv[1:]
for i,(n,f,a,b,shots,win,wout) in enumerate(SEG):
    if only and n not in only: continue
    D=b-a; nf=round(D*30); D=nf/30; s0=START[i]
    # tempo local (origem) de cada troca de plano
    loc=[(0 if k==0 else (tt-s0)*SP, zz) for k,(tt,zz) in enumerate(shots)]
    def pw(idx):  # expressão por partes
        e=str(loc[-1][1][idx])
        for (t0,zz) in reversed(loc[:-1]):
            nxt=loc[loc.index((t0,zz))+1][0]; e=f"if(lt(t\\,{nxt:.3f})\\,{zz[idx]}\\,{e})"
        return e
    Zb=pw(0); Y=pw(1)
    push=f"(1+0.05*t/{D:.3f})"
    wi=f"(1+0.45*pow(max(0\\,1-t/{HW})\\,2))" if win else "1"
    wo=f"(1+0.45*pow(max(0\\,(t-{D-HW:.3f})/{HW})\\,2))" if wout else "1"
    Z=f"({Zb}*{push}*{wi}*{wo})"
    vf=(f"{TM},scale=w='trunc(1080*{Z}/2)*2':h='trunc(1920*{Z}/2)*2':eval=frame:flags=bicubic,"
        f"crop=1080:1920:(iw-1080)/2:'(ih-1920)*({Y})',fps=30,setsar=1,format=yuv420p")
    en=[]
    if win: en.append(f"lt(t\\,{HW*0.8:.3f})")
    if wout: en.append(f"gt(t\\,{D-HW*0.8:.3f})")
    if en: vf+=f",gblur=sigma=14:steps=2:enable='{'+'.join(en)}'"
    subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-ss',str(a),'-i',f'{B}/{f}.MOV','-frames:v',str(nf),'-vf',vf,'-an',
        '-c:v','libx264','-preset','fast','-crf','15','-r','30',f'{O}/{n}.mp4'],check=True)
    print(n,nf,flush=True)
