# Corta os segmentos do Reel 1 v2 com enquadramento, zoom contínuo, "punch" na entrada e flash nas viradas.
import subprocess, json, wave, sys
B='/home/user/agencia/brutos/reel1'; O='/tmp/claude-0/s/335895220426/scratchpad/v2'
TM="zscale=tin=arib-std-b67:min=bt2020nc:pin=bt2020:rin=tv:t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p"
# n, arquivo, inicio, fim, enquadramento (zoom base), altura do recorte (0=topo,1=base), flash na entrada
SEG=[('01','IMG_3008',2.70,4.95,1.20,0.22,0),('02','IMG_3008',5.25,6.45,1.45,0.20,0),
('03','IMG_3011',0.65,5.95,1.00,0.5,0),('04','IMG_3015',1.70,4.45,1.10,0.12,1),('05','IMG_3015',4.95,10.70,1.00,0.5,0),
('06','IMG_3016',1.18,4.50,1.36,0.14,0),('07','IMG_3017',1.05,5.05,1.18,0.22,0),('08','IMG_3018',0.75,6.25,1.00,0.5,1),
('09','IMG_3019',1.40,3.95,1.06,0.12,0),('10','IMG_3019',4.45,7.10,1.20,0.06,0),('11','IMG_3020',0.70,3.40,1.18,0.22,0),
('12','IMG_3021',1.30,7.10,1.00,0.5,1),('13','IMG_3022',0.93,8.10,1.18,0.22,0),('14','IMG_3023',0.85,2.40,1.30,0.10,0),
('15','IMG_3023',2.80,5.35,1.18,0.22,0),('16','IMG_3025',1.80,4.433,1.00,0.0,1),('17','IMG_3026',8.10,11.85,1.12,0.25,0),('18','IMG_3026',12.05,15.98,1.00,0.5,0)]
only=sys.argv[1:] 
info=[]
for n,f,a,b,z,yf,fl in SEG:
    if only and n not in only: continue
    D=b-a; nf=round(D*30); D=nf/30
    # zoom: base z, push-in +6% ao longo do trecho, punch de entrada (+10% caindo em 0,2 s)
    Z=f"({z}*(1+0.06*t/{D:.3f})*(1+0.10*pow(max(0\\,1-t/0.22)\\,2)))"
    vf=(f"{TM},scale=w='trunc(1080*{Z}/2)*2':h='trunc(1920*{Z}/2)*2':eval=frame:flags=bicubic,"
        f"crop=1080:1920:(iw-1080)/2:(ih-1920)*{yf},fps=30,setsar=1,format=yuv420p")
    if fl: vf+=",fade=t=in:st=0:d=0.18:color=white"
    subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-ss',str(a),'-i',f'{B}/{f}.MOV','-frames:v',str(nf),'-vf',vf,'-an',
        '-c:v','libx264','-preset','fast','-crf','15','-r','30',f'{O}/{n}.mp4'],check=True)
    subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-ss',str(a),'-i',f'{B}/{f}.MOV','-t',f'{D:.6f}','-vn','-ac','1','-ar','48000',
        '-af',f'apad,atrim=0:{D:.6f},afade=t=in:d=0.015,afade=t=out:st={D-0.025:.4f}:d=0.025',f'{O}/{n}.wav'],check=True)
    w=wave.open(f'{O}/{n}.wav'); info.append((n,nf,D,w.getnframes()/48000,fl))
    print(n,nf,round(D,3),round(w.getnframes()/48000,4),flush=True)
json.dump(info,open(f'{O}/info.json','w')) if not only else None
