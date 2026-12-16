from inertia import *
from scipy.linalg import solve_banded
dt=.05
def state(t,rise,delta=np.zeros(2),dx=0):
 if rise:
    q=r(t,0,12)
    H=V(-.66-dx*(1-r(t,3,9))+1.28*q-.99*sin(pi*q),0,2.50+2.55*q)
    lean=(1.47-.36*dx)*(1-q)
    feet=[V(0,.56*s,.5) for s in (-1,1)]
 else:
    H=V(.27+delta[0],delta[1],4.91+.34*r(t,1.6,4.5)-.16*r(t,6.1,8.4))
    lean=0.
    feet=[V(-2.07+3.89*r(t,3,7),-.56,.5+.55*(r(t,1.75,3)-r(t,7,8.25))),V(0,.56,.5)]
 D=Z*cos(lean)+X*sin(lean);N=X*cos(lean)-Z*sin(lean)
 arms=[]
 for i,s in enumerate([-1,1]):
    A=feet[i];B=H+.43*s*Y
    K=(A+B)/2+unit(np.cross(A-B,Y))*sqrt(6.25-np.linalg.norm(A-B)**2/4)
    S=H+2.8*D+.925*s*Y
    W=S+V(.48,0,-1.91+.77*i)
    if not rise:W=S+V(2.7,0,-2.05+.75*i)
    if rise:
        w=V(3.02-1.2*dx,s*.925,.48)
        q0=r(3.25,0,12);b0=(1.47-.36*dx)*(1-q0)
        S0=V(-.66-dx*(1-r(3.25,3,9))+1.28*q0-.99*sin(pi*q0)+2.8*sin(b0),s*.925,2.50+2.55*q0+2.8*cos(b0))
        if t<=3.25:W=w
        else:
            init=W;W=w+(S-S0)*r(t,3.25,4.0);W+=(init-W)*r(t,4.0,10)
    d=W-S;l=np.linalg.norm(d);co=(l*l+1.85**2-1.95**2)/(3.70*l)
    phi=atan2(d[2],d[0])+1*acos(np.clip(co,-1,1))
    E=S+1.85*V(cos(phi),0,sin(phi))
    C=W+.44*X+.32*Z-.87*s*Y
    arms.append((B,K,A,S,E,E,W,W,C,co,7,0))
 o,v=bar(0,feet[0])
 return H,D,N,arms,V(0,0,0),Z,X,0,1,0,.5,o+.325*v
def solve(rise):
 t=np.arange(0,12.001 if rise else 10.001,dt);n=len(t)
 off=np.zeros((n,2))
 if not rise:off[:,0]=-.25
 w=r(t,0,1.75)-r(t,8.25,10)
 for j in range(1 if rise else 6):
    p=[state(u,rise,v) for u,v in zip(t,off)]
    parts=[masses(a) for a in p]
    m=np.array([a[0] for a in parts[0]])
    x=np.array([[b[1] for b in a] for a in parts])
    f=(np.diff(np.pad(x,((1,1),(0,0),(0,0)),mode='edge'),n=2,axis=0)/dt**2+9.81*Z)*m[None,:,None]*.001
    v=f.sum(1);cop=(x[:,:,:2]*f[:,:,2:]-x[:,:,2:]*f[:,:,:2]).sum(1)/v[:,2:]
    if rise or j==5:break
    target=np.c_[x[:,10,0]*(1-w)*.32,.21+.33*w]
    k=4/9.81/dt**2
    band=np.tile(np.array([-k,1+2*k,-k])[:,None],(1,n));band[1,[0,-1]]-=k
    off+=.90*solve_banded((1,1),band,target-cop)
 arms=np.array([[a[:9] for a in b[3]] for b in p])
 reach=np.linalg.norm(arms[:,:,3]-arms[:,:,7],axis=2)
 print('rise',rise,'reach',reach.max(),'Wz',arms[:,:,7,2].min(),'cop',cop.min(0),cop.max(0),'off',off.min(0),off.max(0))
 if rise:
    hand=22*(1-r(t,2.0,3.25))
    foot=v[:,2]-2*hand
    cx=(cop[:,0]*v[:,2]-2*hand*3.02)/foot
    press=foot/2/1.07/(3.1-2*abs(cx))
    print('rise pressure',press.max(),'cx',cx.min(),cx.max(),'hand',hand.max()/.36)
    for a in range(0,n,20):print(round(t[a],2),np.round([arms[a,0,7,2],cop[a,0],cx[a],press[a],reach[a,0]],2))
 else:
    hand=t*0;cx=cop[:,0];press=v[:,2]/((3.10-2*abs(cx))*(1.07-2*abs(cop[:,1]-.56)))
    print('swing press',press[w==1].max(),'edges',np.min(off[:,1])-1.245,np.max(off[:,1])+1.245)
 # Model normal load split during transfer and shared longitudinal COP offset
 if rise:
    share=np.full(n,.5);cy=cop[:,1]*v[:,2]/foot
 else:
    foot=v[:,2]
    share=.3125*(1-w)
    cx=cop[:,0]-share*x[:,10,0]
    cy=cop[:,1]-.56*(1-2*share)
 press=np.maximum(share,1-share)*foot/((3.10-2*abs(cx))*(1.07-2*abs(cy)))
 moments=[]
 for i,ratio in enumerate([share,1-share]):
    k=8+9*i
    grf=v.copy();grf[:,2]=foot;grf*=ratio[:,None]
    ground=arms[:,i,2].copy();ground[:,0]+=cx;ground[:,1]+=cy;ground[:,2]=0
    for j in range(3):
        center=arms[:,i,j]
        ix=[a+k for a in ([0,1,2,3] if j==0 else [1,2,3] if j==1 else ([2,3] if i==0 else [2]))]
        moment=np.cross(ground-center,grf)-np.cross(x[:,ix]-center[:,None],f[:,ix]).sum(1)
        moments.append(moment[:,1])
    for j in [3,4]:
        center=arms[:,i,j]
        ix=slice(k+(5 if j==3 else 7),k+9)
        moment=np.cross(arms[:,i,7]-center,hand[:,None]*Z)-np.cross(x[:,ix]-center[:,None],f[:,ix]).sum(1)
        moments.append(moment[:,1])
 print('pressure all',press.max(),'moments',np.max(abs(np.array(moments)),axis=1).round(1))
 np.savetxt('results/'+('up' if rise else 'over')+'_torque.csv',np.c_[t,np.array(moments).T,share,cy],delimiter=',',header='t,Rhip,Rknee,Rankle,Rshoulder,Relbow,Lhip,Lknee,Lankle,Lshoulder,Lelbow,right_fraction,dy_cop',comments='',fmt='%.6f')
 np.savetxt('results/'+('rise' if rise else 'step')+'.csv',np.c_[t,off,cop,v,hand,cx,press,reach],header='t,dx,dy,copX,copY,Fx,Fy,Fz,hand_kN,cx,pressure_kPa,reachR,reachL',delimiter=',',comments='',fmt='%.8f')
if __name__=='__main__':
 solve(True);solve(False)
