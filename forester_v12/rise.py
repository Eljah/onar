import math,csv
import numpy as np
from math import sin,cos,pi,sqrt
from scipy.interpolate import CubicSpline
X,Y,Z=np.eye(3)
def point(x,z,y=0):return np.array([x,y,z])
def unit(u):return u/np.linalg.norm(u)
def hinge(p,q,L,R,y,branch):
    a,b=sqrt(L*L-(p[1]-y)**2),sqrt(R*R-(q[1]-y)**2)
    d=(q-p)*[1,0,1];l=np.linalg.norm(d);u=d/l
    if l>a+b:raise ValueError((p,q,l))
    x=(l*l+a*a-b*b)/(2*l)
    return p+Y*(y-p[1])+x*u+branch*sqrt(max(a*a-x*x,0))*np.array([-u[2],0,u[0]])
def smooth(t):
    t=max(0,min(1,t));return t**3*(10-15*t+6*t*t)
# seconds, pelvis X, Z, angle
curve=CubicSpline([0,3,6,9,12,15,18,21,24,27,30,34],
[[-4.59,1.94,-90],[-4.17,2.10,-87],[-3.34,2.10,-66],[-2.56,2.12,-39],[-1.56,2.09,-15],[-1.13,2.22,6],[-.59,2.58,31],[-.31,2.94,31],[0,3.48,26],[.18,4.12,16],[.37,4.64,9],[.52,4.94,0]],bc_type='clamped')
def palm(t,S):
    z=.90+1.50*(1-smooth((t+10)/6))+1.98*smooth((t-10)/7)
    x=-9.85+2.12*smooth(t/7)+5.10*smooth((t-3)/12)
    v=smooth((t-18)/3)
    return point(x-.04*v,z+v*(S[2]-1.23-z)-1.28*smooth((t-24)/10),1.035)
def sole(t):
    u=1-smooth((t+16)/6)
    a=.84*u
    return point(.27*u,.5*cos(a)+1.55*sin(a)+.24*u,.56),point(cos(a),sin(a)),point(-sin(a),cos(a))
def pose(t):
    x,h,a=curve(min(max(0,t),34));a*=pi/180
    H=point(x,h);U=point(sin(a),cos(a));F=point(cos(a),-sin(a))
    S=H+2.8*U+1.059*Y;A=sole(t)[0]
    K=hinge(H+.43*Y,A,2.5,2.5,.50,1)
    W=palm(t,S)
    E=hinge(S,W,2.1,2.25,1.119,-1)
    return H,U,F,S,E,W,K,A
def ext(t):return .9+1.98*smooth((t-10)/7)-1.98*smooth((t-26)/6)
def masspoints(t,extra=420):
    H,U,F,S,E,W,K,A=pose(t);B=H+.43*Y;T=A+.44*(K-A)
    body=[(4220,H),(180,H-1.91*F+.9*U),(1200,H+2*U),(3000,H+3.03*U-.97*F),(400,H+2.1*U+.1*F),(300,H+4.1*U),(700,H-.2*F+.6*U),(6120,H-1.18*F+.79*U)]
    arm=[(220,S),(540.2,(S+E)/2),(120,E),(406.8,(E+W)/2),(600,W),(extra*.72,W-(ext(t)-.2)*Z),(extra*.28,W-.5*ext(t)*Z)]
    leg=[(900,(K+B)/2),(600,(K+A)/2),(250,T),(560,A-.3*sole(t)[2])]
    return np.array([x[0] for x in body+arm*2+leg*2]),np.array([x[1] for x in body+arm*2+leg*2])
if __name__=='__main__':
 for t in np.arange(0,38.1,.5):
    try:H,U,F,S,E,W,K,A=pose(t)
    except ValueError as e:print(t,e);continue
    if t%2==0:print(t,*[i[[0,2]].round(2) for i in (S,E,W,K)],round(np.linalg.norm(S-W),3))
