import subprocess, json, os, sys
from PIL import Image, ImageDraw
TM=("zscale=tin=arib-std-b67:min=bt2020nc:pin=bt2020:rin=tv:t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,"
    "tonemap=tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p")
B='/home/user/agencia/brutos/'
clips=[B+'2026-12-19_story-autoestima/'+f for f in sorted(os.listdir(B+'2026-12-19_story-autoestima'))]+[B+'2026-12-10_7coisas/'+f for f in sorted(os.listdir(B+'2026-12-10_7coisas'))]
rows=[]
for c in clips:
    pr=json.loads(subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height,r_frame_rate,color_transfer:format=duration','-of','json',c],capture_output=True,text=True).stdout)
    d=float(pr['format']['duration']); st=pr['streams'][0]; hlg=st.get('color_transfer')=='arib-std-b67'
    ts=[d*(i+0.5)/6 for i in range(6)]; ims=[]
    for t in ts:
        vf=(TM+',' if hlg else '')+'scale=160:284:force_original_aspect_ratio=decrease,pad=160:284:(ow-iw)/2:(oh-ih)/2'
        raw=subprocess.run(['ffmpeg','-v','error','-ss',f'{t:.2f}','-i',c,'-frames:v','1','-vf',vf,'-f','image2pipe','-vcodec','png','-'],capture_output=True).stdout
        open('t.png','wb').write(raw); ims.append(Image.open('t.png').convert('RGB'))
    rows.append((os.path.basename(c),f"{st['width']}x{st['height']} {st['r_frame_rate']} {d:.1f}s {'HLG' if hlg else ''}",ts,ims))
W=160*6+150; sh=Image.new('RGB',(W,300*len(rows)),(25,25,25)); dr=ImageDraw.Draw(sh)
for i,(n,info,ts,ims) in enumerate(rows):
    dr.text((4,300*i+10),n,fill=(255,255,255)); dr.text((4,300*i+30),info.replace(' ','\n'),fill=(200,200,200))
    for k,im in enumerate(ims): sh.paste(im,(150+160*k,300*i+2)); dr.text((150+160*k+4,300*i+288),f'{ts[k]:.1f}s',fill=(255,255,0))
sh.save('inv.jpg',quality=80); print(sh.size)
