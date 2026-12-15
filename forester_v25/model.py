from math import sin,cos,pi,sqrt,atan2,acos
import numpy as np
X,Y,Z=np.eye(3)
def V(*a):return np.array(a,float)
def unit(x):return x/np.linalg.norm(x)
def smooth(u):
 u=np.clip(u,0,1);return u**3*(10+u*(-15+6*u))
def r(t,a,b):return smooth((t-a)/(b-a))
H0=15.;cut=.19;diam=.18;tip=.01
def stop(d):return (diam-d)/(diam-tip)*(H0-cut)
length=stop(.060)
def rad(u):return .5*(diam-(diam-tip)*u/(H0-cut))
def walk(t,n,w,d):
 feet=np.array([V(0,s*.56,.5) for s in [-1,1]])
 frac=.5
 for j in range(n):
    u=t/.88-j
    i=j%2
    q=r(u,.25,.75)
    feet[i]+=V(w*(1 if j in (0,n-1) else 2)*d*q,0,.045*4*q*(1-q))
    frac+=(i-.5)*(r(u,.12,.25)-r(u,.75,.88))
 return feet,frac
def bar(t,foot):
 a=np.deg2rad(-90+90*r(t,11,12)+55*r(t,12,14)-145*r(t,14.6,16.4))
 return foot+V(1.67,.36,-.31),X*cos(a)+Y*sin(a)
def pose(t,off=V(0,0,0)):
 a,f=walk(t-1.5,5,.5,1);b,g=walk(t-32,8,.55,-1)
 feet=a+b-V(2,0,.5);feet[:,1]*=.5
 base=feet[:,0].mean()
 grip=r(t,7.6,11);lift=r(t,15.5,17.5)
 high=r(t,19.5,23)-r(t,25,29)
 grab=r(t,29,31)
 squat=r(t,43,48)
 tilt=r(t,48,60)
 land=r(t,60,63)
 release=r(t,63,65)
 back=r(t,65,73)
 # Tapered trunk is tangent to the ground along its lower generator
 angle=(pi/2+atan2(.06,length))*tilt
 U=Z*cos(angle)+X*sin(angle);F=X*cos(angle)-Z*sin(angle)
 roll=pi*r(t,17.5,19.5)+pi*r(t,29,32)
 lean=(.36*squat+1.15*tilt)*(1-back)
 D=Z*cos(lean)+X*sin(lean);N=X*cos(lean)-Z*sin(lean)
 H=V(base+.62-.56*(r(t,6,9)-r(t,29.75,31.95))-(1.12*squat+.67*tilt)*(1-back),0,5.05-(.9*squat+1.18*tilt)*(1-back))+off
 root=off*r(t,26,29)+V(2.06+min(0,base)*r(t,30,31),.30*r(t,41.8,44),cut+.06*r(t,14,14.6)+.30*lift-.26*tilt-.20*land)
 arms=[]
 for i,s in enumerate([-1,1]):
    B=H+s*.43*Y;A=feet[i]
    K=(A+B)/2+unit(np.cross(A-B,Y))*sqrt(2.5**2-np.linalg.norm(A-B)**2/4)
    S=H+2.8*D+0.925*s*Y
    dist=(7.31-1.96*grab-1.19*squat-2.65*tilt-.56*4*tilt*(1-tilt)) if i==0 else (8.16+(length-8.16)*high-1.15*grab-1.19*squat-3.31*tilt-.56*4*tilt*(1-tilt))
    dist+=.58*(grab-r(t,48,54))
    C=root+U*dist
    W=C-.44*F-.32*U+.87*s*Y
    W+=(.54*Z-.4*X)*release
    init=S+V(.48,0,-1.91+.77*i)
    W+=((1-grip)+r(t,65,69))*(init-W)
    C=W+.44*F+.32*U-.87*s*Y
    d=W-S;L=1.85;R=1.95
    l=np.linalg.norm(d[[0,2]])
    beta=0
    eff=sqrt(R*R-d[1]**2)
    co=(l*l+L*L-eff*eff)/(2*l*L)
    phi=atan2(d[2],d[0])-acos(np.clip(co,-1,1))
    E=S+L*V(cos(phi),0,sin(phi))
    P=E;Q=W
    arms.append((B,K,A,S,E,P,Q,W,C,co,dist,beta))
 pivot,axis=bar(t,feet[0])
 saw=pivot+.325*axis
 return H,D,N,arms,root,U,F,roll,grip,release,f+g-.5,saw
if __name__=='__main__':
 v=[]
 for t in np.arange(0,73.01,.05):
    h,d,n,arms,*_=pose(t)
    v.append([t,*[a[9] for a in arms],*[min(x[2] for x in a[4:7]) for a in arms]])
    if t>=42 and t%2==0:print(t, np.round(v[-1],2),np.round([x[[0,2]] for x in arms[1][3:8]],1).flatten())
 z=np.array(v)
 for j in range(1,5):print(j,z[z[:,j].argmin()],z[z[:,j].argmax()])

def walking_pose(load,pitch):
 H,D,N,arms,*rest=pose(34 if load else 0)
 D=Z*cos(pitch)+X*sin(pitch);N=X*cos(pitch)-Z*sin(pitch)
 out=[]
 for i,o in enumerate(arms):
    B,K,A,S,E,P,Q,W,C,*tail=o
    S=H+2.8*D+.925*Y*(2*i-1)
    if not load:
        W=S+V(.48,0,-1.91+.77*i)
        C=W+.44*X+.32*Z-.87*(2*i-1)*Y
    d=W-S;l=np.linalg.norm(d[[0,2]])
    co=(l*l+1.85**2-1.95**2+d[1]**2)/(3.7*l)
    assert abs(co)<1
    phi=atan2(d[2],d[0])-acos(co);E=S+1.85*V(cos(phi),0,sin(phi))
    out.append((B,K,A,S,E,E,W,W,C,*tail))
 return H,D,N,out,*rest
