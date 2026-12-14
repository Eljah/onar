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
dt=.05
times=np.arange(0,56.001,dt)
sides=(-1,1)
def sm(t):return smooth(t)
def gait(t):
    t=min(12,max(0,t))
    feet=np.array([point(-4,.5,.56*s) for s in sides])
    frac=.5
    for j in range(8):
        u=(t-1.6)*2.727272727-3*j; i=j%2
        q=sm((u-.8)/1.4)
        feet[i]+=point([.57,1.14,1.14,1.14,1.14,1.14,1.15,.58][j]*q,.09*4*q*(1-q))
        frac+=(i-.5)*(sm(u/.8)-sm((u-2.2)/.8))
    return feet,frac
def params(t):
    g=t if t<=12 else (36-t if t>=24 else 12)
    feet,frac=gait(g)
    c=sm((t-12)/5)-sm((t-19)/5)
    fall=sm((t-36)/7.5);stand=sm((t-45)/10)
    f=fall-stand
    base=feet.mean(0)[0]
    x=.32-1.45*c-1.50*f-.34*sin(pi*f)
    z=5.16-1.92*c-2.31*f
    b=np.deg2rad(7+60*c+98*f)
    U=point(sin(b),cos(b));D=point(cos(b),-sin(b))
    H=point(base+x,z)
    S=H+2.8*U
    W=S+point(1.85,-3.34)+c*point(.032,-.056)+f*point(.075,2.064693326)
    W-=.66*sin(pi*c)**2*X
    W+=sm((f-.35)/.47)*(point(base+3.42,.85)-W)
    return feet,frac,H,U,D,W
def state(t,offset):
    feet,frac,H,U,D,W=params(t)
    H+=offset;W+=offset
    parts=[(4220,H),(180,H-1.91*D+.9*U),(1200,H+2*U),(3000,H+3.03*U-.97*D),(400,H+2.1*U+.1*D),(300,H+4.1*U),(700,H-.2*D+.6*U),(6120,H-1.18*D+.79*U)]
    pairs=[]
    for s,A in zip(sides,feet):
        B=H+.43*s*Y
        S=H+2.8*U+1.04*s*Y;M=W+1.01*s*Y
        K=hinge(B,A,2.5,2.5,(B[1]+A[1])/2,1)
        E=hinge(S,M,2.1,2.25,H[1]+1.087*s,1)
        pairs.append([B,K,A,S,E,M])
        parts.extend([(900,(B+K)/2),(600,(K+A)/2),(250,A+.44*(K-A)),(560,A-.30*Z),
                      (220,S),(540.2,(S+E)/2),(120,E),(406.8,(E+M)/2),(1020,M)])
    return H,U,D,pairs,parts,frac
