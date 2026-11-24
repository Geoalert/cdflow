import sys,json;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from common import *
from shapely.geometry import shape,Polygon
from shapely.strtree import STRtree
def load(paths):
    G=[]
    for p in paths:
        for f in json.load(open(p))['features']:
            g=shape(f['geometry']);g=g if g.is_valid else g.buffer(0)
            if g.geom_type=='MultiPolygon': g=max(g.geoms,key=lambda q:q.area)
            g=Polygon([px(x,y) for x,y in g.exterior.coords]);G.append((g,f['properties'].get('score')))
    return G
A=load(sys.argv[1].split(','));B=load(sys.argv[2].split(','))
Ag=[g for g,_ in A];t=STRtree(Ag);new=[]
for g,s in B:
    ov=max([g.intersection(Ag[i]).area/max(g.area,1) for i in t.query(g)],default=0)
    if ov<0.2: new.append(dict(bbox=list(g.bounds),area_m2=g.area*GSD**2,score=s,overlap=ov,wkt=g.wkt))
print('2025',len(A),'2026',len(B),'new (overlap<20%)',len(new))
json.dump(new,open(sys.argv[3],'w'))
