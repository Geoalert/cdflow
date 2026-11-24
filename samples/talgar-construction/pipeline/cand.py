import sys;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from common import *
import cv2,json
from PIL import Image,ImageDraw
new=np.load(P+'newscore.npy');Ta=np.load(P+'treehide.npy');h,w=new.shape
out=[]
for grp,mask in (('open',(new>0.6)&(Ta<0.5)),('trees',(new>0.7)&(Ta>=0.5))):
    n,lab,st,cen=cv2.connectedComponentsWithStats(mask.astype(np.uint8),8)
    for i in range(1,n):
        a=st[i,4]
        if a<2 or a>60: continue
        sel=lab==i;s=float(new[sel].mean())
        x,y,bw,bh=st[i,:4];out.append(dict(grp=grp,cells=int(a),score=s,rank_score=s*min(a,8)**0.5,bbox=[int(x*16),int(y*16),int((x+bw)*16),int((y+bh)*16)]))
out.sort(key=lambda c:(c['grp']!='open',-c['rank_score']))
print(len(out),sum(c['grp']=='open' for c in out))
json.dump(out,open(P+'cands.json','w'))
A=np.load(P+'aw.npy',mmap_mode='r');B=np.load(P+'b.npy',mmap_mode='r')
def pair(c,C=150):
    x0_,y0_,x1_,y1_=c['bbox'];cx,cy=(x0_+x1_)/2,(y0_+y1_)/2;s=max(x1_-x0_,y1_-y0_,40)*2.4;hs=s/2
    a,b,cc,d=int(cx-hs),int(cy-hs),int(cx+hs),int(cy+hs);a,b=max(a,0),max(b,0);cc,d=min(cc,B.shape[1]),min(d,B.shape[0]);k=C/(cc-a)
    ims=[]
    for M in (A,B):
        im=Image.fromarray(np.ascontiguousarray(M[b:d,a:cc])).resize((C,int((d-b)*k)));ImageDraw.Draw(im).rectangle([(x0_-a)*k,(y0_-b)*k,(x1_-a)*k,(y1_-b)*k],outline=(0,255,255));ims.append(im)
    t=Image.new('RGB',(2*C+3,C+14),(20,20,20));t.paste(ims[0],(0,14));t.paste(ims[1],(C+3,14));return t
def sheet(idx,path,cols=4):
    T=[pair(out[i]) for i in idx];W,H=T[0].size;S=Image.new('RGB',(cols*(W+6),((len(T)+cols-1)//cols)*(H+6)),(20,20,20));dr=ImageDraw.Draw(S)
    for j,(i,t) in enumerate(zip(idx,T)):
        X=(j%cols)*(W+6);Y=(j//cols)*(H+6);S.paste(t,(X,Y));dr.text((X+3,Y+1),f"#{i} {out[i]['grp']} n={out[i]['cells']} s={out[i]['score']:.2f}",fill=(255,255,0))
    S.save(path)
if __name__=='__main__':
    nopen=sum(c['grp']=='open' for c in out)
    sheet(list(range(0,24)),P+'ov/c_top.png');sheet(list(range(150,174)),P+'ov/c_150.png');sheet(list(range(nopen,nopen+16)),P+'ov/c_trees.png')
