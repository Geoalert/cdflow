import math,numpy as np
z=18;x0,y0,x1,y1=187269,95980,187332,96047
import os
P=os.environ.get('CC_DATA',os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','..','data','talgar-construction'))+'/'
def px(lon,lat):
    n=2**z*256;return (lon+180)/360*n-x0*256,(1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*n-y0*256
def ll(X,Y):
    n=2**z*256;X=X+x0*256;Y=Y+y0*256
    return X/n*360-180,math.degrees(math.atan(math.sinh(math.pi*(1-2*Y/n))))
GSD=2*math.pi*6378137/(256*2**z)*math.cos(math.radians(43.31))
