from model import *
def solve(t,length=2.10,side=-1,pre=16,bias=0.):
 H,pairs,tr,saw,g=pose(t)
 *_,S,el,W,C,ext=pairs[1]
 # x,z profile, shafts parallel to y.
 W=W+.51*(1-g)*X;C=W+V(.32,-.61,0)
 d=(W-S)*[1,0,1]
 r=np.linalg.norm(d);a=math.atan2(d[2],d[0])
 b=math.radians(pre)+(math.radians(136-pre))*ramp(t,15,26)+bias*sin(pi*ramp(t,15,26))
 L0=length*sqrt(5-4*cos(b))
 co=(r*r+L**2-L0**2)/(2*r*L)
 if abs(co)>1:raise ValueError((t,co))
 theta=a-math.acos(co)
 E=S+L*V(cos(theta),0,sin(theta))
 diff=side*(pi-b)
 phi=math.atan2(W[2]-E[2],W[0]-E[0])-math.atan2(sin(diff),2+cos(diff))
 P=E+length*V(cos(phi),0,sin(phi))
 Q=P+length*V(cos(phi+diff),0,sin(phi+diff))
 T=Q+length*V(cos(phi),0,sin(phi))
 assert np.linalg.norm((T-W)*[1,0,1])<1e-7
 return np.array([S,E,P,Q,T,C]),np.array([theta,phi,diff,b])
if __name__=='__main__':
 for side in [1,-1]:
    for t in [0,7,8,9,*range(15,27)]:
        try:
            pts,q=solve(t,side=side)
            print(side,t,pts[1:4][:,[0,2]].round(1).flatten(),np.degrees(q).round())
        except ValueError as e:print(e)
def shape(t):
 p,a=solve(t)
 p[:,1]=[.94,1.155,1.26,1.04,.93,p[-1,1]]
 return p,a
def beam(u,v,y):
 a=u.copy();b=v.copy();a[1]=b[1]=y
 return a,b
