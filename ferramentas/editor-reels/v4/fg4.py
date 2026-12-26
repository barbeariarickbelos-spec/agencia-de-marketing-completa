# Filtro final do Reel 1 v4: zoom-punch + tremida nos destaques, ancorado na altura do rosto (31% da tela),
# usando o próprio zoom Z(t) no crop (o crop não atualiza iw/ih quando o tamanho muda por quadro).
HD=3.0
E=[(0.69,0.12)]+[(e+HD,0.09) for e in [2.30,7.0,9.86,16.96,21.66,23.62,28.30,32.82,38.52,46.36,57.0]]
Z='(1.03+'+'+'.join(f'{a}*exp(-(t-{e:.2f})*7)*gte(t,{e:.2f})' for e,a in E)+')'
SX='+'.join(f'12*exp(-(t-{e:.2f})*10)*gte(t,{e:.2f})*sin((t-{e:.2f})*75)' for e,_ in E)
SY='+'.join(f'9*exp(-(t-{e:.2f})*10)*gte(t,{e:.2f})*cos((t-{e:.2f})*63)' for e,_ in E)
fg=(f"[0:v]scale=w='trunc(1080*{Z}/2)*2':h='trunc(1920*{Z}/2)*2':eval=frame:flags=bicubic,"
    f"crop=1080:1920:x='(1080*{Z}-1080)/2+{SX}':y='(1920*{Z}-1920)*0.31+{SY}',"
    "eq=contrast=1.06:saturation=1.10:gamma=0.98,vignette=PI/5,setsar=1[b];[b][1:v]overlay=0:0:format=auto,format=yuv420p[v];[2:a]apad[a]")
open('final4.fg','w').write(fg); print(len(fg))
