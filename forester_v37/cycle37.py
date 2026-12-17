from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'forester_v31'))
from rise31 import *
entry=CubicSpline(np.arange(71),np.loadtxt(Path(__file__).resolve().parents[1]/'forester_v29/entry.csv',delimiter=',',skiprows=1)[::10,1:5])
RACK=.50
mass_added=0
mass_pair=2*(317+85*2.1)
def cycle(dt=.1,levels=(0,0),sink=None,extra=500,area=.16,wide=True,gain=0):
 t=np.linspace(-184,164,round(348/dt)+1)
 # back lift 90, handoff 10, individual steps 60, hands 24, rising 164
 def ramp(start,T):return smooth31((t-start)/T)
 alpha=70*ramp(-184,90)
 H,d,F,Q=entry(alpha).T
 F+=.00981*(mass_pair*(d-RACK*np.sin(np.radians(alpha))+2*np.cos(np.radians(alpha)))+extra*d)/(2*5.15)
 F+=gain*mass_added*.00981*(d+1.8*np.sin(np.radians(alpha))+2.4*np.cos(np.radians(alpha)))/(2*5.15)
 w=ramp(-94,10);F*=1-w;Q*=1-w
 start=D0-1.65
 bx=start-d
 j=np.clip(np.searchsorted(keys31[:,0],t)-1,0,len(keys31)-2)
 b,e=keys31[j],keys31[j+1]
 a1,h1,d1,f1,frac=(b+(e-b)*smooth31((t-b[:,0])/(e[:,0]-b[:,0]))[:,None]).T[1:]
 late=t>=-24
 a=np.where(late,a1,alpha);H=np.where(late,h1,H);bx=np.where(late,-d1,bx);F=np.where(late,f1,F)
 if wide:a-=max(0,*levels)*(21*ramp(0,40)*(1-ramp(50,24))+18*ramp(62,22)*(1-ramp(92,12)))
 si,co=np.sin(np.radians(a)),np.cos(np.radians(a))
 def pt(x,z):return np.stack(np.broadcast_arrays(x+0*t,z+0*t),1)
 B=pt(bx,H);S=pt(bx-2.8*co,H+2.8*si)
 if sink is None:sink=np.zeros((4,len(t)))
 # separate wrist and seat contact heights; neutral angle on back
 g=-sink[0];arg=(g+radius-H0)/hypot(ax,az)
 phi=70+np.degrees(np.arcsin(arg.clip(-1,1))-np.arcsin((radius-H0)/hypot(ax,az)))
 angle=np.where(t<-94,a,phi+(a-phi)*ramp(92,36))
 u,v=np.sin(np.radians(angle)),np.cos(np.radians(angle))
 seat=pt(bx+ax*u-az*v,H+ax*v+az*u)
 # split drive mass between two flanges. Remaining allowance at hip.
 mass=[m for m,x,h in core]+[mass_pair,extra]
 pos=[pt(bx+x*si-h*co,H+x*co+h*si) for m,x,h in core]+[pt(bx+RACK*si-2.20*co,H+RACK*co+2.20*si),B]
 pos[-3]=seat;n=len(pos);lat=[0.]*n
 legs=[];qs=[];arms=[];reach=[]
 for side in range(2):
    b=ramp(-79+30*side,20)
    A=pt((start-(levels[side]+.16*max(levels[side],0) if wide else 0))*(1-b),.5+levels[side]+.26*b*(1-b)-sink[1+side])
    d=A[:,0]-bx;h=A[:,1]
    R=np.hypot(d,H-h);l=np.sqrt(np.maximum(0,6.25-(R**2+.13**2)/4))/R
    K=pt(bx+d/2+l*(H-h),(H+h)/2+l*d)
    beta=np.arccos(np.clip((R**2+.13**2)/12.5-1,-1,1))
    cyl=np.sqrt(2.08**2+.53**2+2*2.08*.53*np.cos(beta+np.radians(13)))
    lever=2.08*.53*np.sin(beta+np.radians(13))/cyl
    hip=np.degrees(np.arctan2(bx-K[:,0],H-K[:,1]))+90-a
    ank=np.degrees(np.arctan2(K[:,0]-A[:,0],K[:,1]-h))
    legs.append((K,A,lever));qs.append(np.c_[R,hip,ank,cyl])
    q=ramp(-24,24)
    J=pt(start-5.15+(5.15-start-1.38)*q,.48+1.6*q*(1-q)-sink[3])
    D=J-S;L=np.linalg.norm(D,axis=1);reach.append(L)
    m=(L**2+1.85**2-1.95**2)/(2*L**2)
    E=S+m[:,None]*D+np.sqrt(np.maximum(0,1.85**2/L**2-m*m))[:,None]*D[:,::-1]*[1,-1]
    idx=round(276/dt)
    def seg(D,target,length):
        th=np.arctan2(D[idx,0],-D[idx,1]);th=th+(target-th)*ramp(92,62)
        return length*pt(np.sin(th),-np.cos(th))
    newE=S+seg(E-S,-.13,1.85);newJ=newE+seg(J-E,.34,1.95)
    E[t>92]=newE[t>92];J[t>92]=newJ[t>92]
    arms.append((E,J))
    pos.extend([(B+K)/2,(K+A)/2,A,A+[1.67,-.31] if side==0 else A+.44*(K-A),(S+E)/2,E,(E+J)/2,J])
    mass.extend([900,600,980,250,540,260,407,600])
    lat.extend((1-2*side)*np.array([.4625,.5275,.56,.5314 if side==0 else .525,1.35,1.35,1.35,1.35]))
 X=np.stack(pos,axis=1)
 forces=(np.diff(np.pad(X,((1,1),(0,0),(0,0)),mode='edge'),axis=0,n=2)/dt**2+[0,9.81])*np.array(mass)[None,:,None]*.001
 def moment(O,sl):
    x,h=(X[:,sl]-O[:,None]).transpose(2,0,1);fx,fz=forces[:,sl].transpose(2,0,1)
    return (x*fz-h*fx).sum(1)
 total=moment(B*0,slice(None))
 fx,fz=forces.sum(1).T
 yaw,roll=np.einsum('ijk,j->ki',forces,lat)
 transfer=(t>=-84)&(t<=-24)
 share=.5-.5*ramp(-84,5)+ramp(-59,10)-.5*ramp(-29,5)
 # Roll is taken by seat COP during steps. Blend to split normal reactions at ends.
 mix=ramp(-89,5)*(1-ramp(-24,5))
 xa,xb=[leg[1][:,0] for leg in legs]
 za,zb=[leg[1][:,1]-.5 for leg in legs]
 xf=xa*share+xb*(1-share)
 X1=(fx-2*Q)*share+(1-mix)*yaw/1.12;X2=fx-2*Q-X1
 # while an ankle is in air suppress tiny yaw residue, document residual
 off=(1-mix)*roll/1.12
 rem=total-2*(F*J[:,0]-Q*(J[:,1]-.48))-xf*(fz-2*F)-(xa-xb)*off+za*X1+zb*X2
 U=np.where(w*frac>0,w*frac*(rem+2*F*(J[:,0]-xf)+2*Q*(xf*0-J[:,1]+.48))/np.minimum(-.01,seat[:,0]-xf),0)
 P=(rem-(seat[:,0]-xf)*U)/2
 Z1=(fz-2*F-U)*share+off;Z2=fz-2*F-U-Z1
 yc=(roll-.56*(Z1-Z2))/np.maximum(1e-6,U)
 torque=abs((seat[:,0]-bx)*U-moment(B,slice(n-3,n-2)))
 loads=[];contacts=[]
 for side,(Vx,Vz) in enumerate([(X1,Z1),(X2,Z2)]):
    K,A,lever=legs[side];E,J=arms[side];j=n+8*side
    Ts=F*(J[:,0]-S[:,0])+Q*(S[:,1]-J[:,1]+.48)-moment(S,slice(j+4,j+8))
    Te=F*(J[:,0]-E[:,0])+Q*(E[:,1]-J[:,1]+.48)-moment(E,slice(j+6,j+8))
    def leg(O,sl):return -P+(O[:,0]-A[:,0])*Vz-(O[:,1]-A[:,1]+.5)*Vx+moment(O,sl)
    Th=leg(B,slice(j,j+4));Tk=leg(K,slice(j+1,j+4));Ta=leg(A,slice(j+2,j+3+(j==n)))
    bore=pi*.24**2/4;rod=bore-pi*.13**2/4;aa=np.where(Tk>=0,bore,rod)
    pk=(abs(Tk)*.001*1.25/.90/lever+.8*(bore+rod-aa))/aa
    loads.append(np.c_[abs(Ts),abs(Te),abs(Th),pk,abs(Ta),abs(P)/np.maximum(Vz,1e-5),abs(Vx)/np.maximum(Vz,1e-5)])
 loads=np.maximum(*loads)
 use=np.max(loads/[68.937,49.851,356.07,33,111.666,1.55,.35],axis=1)
 y=np.c_[t+184,a,H,bx,U,F,Q,Z1,Z2,yc,torque,loads,use,a-angle,np.max(reach,0),qs[0],qs[1]]
 return locals()
if __name__=='__main__':
 r=cycle()
 for i,j in zip([0,90,100,160,184,234,276],[90,100,160,184,234,276,348]):
    y=r['y'][10*i:10*j+1];print(i, np.round(y[:,[4,7,8]].min(0),3),np.round(abs(y[:,9:21]).max(0),3),y[y[:,18].argmax(),0])
