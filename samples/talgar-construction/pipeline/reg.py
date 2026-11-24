import sys;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from common import *
import cv2
A=np.load(P+'a.npy',mmap_mode='r');B=np.load(P+'b.npy',mmap_mode='r');H,W=A.shape[:2]
S=512;st=256;win=cv2.createHanningWindow((S,S),cv2.CV_32F)
def prep(x):
    g=cv2.cvtColor(np.ascontiguousarray(x),cv2.COLOR_RGB2GRAY).astype(np.float32);return cv2.Laplacian(cv2.GaussianBlur(g,(0,0),1.5),cv2.CV_32F)
res=[]
for r in range(0,H-S+1,st):
  for c in range(0,W-S+1,st):
    (dx,dy),resp=cv2.phaseCorrelate(prep(A[r:r+S,c:c+S]),prep(B[r:r+S,c:c+S]),win);res.append((r+S/2,c+S/2,dx,dy,resp))
R=np.array(res);g=R[(R[:,4]>0.12)&(abs(R[:,2])<40)&(abs(R[:,3])<40)]
print(len(R),len(g),np.percentile(np.hypot(g[:,2],g[:,3]),[10,50,90]).round(1),np.median(g[:,2]),np.median(g[:,3]))
gy=np.arange(0,H,128);gx=np.arange(0,W,128);FX=np.zeros((len(gy),len(gx)),np.float32);FY=FX.copy()
for i,y in enumerate(gy):
  for j,x in enumerate(gx):
    d2=(g[:,0]-y)**2+(g[:,1]-x)**2;idx=np.argsort(d2)[:15];mx=np.median(g[idx,2]);my=np.median(g[idx,3])
    ok=(abs(g[:,2]-mx)<6)&(abs(g[:,3]-my)<6)&(d2<3000**2);w=np.exp(-d2/(2*1200**2))*g[:,4]
    if ok.sum()<3: FX[i,j]=mx;FY[i,j]=my
    else: FX[i,j]=np.sum(w[ok]*g[ok,2])/np.sum(w[ok]);FY[i,j]=np.sum(w[ok]*g[ok,3])/np.sum(w[ok])
np.save(P+'FX.npy',FX);np.save(P+'FY.npy',FY)
# warp A (2025) onto B (2026)
out=np.lib.format.open_memmap(P+'aw.npy',mode='w+',dtype=np.uint8,shape=A.shape);Bk=2048;Pd=64
for r in range(0,H,Bk):
  for c in range(0,W,Bk):
    h=min(Bk,H-r);w=min(Bk,W-c);yy,xx=np.mgrid[r:r+h,c:c+w].astype(np.float32)
    fx=cv2.remap(FX,xx/128,yy/128,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);fy=cv2.remap(FY,xx/128,yy/128,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    r0,c0=max(0,r-Pd),max(0,c-Pd);r1,c1=min(H,r+h+Pd),min(W,c+w+Pd)
    out[r:r+h,c:c+w]=cv2.remap(np.ascontiguousarray(A[r0:r1,c0:c1]),xx-fx-c0,yy-fy-r0,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
out.flush()
o=[]
for r in range(512,H-1024,1536):
  for c in range(512,W-1024,1536):
    (dx,dy),resp=cv2.phaseCorrelate(prep(out[r:r+1024,c:c+1024]),prep(B[r:r+1024,c:c+1024]),cv2.createHanningWindow((1024,1024),cv2.CV_32F))
    if resp>0.1:o.append(np.hypot(dx,dy))
print('residual px median/90',np.percentile(o,[50,90]).round(2),'n',len(o))
