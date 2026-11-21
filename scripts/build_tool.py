import sys;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from common import *
import json,os
from PIL import Image
from shapely.geometry import shape,Point
C=json.load(open(P+'cands.json'));meta=json.load(open(P+'meta.json'));grid=json.load(open(P+'meta_b_grid.json'))
polys_a=[(shape(f['geometry']),f['properties']) for f in meta['20512']]
def date_a(lon,lat):
    for g,p in polys_a:
        if g.contains(Point(lon,lat)): return f"{str(p['SRC_DATE'])[:4]}-{str(p['SRC_DATE'])[4:6]}-{str(p['SRC_DATE'])[6:]} {p['SRC_DESC']}"
    return '2025-05'
def date_b(lon,lat):
    g=min(grid,key=lambda r:(r[0][0]-lon)**2+(r[0][1]-lat)**2);d=str(g[1]);return f"{d[:4]}-{d[4:6]}-{d[6:]} {g[2]}"
op=[i for i,c in enumerate(C) if c['grp']=='open'];tr=[i for i,c in enumerate(C) if c['grp']=='trees']
main=op[:220]+tr[:80];rest=[i for i in range(len(C)) if i not in set(main)]
rng=np.random.default_rng(7);tail=sorted(rng.choice(rest,60,replace=False).tolist())
A=np.load(P+'aw.npy',mmap_mode='r');B=np.load(P+'b.npy',mmap_mode='r');H,W=B.shape[:2]
D=P+'tool/';os.makedirs(D+'chips',exist_ok=True);S=320;pts=[]
order=sorted(main,key=lambda i:-C[i]['rank_score'])
for q,idxs in (('A',order),('B',tail)):
    for n,i in enumerate(idxs):
        c=C[i];x0_,y0_,x1_,y1_=c['bbox'];cx,cy=int((x0_+x1_)/2),int((y0_+y1_)/2)
        a=min(max(cx-S//2,0),W-S);b=min(max(cy-S//2,0),H-S)
        im=Image.new('RGB',(2*S,S));im.paste(Image.fromarray(np.ascontiguousarray(A[b:b+S,a:a+S])),(0,0));im.paste(Image.fromarray(np.ascontiguousarray(B[b:b+S,a:a+S])),(S,0))
        key=f"c{i:04d}";im.save(D+f'chips/{key}.jpg',quality=82)
        lon,lat=ll(cx,cy)
        pts.append(dict(key=key,queue=q,lon=round(lon,6),lat=round(lat,6),box=[x0_-a,y0_-b,x1_-a,y1_-b],score=round(c['score'],3),grp=c['grp'],cand=i,date_a=date_a(lon,lat),date_b=date_b(lon,lat),src=['detector']))
json.dump(pts,open(D+'points.json','w'))
print(len(pts),sum(p['queue']=='A' for p in pts),sum(os.path.getsize(D+'chips/'+f) for f in os.listdir(D+'chips'))/1e6,'MB')
print(pts[0])
