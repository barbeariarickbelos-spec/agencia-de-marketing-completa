#!/bin/bash
# HEVC 2 passadas até ~7 MB + folha de quadros
set -e
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 master.mp4)
BR=$(python3 -c "print(min(2600, int((7.0e6*8/$D/1000-160)*0.93)))")
for p in 1 2; do ffmpeg -nostdin -y -v error -i master.mp4 -i mix.wav -map 0:v -map 1:a -c:v libx265 -b:v ${BR}k -preset medium -tag:v hvc1 -pix_fmt yuv420p -x265-params "pass=$p:stats=x265.log:keyint=60:min-keyint=60:no-scenecut=1:log-level=error" -c:a aac -b:a 160k -movflags +faststart $( [ $p = 1 ] && echo "-an -f null /dev/null" || echo final.mp4 ); done
python3 - <<'PY'
import json, subprocess
from PIL import Image, ImageDraw
J=json.load(open('tempos.json')); I=J['ini']
ts=[0.0]+[(I[i]+I[i+1])/2/30 for i in range(len(I)-1)]; lab=['capa']+J['ids']; ims=[]
for k,t in enumerate(ts):
    subprocess.run(['ffmpeg','-nostdin','-y','-v','error','-ss',f'{t:.3f}','-i','final.mp4','-frames:v','1',f'qf_{k}.png'])
    ims.append(Image.open(f'qf_{k}.png').convert('RGB').resize((270,480)))
Wc=5; Hc=(len(ims)+Wc-1)//Wc; sh=Image.new('RGB',(270*Wc,500*Hc),(20,20,20)); d=ImageDraw.Draw(sh)
for k,im in enumerate(ims):
    x,y=(k%Wc)*270,(k//Wc)*500; sh.paste(im,(x,y)); d.text((x+6,y+484),f'{lab[k]} {ts[k]:.2f}s',fill=(255,255,255))
sh.save('quadros.jpg',quality=85)
PY
ffprobe -v error -show_entries format=duration,size -of compact final.mp4
ffmpeg -nostdin -i final.mp4 -af ebur128 -f null - 2>&1 | grep "I:" | tail -1
