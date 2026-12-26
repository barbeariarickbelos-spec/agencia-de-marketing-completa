import numpy as np,sys
B=[0,90,152,185,329,404,560,651,760,910,980,1052,1125,1284,1479,1521,1590,1662,1764,1871]
nm=['H']+[f'{i:02d}' for i in range(1,19)]
def luma(c): return 0.299*c[:,0]+0.587*c[:,1]+0.114*c[:,2]
for f in sys.argv[1:]:
    A=np.load(f); fr=A[:,0].astype(int); face=A[:,1:4]; cl=A[:,4:7]
    print('==',f)
    for k in range(len(B)-1):
        m=(fr>=B[k]+3)&(fr<B[k+1]-3)
        fl=luma(face[m]); cll=luma(cl[m])
        print(f"{nm[k]} {B[k]:4d}-{B[k+1]:4d} rosto Y med {np.nanmedian(fl):6.1f} (min {np.nanmin(fl):5.1f} max {np.nanmax(fl):5.1f})  RGB {np.round(np.nanmedian(face[m],0)).astype(int)}  roupa Y {np.nanmedian(cll):5.1f} RGB {np.round(np.nanmedian(cl[m],0)).astype(int)}")
