# Mede o rosto (UltraFace) em cada pedaço do corte, no quadro inteiro 1080x1920 (sem zoom).
import subprocess, json, re, ast, numpy as np, sys
sys.argv=['x']; src=open('/home/user/agencia/ferramentas/editor-reels/v4/facedet.py').read()
exec(src[:src.index("SEG=json.load")])
B='/home/user/agencia/brutos/2026-12-15_barbeiro-bom/'
P=ast.literal_eval(re.sub(r"#[^\n]*", "", re.search(r"P = (\[.*?\n\])", open("corte.py").read(), re.S).group(1)))
w,h=540,960; out=[]
for i,(f,a,b,z) in enumerate(P):
    p=subprocess.run(['ffmpeg','-nostdin','-v','error','-ss',str(a),'-t',f'{b-a:.3f}','-i',f'{B}IMG_{f}.MOV','-vf',f'scale=1080:1920,{TM},fps=4,scale={w}:{h}',
        '-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True,check=True).stdout
    fr=np.frombuffer(p,np.uint8).reshape(-1,h,w,3); res=[]
    for F in fr:
        best=None
        for y0 in (0,185,370,555):
            for s,x1,y1,x2,y2 in detect(Image.fromarray(F[y0:y0+405])):
                if best is None or s>best[0]: best=(s,x1*2,(y1+y0)*2,x2*2,(y2+y0)*2)
        if best: res.append(best[1:])
    r=np.median(np.array(res),0); out.append([f,a,b,z]+[round(float(v)) for v in r])
    print(i,f,a,'z',z,'face x%.0f-%.0f y%.0f-%.0f cy %.0f'%(r[0],r[2],r[1],r[3],(r[1]+r[3])/2),flush=True)
json.dump(out,open('rostos.json','w'))
