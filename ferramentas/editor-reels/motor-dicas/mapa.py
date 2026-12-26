# Folha de um clipe: 1 quadro a cada 0,5 s (para achar trechos sem criança, preço ou celular)
import subprocess, json, sys, os
from PIL import Image, ImageDraw
BR = '/home/user/agencia/brutos/'
TM = ("zscale=tin=arib-std-b67:min=bt2020nc:pin=bt2020:rin=tv:t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,"
      "tonemap=tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p")
def arq(c):
    for d in ('2026-12-19_story-autoestima', '2026-12-10_7coisas'):
        for f in os.listdir(BR + d):
            if f.upper().startswith('IMG_' + c): return BR + d + '/' + f
for c in sys.argv[1:]:
    f = arq(c)
    j = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=color_transfer:format=duration', '-of', 'json', f], capture_output=True, text=True).stdout)
    hlg = j['streams'][0].get('color_transfer') == 'arib-std-b67'; d = float(j['format']['duration'])
    ts = [round(0.1 + 0.5 * k, 2) for k in range(int((d - 0.1) / 0.5) + 1)]
    W, H = 240, 427; sh = Image.new('RGB', (W * len(ts), H + 20), (20, 20, 20)); dr = ImageDraw.Draw(sh)
    for i, t in enumerate(ts):
        vf = (TM + ',' if hlg else '') + f'scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}'
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(t), '-i', f, '-frames:v', '1', '-vf', vf, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
        if len(raw) == W * H * 3: sh.paste(Image.frombytes('RGB', (W, H), raw), (i * W, 0))
        dr.text((i * W + 4, H + 4), f'{c} {t}s', fill=(255, 255, 0))
    sh.save(f'mapa_{c}.jpg', quality=85); print(c, round(d, 2), len(ts))
