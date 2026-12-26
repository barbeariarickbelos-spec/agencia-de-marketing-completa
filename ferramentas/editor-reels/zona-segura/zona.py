# Zona segura do Instagram (medida no print do Henrique, iPhone, Reel publicado em 09/12/2026).
# Coordenadas no vídeo 1080x1920. Uso: python3 zona.py  -> gera zona_reels.png e zona_story.png (camadas transparentes)
#      python3 zona.py VIDEO.mp4 t1 t2 ... saida.jpg  -> folha de quadros com a zona marcada (conferir antes de entregar)
import sys, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont
W,H=1080,1920
REELS=[(0,0,W,250,'TOPO DO APP (Reels / Amigos)'),(0,1480,W,H,'NOME, LEGENDA E REPOSTS'),(900,1060,W,1480,'BOTÕES'),
       (0,250,60,1480,''),(1020,250,W,1060,'')]   # laterais: o iPhone corta ~44 px de cada lado
STORY=[(0,0,W,250,'BARRA E NOME DO STORY'),(0,1660,W,H,'CAIXA DE MENSAGEM'),(0,250,60,1660,''),(1020,250,W,1660,'')]
def camada(z):
    im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
    try: f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',34)
    except: f=None
    for x1,y1,x2,y2,t in z:
        d.rectangle([x1,y1,x2-1,y2-1],fill=(237,41,54,110))
        if t: d.text((x1+20 if x2-x1>300 else x1+8,(y1+y2)//2-18),t,fill=(255,255,255,230),font=f)
    return im
if len(sys.argv)==1:
    camada(REELS).save('zona_reels.png'); camada(STORY).save('zona_story.png'); print('ok')
else:
    v=sys.argv[1]; ts=sys.argv[2:-1]; out=sys.argv[-1]; c=camada(REELS); tiles=[]
    for t in ts:
        raw=subprocess.run(['ffmpeg','-v','error','-ss',t,'-i',v,'-frames:v','1','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-'],capture_output=True).stdout
        im=Image.frombytes('RGB',(W,H),raw).convert('RGBA'); im.alpha_composite(c); tiles.append(im.convert('RGB').resize((360,640)))
    s=Image.new('RGB',(360*len(tiles),640)); [s.paste(t,(360*i,0)) for i,t in enumerate(tiles)]; s.save(out,quality=88); print(out)
