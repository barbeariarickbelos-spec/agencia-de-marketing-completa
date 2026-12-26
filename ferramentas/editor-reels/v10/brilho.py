# Brilho do quadro inteiro (luma média) por tomada, já com o filtro v10 aplicado.
import numpy as np, subprocess
L=np.load('luts10.npy'); W,H=270,480
B=[0,90,152,185,329,404,560,651,760,910,980,1052,1125,1285,1479,1521,1590,1662,1764,1871]
dec=subprocess.Popen(['ffmpeg','-v','error','-i','../v8/base8.mp4','-vf',f'scale={W}:{H}','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
Y=[]
for i in range(1871):
    f=np.frombuffer(dec.stdout.read(W*H*3),np.uint8).reshape(H,W,3)
    g=np.stack([L[i,c][f[...,c]] for c in range(3)],-1).astype(np.float32)
    y=0.299*g[...,0]+0.587*g[...,1]+0.114*g[...,2]
    Y.append([y.mean(), y[:H//2].mean()])   # quadro inteiro e metade de cima (fundo + rosto)
Y=np.array(Y); np.save('brilho10.npy',Y)
for k in range(19):
    s,e=B[k]+4,B[k+1]-4; print(k, B[k], 'quadro %.1f  metade de cima %.1f'%(np.median(Y[s:e,0]),np.median(Y[s:e,1])))
