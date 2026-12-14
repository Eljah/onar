import math,csv
from math import sin,cos,pi,sqrt
import numpy as np
X,Y,Z=np.eye(3)
def unit(v):return v/np.linalg.norm(v)
def ease(t):
 t=min(max(t,0),1);return t*t*t*(10+t*(-15+6*t))
def ramp(t,a,b):return ease((t-a)/(b-a))
def V(x,y,z):return np.array([x,y,z],float)
L=1.85;R=1.95;MAX=4.2
def pose(t):
 feet=[V(-2,.56*s,.5) for s in [-1,1]]
 for j in range(4):
    u=ramp(t,1.5*j+.2,1.5*j+1.3)
    feet[j%2]+=V([.67,1.33,1.33,.67][j]*u,0,.14*4*u*(1-u))
 H=V(.62-2+2*ramp(t,0,6),0,5.05)
 grasp=ramp(t,5.9,8.9)
 lift=.18*ramp(t,13,14.5)
 tree=V(2.06,0,lift)
 saw=V(.65+1.585*(ramp(t,9,9.75)-ramp(t,13.5,14.25)),-1.0+1.24*(ramp(t,10,11.8)-ramp(t,12,13.25)),.19)
 saw+=.46*(1-ramp(t,9.75,10)+ramp(t,13.25,13.5))*Z
 saw+=feet[0]-V(0,-.56,.5)
 stroke=ramp(t,15,26)
 arms=[]
 for s,A in zip([-1,1],feet):
    B=H+.43*s*Y
    k=(A+B)*.5+unit(np.cross(A-B,Y))*sqrt(2.5**2-np.linalg.norm(A-B)**2/4)
    S=H+V(0,1.055*s,2.8)
    target=tree+(7.5 if s<0 else 8.35+6.65*stroke)*Z
    W=(1-grasp)*(S+V(.45,0,-3.18))+grasp*(target+V(-.32,.61*s,0))
    d=W-S
    b=sqrt(R**2-d[1]**2)
    r=np.linalg.norm(d[[0,2]])
    # Extend progressively, retaining a bend at the elbow.
    ext=max(0,sqrt(max(0,r-L+.24)**2+d[1]**2)-R)
    b=sqrt((R+ext)**2-d[1]**2)
    q=(L*L+r*r-b*b)/(2*r)
    if abs(q)>L or ext>MAX:raise ValueError((t,s,q,ext))
    D=unit(d-d[1]*Y)
    E=S+q*D+sqrt(max(0,L*L-q*q))*np.cross(Y,D)
    C=W+V(.32,-.61*s,0)
    arms.append((B,k,A,S,E,W,C,ext))
 return H,arms,tree,saw,grasp
