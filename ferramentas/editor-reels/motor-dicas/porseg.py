# Folha de conferência: 1 quadro a cada 0,5 s do vídeo final (criança, preço, celular, texto no rosto).
import subprocess, sys
from PIL import Image, ImageDraw
v, out = sys.argv[1], sys.argv[2]
d = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', v], capture_output=True, text=True).stdout)
ts = [round(0.25 + 0.5 * k, 2) for k in range(int(d / 0.5))]
W, H = 216, 384; cols = 11; rows = (len(ts) + cols - 1) // cols
sh = Image.new('RGB', (W * cols, (H + 18) * rows), (20, 20, 20)); dr = ImageDraw.Draw(sh)
for i, t in enumerate(ts):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(t), '-i', v, '-frames:v', '1', '-vf', f'scale={W}:{H}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    im = Image.frombytes('RGB', (W, H), raw); x, y = (i % cols) * W, (i // cols) * (H + 18)
    sh.paste(im, (x, y)); dr.text((x + 4, y + H + 3), f'{t:.2f}s', fill=(255, 255, 0))
sh.save(out, quality=88); print(out, len(ts))
