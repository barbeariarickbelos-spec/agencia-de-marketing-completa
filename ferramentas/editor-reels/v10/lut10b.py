# v10: UM filtro igual no vídeo todo. Curva suave por canal (PCHIP monótona) por tomada: preto (0) -> camiseta -> pele do rosto -> branco (255),
# levando camiseta e rosto aos valores da tomada de referência (07, "QUE SABE O", como ficou na v8). Tomada 16 (ele levanta): quadro a quadro.
import numpy as np, cv2
def pchip(xs,ys,x):
    xs=np.asarray(xs,float); ys=np.asarray(ys,float); h=np.diff(xs); d=np.diff(ys)/h; n=len(xs); m=np.zeros(n)
    m[0]=d[0]; m[-1]=d[-1]
    for i in range(1,n-1):
        if d[i-1]*d[i]>0: w1=2*h[i]+h[i-1]; w2=h[i]+2*h[i-1]; m[i]=(w1+w2)/(w1/d[i-1]+w2/d[i])
    i=np.clip(np.searchsorted(xs,x)-1,0,n-2); t=(x-xs[i])/h[i]
    h00=2*t**3-3*t**2+1; h10=t**3-2*t**2+t; h01=-2*t**3+3*t**2; h11=t**3-t**2
    return h00*ys[i]+h10*h[i]*m[i]+h01*ys[i+1]+h11*h[i]*m[i+1]
A=np.load('base2.npy'); N=1871
B=[0,90,152,185,329,404,560,651,760,910,980,1052,1125,1285,1479,1521,1590,1662,1764,1871]
G=np.load('../v8/gamma.npy'); face=A[:,1:4].copy(); cl=A[:,4:7].copy()
med=lambda X,s,e:np.nanmedian(X[s+4:e-4],0)
g=G[675]; ref=lambda v:255*np.power(v/255,g)
tf=ref(med(face,651,760)); tc=ref(med(cl,651,760))
def curve(fs,cs):
    out=[]
    for c in range(3):
        xs=[0,cs[c],fs[c],255]; ys=[0,tc[c],tf[c],255]
        l=pchip(xs,ys,np.arange(256.)); l=np.maximum.accumulate(l); out.append(np.clip(l+0.5,0,255).astype(np.uint8))
    return np.stack(out)
def fill(X,s,e):
    Y=X[s:e].copy()
    for c in range(3):
        y=Y[:,c]; ok=~np.isnan(y); idx=np.arange(len(y)); y[~ok]=np.interp(idx[~ok],idx[ok],y[ok]); Y[:,c]=y
    return Y
L=np.zeros((N,3,256),np.uint8)
for k in range(len(B)-1):
    s,e=B[k],B[k+1]
    if k==16:
        F=fill(face,s,e); F=np.stack([cv2.GaussianBlur(F[:,c].reshape(-1,1).astype(np.float32),(1,0),sigmaX=0.1,sigmaY=5,borderType=cv2.BORDER_REPLICATE).ravel() for c in range(3)],1)
        C=med(cl,s,e)
        for j in range(e-s): L[s+j]=curve(F[j],C)
    else: L[s:e]=curve(med(face,s,e),med(cl,s,e))
np.save('luts10.npy',L)
def ap(X):
    Y=np.full_like(X,np.nan)
    for i in range(N):
        for c in range(3):
            if not np.isnan(X[i,c]): Y[i,c]=np.interp(X[i,c],np.arange(256),L[i,c])
    return Y
Fy=ap(face); Cy=ap(cl); lum=lambda X:0.299*X[:,0]+0.587*X[:,1]+0.114*X[:,2]
print('alvo rosto',tf.round(0),'luma %.0f'%lum(tf[None])[0],' camiseta',tc.round(0))
for k in range(len(B)-1):
    s,e=B[k]+4,B[k+1]-4; y=lum(Fy[s:e]); print(f'{k:2d} rosto luma med {np.nanmedian(y):5.1f} p5 {np.nanpercentile(y,5):5.1f} p95 {np.nanpercentile(y,95):5.1f} | RGB {np.nanmedian(Fy[s:e],0).round(0)} | camiseta {np.nanmedian(Cy[s:e],0).round(0)}')
print('255 vira', L[:,:,255].min(0), ' 200 vira (min/max)', L[:,:,200].min(0), L[:,:,200].max(0))
