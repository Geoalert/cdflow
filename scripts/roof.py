import sys;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from common import *
import pickle,cv2
from sklearn.linear_model import LogisticRegression
pca,km,mb,sb,ma,sa=pickle.load(open(P+'clus.pkl','rb'))
Fb=np.load(P+'F_b.npy',mmap_mode='r');Fa=np.load(P+'F_aw.npy',mmap_mode='r');Lb=np.load(P+'clus_b.npy');La=np.load(P+'clus_aw.npy') if False else np.load(P+'clus_a.npy');h,w=Lb.shape
ROOF=[9,10,12,17,23,28,35,39];TREE=[22,27,30,37];NEG=[13,32,33,29,11,38,4,5,0,2,14,18,20,24]+TREE
rng=np.random.default_rng(1)
def X(F,m,s,idx): return pca.transform((F.reshape(-1,256)[idx].astype(np.float32)-m)/s)
def sample(L,cls,n):
    i=np.where(np.isin(L.ravel(),cls))[0];return rng.choice(i,min(n,len(i)),replace=False)
Xp=[];Xn=[];Xt=[];Xo=[]
for F,m,s,L in ((Fb,mb,sb,Lb),(Fa,ma,sa,La)):
    Xp.append(X(F,m,s,sample(L,ROOF,15000)));Xn.append(X(F,m,s,sample(L,NEG,25000)))
    Xt.append(X(F,m,s,sample(L,TREE,10000)));Xo.append(X(F,m,s,sample(L,[c for c in range(40) if c not in TREE],20000)))
roof=LogisticRegression(C=0.1,max_iter=2000).fit(np.r_[np.vstack(Xp),np.vstack(Xn)],np.r_[np.ones(sum(len(x) for x in Xp)),np.zeros(sum(len(x) for x in Xn))])
tree=LogisticRegression(C=0.1,max_iter=2000).fit(np.r_[np.vstack(Xt),np.vstack(Xo)],np.r_[np.ones(sum(len(x) for x in Xt)),np.zeros(sum(len(x) for x in Xo))])
for k,F,m,s in (('b',Fb,mb,sb),('a',Fa,ma,sa)):
    R=np.zeros(h*w,np.float32);T=np.zeros(h*w,np.float32)
    for i in range(0,h*w,100000):
        Z=X(F,m,s,np.arange(i,min(i+100000,h*w)));R[i:i+100000]=roof.predict_proba(Z)[:,1];T[i:i+100000]=tree.predict_proba(Z)[:,1]
    np.save(P+f'roof_{k}.npy',R.reshape(h,w));np.save(P+f'tree_{k}.npy',T.reshape(h,w))
    print(k,'roof>0.5 share',(R>0.5).mean().round(3),'tree>0.5',(T>0.5).mean().round(3))
Rb=np.load(P+'roof_b.npy');Ra=np.load(P+'roof_a.npy');Ta=np.load(P+'tree_a.npy')
Ra3=cv2.dilate(Ra,np.ones((3,3),np.uint8));Ta3=cv2.dilate(Ta,np.ones((3,3),np.uint8))
new=Rb*(1-Ra3)
np.save(P+'newscore.npy',new);np.save(P+'treehide.npy',Ta3)
for t in (0.5,0.6,0.7): print(t,(new>t).sum(),'cells; of which under 2025 trees',((new>t)&(Ta3>0.5)).sum())
v=np.clip(new*255,0,255).astype(np.uint8);cv2.imwrite(P+'ov/newscore.png',v)
