import sys;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from common import *
import os
from PIL import Image
W=(x1-x0+1)*256;H=(y1-y0+1)*256
for s in 'ab':
    M=np.lib.format.open_memmap(P+f'{s}.npy',mode='w+',dtype=np.uint8,shape=(H,W,3));bad=0
    for x in range(x0,x1+1):
        for y in range(y0,y1+1):
            try: im=np.array(Image.open(f"{P}tiles/{s}/{x}_{y}").convert('RGB'))
            except Exception: bad+=1;continue
            M[(y-y0)*256:(y-y0+1)*256,(x-x0)*256:(x-x0+1)*256]=im
    M.flush();Image.fromarray(np.ascontiguousarray(M[::16,::16])).save(P+f'{s}_ov.jpg',quality=80);print(s,W,H,'bad',bad)
print('gsd',GSD)
