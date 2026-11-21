import sys;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from common import *
from sklearn.cluster import MiniBatchKMeans
from sklearn.decomposition import PCA
from PIL import Image,ImageDraw
Fb=np.load(P+'F_b.npy',mmap_mode='r');Fa=np.load(P+'F_aw.npy',mmap_mode='r');h,w,_=Fb.shape
rng=np.random.default_rng(0)
def stdz(F):
    s=F.reshape(-1,256)[rng.choice(h*w,40000,replace=False)].astype(np.float32);return s.mean(0),s.std(0)+1e-3
mb,sb=stdz(Fb);ma,sa=stdz(Fa)
Xs=np.r_[(Fb.reshape(-1,256)[rng.choice(h*w,60000,replace=False)].astype(np.float32)-mb)/sb,(Fa.reshape(-1,256)[rng.choice(h*w,60000,replace=False)].astype(np.float32)-ma)/sa]
pca=PCA(48,random_state=0).fit(Xs);km=MiniBatchKMeans(40,random_state=0,batch_size=4096,n_init=3).fit(pca.transform(Xs))
L={}
for k,F,m,s in (('b',Fb,mb,sb),('a',Fa,ma,sa)):
    lab=np.zeros(h*w,np.int16)
    for i in range(0,h*w,100000):
        lab[i:i+100000]=km.predict(pca.transform((F.reshape(-1,256)[i:i+100000].astype(np.float32)-m)/s))
    L[k]=lab.reshape(h,w);np.save(P+f'clus_{k}.npy',L[k])
import pickle;pickle.dump((pca,km,mb,sb,ma,sa),open(P+'clus.pkl','wb'))
B=np.load(P+'b.npy',mmap_mode='r');A=np.load(P+'aw.npy',mmap_mode='r')
C=56;n=8;sheet=Image.new('RGB',(40+n*(C+2),40*(C+2)),(20,20,20));dr=ImageDraw.Draw(sheet)
for c in range(40):
    dr.text((4,c*(C+2)+20),str(c),fill=(255,255,0))
    picks=[]
    for k,M in (('b',B),('a',A)):
        ys,xs=np.where(L[k]==c)
        if len(ys): 
            for j in rng.choice(len(ys),min(4,len(ys)),replace=False): picks.append((M,ys[j],xs[j],k))
    for j,(M,y,x,k) in enumerate(picks[:n]):
        Y=y*16-16;X=x*16-16
        if Y<0 or X<0 or Y+48>M.shape[0] or X+48>M.shape[1]: continue
        im=Image.fromarray(np.ascontiguousarray(M[Y:Y+48,X:X+48])).resize((C,C));ImageDraw.Draw(im).rectangle([C/3,C/3,2*C/3,2*C/3],outline=(255,0,255))
        sheet.paste(im,(40+j*(C+2),c*(C+2)))
    fb=(L['b']==c).mean();fa=(L['a']==c).mean();dr.text((4,c*(C+2)+34),f"{fb*100:.0f}/{fa*100:.0f}",fill=(200,200,200))
sheet.save(P+'ov/clusters.png');print(sheet.size)
