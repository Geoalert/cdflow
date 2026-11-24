import sys,json,os;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from common import *
from shapely import wkt
from shapely.geometry import box
from PIL import Image
D=P+'tool/';pts=json.load(open(D+'points.json'));C=json.load(open(P+'cands.json'))
new=[dict(n,geom=wkt.loads(n['wkt'])) for n in json.load(open(P+'fs/new_south.json'))]
_,ycut=px(77.2,43.3115)
from shapely.strtree import STRtree
G=[n['geom'] for n in new];t=STRtree(G)
# 1) detector candidates in the south half: matched by few-shot?
south=[p for p in pts if p['lat']<43.3115]
for p in pts:
    p['src']=['detector']; p['half']='south' if p['lat']<43.3115 else 'north'
for p in south:
    c=C[p['cand']];b=box(*c['bbox']).buffer(8)
    if any(G[i].intersects(b) for i in t.query(b)): p['src'].append('mapflow')
# 2) few-shot-only: not touching any of the 360 tool candidates
toolboxes=[box(*C[p['cand']]['bbox']).buffer(8) for p in pts];tt=STRtree(toolboxes)
allbox=[box(*c['bbox']).buffer(8) for c in C];ta=STRtree(allbox)
only=[n for n in new if not any(toolboxes[i].intersects(n['geom']) for i in tt.query(n['geom']))]
for n in only: n['in_detector_list']=any(allbox[i].intersects(n['geom']) for i in ta.query(n['geom']))
rng=np.random.default_rng(11);pick=sorted(rng.choice(len(only),min(100,len(only)),replace=False).tolist())
A=np.load(P+'aw.npy',mmap_mode='r');B=np.load(P+'b.npy',mmap_mode='r');H,W=B.shape[:2];S=320
added=[]
for j in pick:
    n=only[j];x0_,y0_,x1_,y1_=n['bbox'];cx,cy=int((x0_+x1_)/2),int((y0_+y1_)/2)
    a=min(max(cx-S//2,0),W-S);b=min(max(cy-S//2,0),H-S)
    im=Image.new('RGB',(2*S,S));im.paste(Image.fromarray(np.ascontiguousarray(A[b:b+S,a:a+S])),(0,0));im.paste(Image.fromarray(np.ascontiguousarray(B[b:b+S,a:a+S])),(S,0))
    key=f"m{j:04d}";im.save(D+f'chips/{key}.jpg',quality=82);lon,lat=ll(cx,cy)
    added.append(dict(key=key,queue='A',lon=round(lon,6),lat=round(lat,6),box=[int(x0_-a),int(y0_-b),int(x1_-a),int(y1_-b)],score=None,grp='fewshot',cand=None,date_a=None,date_b=None,src=['mapflow'],half='south',fs_score=n['score'],in_detector_list=n['in_detector_list'],fs_poly=[[round(x-a,1),round(y-b,1)] for x,y in list(n['geom'].exterior.coords)[::max(1,len(n['geom'].exterior.coords)//24)]]))
# dates for added
import importlib.util
spec=importlib.util.spec_from_file_location('bt',__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'build_tool.py'))
src=open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'build_tool.py')).read().split("op=[i for i")[0]
ns={};exec(src,ns)
for p in added: p['date_a']=ns['date_a'](p['lon'],p['lat']);p['date_b']=ns['date_b'](p['lon'],p['lat'])
# interleave the 100 into queue A at random positions (blind)
A_=[p for p in pts if p['queue']=='A'];Bq=[p for p in pts if p['queue']=='B']
order=A_+added;perm=list(range(len(A_)))
pos=sorted(rng.choice(len(A_)+len(added),len(added),replace=False).tolist())
out=[];ai=iter(A_);mi=iter(added)
for k in range(len(A_)+len(added)): out.append(next(mi) if k in set(pos) else next(ai))
pts=out+Bq
# sprites rebuild
N=30;os.makedirs(D+'sprites',exist_ok=True)
for f in os.listdir(D+'sprites'): os.remove(D+'sprites/'+f)
for s in range(0,len(pts),N):
    S_=Image.new('RGB',(640,320*N))
    for r,p in enumerate(pts[s:s+N]): S_.paste(Image.open(D+f"chips/{p['key']}.jpg"),(0,320*r));p['sp']=s//N;p['row']=r
    S_.save(D+f"sprites/s{s//N:02d}.jpg",quality=82)
json.dump(pts,open(D+'points.json','w'))
print('few-shot new south',len(new),'few-shot-only',len(only),'of which in detector full list',sum(n['in_detector_list'] for n in only),'added',len(added))
print('detector candidates south',len(south),'also flagged by few-shot',sum('mapflow' in p['src'] for p in south))
print('sprites',len(os.listdir(D+'sprites')),'points',len(pts))
