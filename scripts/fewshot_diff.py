# usage: fewshot_diff.py a_north.geojson a_south.geojson b_north.geojson b_south.geojson
import sys,json;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from common import *
from shapely.geometry import shape,box
from shapely.strtree import STRtree
def load(paths):
    G=[]
    for p in paths:
        for f in json.load(open(p))['features']:
            g=shape(f['geometry'])
            if not g.is_valid: g=g.buffer(0)
            G.append((g,f['properties'].get('score')))
    return G
A=load(sys.argv[1:3]);B=load(sys.argv[3:5])
# to pixel space of the local mosaic
from shapely.ops import transform
topx=lambda g: transform(lambda x,y,z=None:px(x,y) if not hasattr(x,'__len__') else tuple(zip(*[px(a,b) for a,b in zip(x,y)])),g)
Ap=[topx(g) for g,_ in A];Bp=[(topx(g),s) for g,s in B]
t=STRtree(Ap);new=[]
for g,s in Bp:
    hit=[Ap[i] for i in t.query(g)]
    ov=max([g.intersection(h).area/max(g.area,1) for h in hit],default=0)
    if ov<0.3: new.append((g,s,ov))
print('2025',len(A),'2026',len(B),'new',len(new))
json.dump([dict(bbox=list(g.bounds),area_px=g.area,score=s,overlap=ov,wkt=g.wkt) for g,s,ov in new],open(P+'fewshot_new.json','w'))
