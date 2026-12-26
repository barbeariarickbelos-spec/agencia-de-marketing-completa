# Confere o enquadramento: detecta o rosto no vídeo cortado e mede o quanto ele fica fora do centro / perto do topo.
import sys, subprocess, numpy as np, json
from PIL import Image, ImageDraw
sys.argv=[sys.argv[0]]+sys.argv[1:]
exec(open('/tmp/claude-0/s/335895220426/scratchpad/v4/facedet.py').read().split('SEG=json.load')[0])
names=sys.argv[1:]; tiles=[]; rep={}
for n in names:
    p=subprocess.run(['ffmpeg','-nostdin','-v','error','-i',f'{n}.mp4','-vf','fps=5,scale=540:960','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout
    fr=np.frombuffer(p,np.uint8).reshape(-1,960,540,3); dev=[]; tops=[]
    for k,F in enumerate(fr):
        best=None
        for y0 in (0,185,370,555):
            for s,x1,y1,x2,y2 in detect(Image.fromarray(F[y0:y0+405])):
                if best is None or s>best[0]: best=(s,x1*2,(y1+y0)*2,x2*2,(y2+y0)*2)
        if best: dev.append((best[1]+best[3])/2-540); tops.append(best[2])
        if k%3==0:
            im=Image.fromarray(F).resize((180,320)); d=ImageDraw.Draw(im)
            d.line([(90,0),(90,320)],fill=(0,255,0)); d.line([(0,1000/6),(180,1000/6)],fill=(255,255,0))
            if best: d.rectangle([v/6 for v in best[1:]],outline=(255,0,0))
            d.text((3,3),f'{n} {k/5:.1f}',fill=(255,255,255)); tiles.append(im)
    rep[n]=(len(fr),len(dev),round(float(np.max(np.abs(dev))) if dev else -1),round(float(np.mean(np.abs(dev)))) if dev else -1,round(float(min(tops))) if tops else -1)
    print(n,'quadros',rep[n][0],'rosto',rep[n][1],'desvio max',rep[n][2],'medio',rep[n][3],'topo do rosto min',rep[n][4],flush=True)
cols=12; rows=(len(tiles)+cols-1)//cols; sh=Image.new('RGB',(180*cols,320*rows))
for i,t in enumerate(tiles): sh.paste(t,((i%cols)*180,(i//cols)*320))
sh.save('verif_'+'_'.join(names[:3])+'.jpg',quality=80)
