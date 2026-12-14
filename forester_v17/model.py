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
def pose(t,off=V(0,0,0)):
 a,f=walk(t-1.5,5,.5,1);b,g=walk(t-32,8,.55,-1)
 feet=a+b-V(2,0,.5);feet[:,1]*=.5
 base=feet[:,0].mean()
 grip=r(t,7.6,11);lift=r(t,15.5,17.5)
 high=r(t,18,23)-r(t,25,29)
 grab=r(t,29,31)
 squat=r(t,43,48)
 tilt=r(t,48,60)
 land=r(t,60,63)
 release=r(t,63,65)
 back=r(t,65,73)
 # Tapered trunk is tangent to the ground along its lower generator
 angle=(pi/2+atan2(.06,length))*tilt
 U=Z*cos(angle)+X*sin(angle);F=X*cos(angle)-Z*sin(angle)
 roll=pi*r(t,18,23)+pi*r(t,29,32)
 lean=(.36*squat+1.15*tilt)*(1-back)
 D=Z*cos(lean)+X*sin(lean);N=X*cos(lean)-Z*sin(lean)
 H=V(base+.62-(1.12*squat+.67*tilt)*(1-back),0,5.05-(.9*squat+1.18*tilt)*(1-back))+off
 root=off*r(t,26,29)+V(base+2.06,.42*r(t,41.8,44),cut+.36*lift-.26*tilt-.20*land)
 arms=[]
 for i,s in enumerate([-1,1]):
    B=H+s*.43*Y;A=feet[i]
    K=(A+B)/2+unit(np.cross(A-B,Y))*sqrt(2.5**2-np.linalg.norm(A-B)**2/4)
    S=H+2.8*D+(1.04 if i else .97)*s*Y
    dist=(7.31-1.96*grab-1.19*squat-2.04*tilt) if i==0 else (8.16+(length-8.16)*high-1.15*grab-1.19*squat-2.09*tilt)
    C=root+U*dist
    W=C-.32*X+.46*tilt*Z+V(0,.88*s-C[1],0)
    W+=(.54*Z-.4*X)*release
    init=S+V(.92,0,-3.15)
    W+=((1-grip)+r(t,65,69))*(init-W)
    C=W+.32*X-.46*tilt*Z+V(0,-.88*s+root[1],0)
    d=W-S;L=1.85;R=1.95
    l=np.linalg.norm(d[[0,2]])
    beta=np.deg2rad(16+28*high)
    if i:beta=max(beta,acos(np.clip((5-(max(0,l-L+.18)/2.10)**2)/4,-1,1)))
    eff=sqrt(R*R-d[1]**2) if i==0 else 2.10*sqrt(5-4*cos(beta))
    co=(l*l+L*L-eff*eff)/(2*l*L)
    phi=atan2(d[2],d[0])-acos(np.clip(co,-1,1))
    E=S+L*V(cos(phi),0,sin(phi))
    theta=atan2(W[2]-E[2],W[0]-E[0])
    if i:
        diff=beta-pi;theta-=atan2(sin(diff),2+cos(diff))
        P=E+2.1*V(cos(theta),0,sin(theta));Q=P+2.1*V(cos(theta+diff),0,sin(theta+diff))
        P[1]=1.26;Q[1]=1.04;E[1]=1.155;S[1]=.94
    else:P=E;Q=W
    arms.append((B,K,A,S,E,P,Q,W,C,co,dist,beta))
 saw=feet[0]+V(.65+1.585*(r(t,11,12)-r(t,15,16)),-.44+1.24*(r(t,12.4,13.6)-r(t,14,14.6)),.15-.46*(r(t,12,12.4)-r(t,14.6,15)))
 return H,D,N,arms,root,U,F,roll,grip,release,f+g-.5,saw
if __name__=='__main__':
 v=[]
 for t in np.arange(0,73.01,.05):
    h,d,n,arms,*_=pose(t)
    v.append([t,*[a[9] for a in arms],*[min(x[2] for x in a[4:7]) for a in arms]])
    if t>=42 and t%2==0:print(t, np.round(v[-1],2),np.round([x[[0,2]] for x in arms[1][3:8]],1).flatten())
 z=np.array(v)
 for j in range(1,5):print(j,z[z[:,j].argmin()],z[z[:,j].argmax()])
