import math,os,sys,urllib.request,concurrent.futures as cf
z=18
def t(lon,lat):
  n=2**z;return int((lon+180)/360*n),int((1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*n)
x0,y0=t(77.175,43.345);x1,y1=t(77.262,43.278)
REL={'a':'20512','b':'63116'};D=__import__('os').environ.get('CC_DATA','data/talgar-construction')+'/tiles'
def get(s,x,y):
  p=f"{D}/{s}/{x}_{y}"
  if os.path.exists(p): return
  u=f"https://wayback.maptiles.arcgis.com/arcgis/rest/services/World_Imagery/WMTS/1.0.0/default028mm/MapServer/tile/{REL[s]}/{z}/{y}/{x}"
  for i in range(4):
    try: d=urllib.request.urlopen(u,timeout=30).read(); open(p,'wb').write(d); return
    except Exception as e: err=e
  print('fail',s,x,y,err)
jobs=[(s,x,y) for s in 'ab' for x in range(x0,x1+1) for y in range(y0,y1+1)]
print(x0,y0,x1,y1,len(jobs),flush=True)
with cf.ThreadPoolExecutor(32) as ex: list(ex.map(lambda a:get(*a),jobs))
print('done')
