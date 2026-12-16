PHASE=13
from hip import *
import csv
def norm(x):return np.linalg.norm(x,axis=-1)
def unitv(x):return x/norm(x)[...,None]
def solve(period=1.0,speed=1.5,h=5.05,transfer=.19,lift=.08,load=0,steps=18,N=100,extra=420,grade=0,ballast=1500,split=False,level=True,offset=0,pitch=8,forcekit=True):
    dt=period/N; t=np.arange(-2*N,(steps+2)*N+1)*dt; n=len(t)
    def acc(x):return np.diff(np.pad(x,[(1,1)]+[(0,0)]*(x.ndim-1),mode='edge'),n=2,axis=0)/dt**2
    def vel(x):return np.gradient(x,dt,axis=0)
    L=period*speed; A=np.tile(np.array([[0,-.56,.5],[0,.56,.5]]),(n,1,1));w=np.full(n,.5)
    for j in range(steps):
        u=t/period-j;i=j%2
        v=r(u,transfer/2,1-transfer/2)
        A[:,i,0]+=v*L*(1 if j in [0,steps-1] else 2)
        A[:,i,2]+=lift*4*v*(1-v)
        w+=(i-.5)*(r(u,-transfer/2,transfer/2)-r(u,1-transfer/2,1+transfer/2))
    W=np.stack([w,1-w],axis=1)
    target=(W[:,:,None]*A).sum(1)[:,:2]
    target[:,0]+=offset
    H=np.c_[A[:,:,0].mean(1)+.35,np.zeros(n),np.full(n,h)]
    tmp=walking_pose(load,radians(pitch));parts=masses(tmp)
    m=np.array([z[0] for z in parts]+[load],float)
    m[[10,19]]+=extra; m[0]+=ballast
    rel=np.array([z[1]-tmp[0] for z in parts]+[tmp[4]+3.618*Z-tmp[0]])
    from pack import boxes
    m[7]=0;m[0]-=1006
    rel=np.vstack([rel,[row[2]*tmp[2]+row[3]*Y+row[4]*tmp[1] for row in boxes]])
    m=np.r_[m,[row[1] for row in boxes]]
    upper=np.r_[1:8,12:17,21:len(m)]
    angle=radians(grade if level else 0)
    rot=np.array([[1,0,0],[0,cos(angle),-sin(angle)],[0,sin(angle),cos(angle)]])
    rel[upper]=rel[upper]@rot.T
    k=5.4/9.81/dt**2
    band=np.tile(np.array([-k,1+2*k,-k])[:,None],(1,n));band[1,[0,-1]]-=k
    gravity=9.81*V(0,-sin(radians(grade)),cos(radians(grade)))
    for it in range(9):
        B=H[:,None,:]+np.array([-.43,.43])[None,:,None]*Y
        d=B-A
        axis=unitv(np.cross(d,X))
        K=(A+B)*.5+unitv(np.cross(axis,d))*np.sqrt(np.maximum(0,6.25-norm(d)**2/4))[...,None]
        x=H[:,None,:]+rel
        for i in range(2):
            j=8+9*i
            x[:,j]=(B[:,i]+K[:,i])/2;x[:,j+1]=(A[:,i]+K[:,i])/2
            x[:,j+2]=A[:,i]-.3*Z
            x[:,j+3]=A[:,i]+(V(1.67,.035,-.31) if i==0 else .44*(K[:,i]-A[:,i]))
        f=(acc(x)+gravity)*m[None,:,None]*.001
        V0=f.sum(1)
        cop=(x[:,:,:2]*f[:,:,2:]-x[:,:,2:]*f[:,:,:2]).sum(1)/V0[:,2:]
        err=cop-target
        if it<8:H[:,:2]-=.97*solve_banded((1,1),band,err)
    err[:,0]+=offset
    ground=A.copy();ground[:,:,:2]+=err[:,None,:];ground[:,:,2]=0
    g=V0[:,None,:]*W[:,:,None]
    free=(np.cross(x,f).sum(1)-np.cross(ground,g).sum(1))[:,2]
    pressure=W.max(1)*V0[:,2]/np.prod([3.1,1.07]-2*abs(err),axis=1)
    mu=norm(V0[:,:2])/V0[:,2]+abs(free)/(.9*V0[:,2])
    def torque(j,O,pos):
        sl=slice(8+9*j+pos,8+9*j+(3 if j==1 and pos==2 else 4))
        return W[:,j,None]*free[:,None]*Z+np.cross(ground[:,j]-O,g[:,j])-np.cross(x[:,sl]-O[:,None],f[:,sl]).sum(1)
    def crank(q,T,bore,rod,rad,base):
        length=np.hypot(base+rad*np.sin(q),rad*(np.cos(q)-1))
        arm=rad*(base*np.cos(q)+rad*np.sin(q))/length
        return cylinder(length,-1.25*T/arm,bore,rod)
    def cylinder(length,F,bore,rod):
        a=pi*bore**2/4;b=a-pi*rod**2/4
        v=vel(length);aa=np.where(F>=0,a,b)
        return (abs(F)*.001/.90+.8*(a+b-aa))/aa,abs(v)*np.where(v>0,a,b)*60000/.96
    def rack(q,T,liters):
        return abs(T)*1.25/(liters*.88)+.8,abs(vel(q))*liters*60/.95
    results=[]
    for j in range(2):
        y=axis[:,j];b=B[:,j];a=A[:,j];knee=K[:,j]
        roll=np.arctan2(y[:,2],y[:,1])
        theta=lambda d:np.arctan2(d[:,0],np.hypot(d[:,1],d[:,2]))
        hip=theta(b-knee);ank=theta(knee-a);flex=ank-hip
        T=torque(j,b,0);R=torque(j,knee,1);S=torque(j,a,2)
        Th=dot(T,y);Tr=T[:,0];Tk=dot(R,y);Ta=dot(S,y);Ts=S[:,0]
        l=np.sqrt(2.08**2+.53**2+2*2.08*.53*np.cos(flex+np.deg2rad(PHASE)))
        arm=2.08*.53*np.sin(flex+np.deg2rad(PHASE))/l
        # positive external knee moment about +y requires extension
        P,Q=np.array([rack(hip,Th,14.18*((200/190)**2 if forcekit else 1)),crank(roll,Tr,.18,.1,.38,.82),cylinder(l,1.25*Tk/arm,.24 if forcekit else .22,.13),rack(ank,Ta,pi*.14**2/4*.32*1000),crank(roll,-Ts,.10,.06,.24,.45)]).transpose(1,2,0)
        if split:
            half=abs(Th)<104
            P[half,0]=.8+2*(P[half,0]-.8);Q[half,0]*=.5
        yaw=dot(T,np.tile(Z,(n,1)));powr=np.c_[-Th*vel(hip),-Tr*vel(roll),-Tk*vel(flex),Ta*vel(ank),Ts*vel(roll)]
        results.append((np.c_[hip,roll,flex,ank,l,yaw],np.c_[Th,Tr,Tk,Ta,Ts],P,Q,powr))
    q,T,p,Q,power=[np.stack(v,axis=1) for v in zip(*results)]
    flow=Q.sum((1,2));pres=p.max((1,2))+1.5
    clearance=1.5-1.125-abs(H[:,1])
    return locals().copy()
def report(a):
    q=a['q'];T=a['T']
    return np.round([a['period'],a['speed'],a['h'],a['transfer'],a['pressure'].max(),a['mu'].max(),a['clearance'].min(),5-norm(a['d']).max(),q[:,:,4].min(),q[:,:,4].max(),*np.max(abs(T),axis=(0,1)),*a['p'].max((0,1)),a['flow'].max(),a['flow'].mean(),max(a['flow']*a['pres']/60)],3)
from math import radians
if __name__=='__main__':
 for period in [.72,.88,1.,1.1,1.2]:
    print(report(solve(period)))
