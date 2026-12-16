from work import *
from scipy.spatial import ConvexHull
from scipy.optimize import linprog
def box(x,y,w,h):
 return np.array([[x+i*w/2,y+j*h/2] for i,j in product([-1,1],repeat=2)])
def hull(p):return p[ConvexHull(p).vertices]
body=hull(np.vstack([box(x,y,w,h) for name,m,x,y,z,w,h,l in boxes[:-1]]+[box(0,0,1.21,1.16)]))
b=np.deg2rad(np.arange(0,90.001,.1))
def limits(p,theta=b):
 a=p@np.array([np.sin(theta),np.cos(theta)])
 return np.array([a.min(0),a.max(0)])
def combine(*sets):return np.array([np.minimum.reduce([s[0] for s in sets]),np.maximum.reduce([s[1] for s in sets])])
def drive(a):
 fl=.50*np.sin(a);w=1.04*np.cos(a)+.22
 hub=.53*np.sin(a)+1.10*np.cos(a)
 return combine(np.array([fl-w,fl+w]),np.array([-hub,hub]))
def shoulders(a):return np.array([-1,1])[:,None]*(1.35*np.cos(a)+.14)
def width(l):return l[1]-l[0]
def best(name,l):
 w=width(l);print(name,w.max(),np.rad2deg(b[w.argmax()]),np.rad2deg(b[w>3][[0,-1]]) if max(w)>3 else '-')
if __name__=='__main__':
 core=limits(body)
 for tag,lim in [('body',core),('shoulder',combine(core,shoulders(b))),('drive',combine(core,drive(b))),('fixed',combine(core,drive(b),shoulders(b)))]:best(tag,lim)
