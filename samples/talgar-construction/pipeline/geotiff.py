import sys;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from common import *
import rasterio
from rasterio.transform import from_origin
R=6378137.0;res=2*math.pi*R/(256*2**z);ox=-math.pi*R+x0*256*res;oy=math.pi*R-y0*256*res
for src,name in (('b','talgar_2026-03_LG04.tif'),('aw','talgar_2025-05_WV02.tif')):
    N=np.load(P+src+'.npy',mmap_mode='r');H,W=N.shape[:2]
    prof=dict(driver='GTiff',width=W,height=H,count=3,dtype='uint8',crs='EPSG:3857',transform=from_origin(ox,oy,res,res),tiled=True,blockxsize=512,blockysize=512,compress='JPEG',photometric='YCBCR',jpeg_quality=90)
    with rasterio.open(P+name,'w',**prof) as d:
        for r in range(0,H,2048):
            h=min(2048,H-r);d.write(np.ascontiguousarray(N[r:r+h]).transpose(2,0,1),window=rasterio.windows.Window(0,r,W,h))
    print(name)
