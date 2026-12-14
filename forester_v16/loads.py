from fold import *
def calc(tool=300,F=5,side=-1,pre=16,bias=0,length=2.1,dt=.05,mode='always'):
 t=np.linspace(0,28,round(28/dt)+1)
 ps,ang=zip(*(solve(x,length,side,pre,bias) for x in t))
 p=np.array(ps);S,E,P,Q,W,C=p.transpose(1,0,2)
 # midspan beams, end joints, and end-effector
 p[:,:,1]=[.94,1.155,1.26,1.04,.93,0]
 links=np.stack([(S+E)/2,E,(E+P)/2,P,(P+Q)/2,Q,(Q+W)/2,W,C],1)
 links[:,[0,2,4,6],1]=[.94,1.37,1.15,.93]
 mass=np.array([540,130,600,100,600,100,155,75,tool])
 acc=np.diff(np.pad(links,((1,1),(0,0),(0,0)),mode='edge'),n=2,axis=0)/dt**2
 force=(acc+9.81*Z)*mass[None,:,None]*.001
 active=(t>=15)&(t<=26)
 if mode=='taper':active=active*(np.maximum(0,(15.18-C[:,2])/6.65)**.5)
 force[:,-1,2]+=F*active
 # external +/-0.5kN in x
 a=np.unwrap(np.array(ang),axis=0)
 q=np.stack([a[:,0],a[:,1]-a[:,0],a[:,2],-a[:,2],-a[:,1]],1)
 q=np.unwrap(q,axis=0)
 omega=np.gradient(q,dt,axis=0)
 tau=[];bend=[]
 for k,i in enumerate([0,2,4,6,8]):
    o=p[:,k:k+1]
    M=np.cross(links[:,i:]-o,force[:,i:]).sum(1)
    tau.append(abs(M[:,1])+.5*abs(C[:,2]-o[:,0,2])*active)
    bend.append(abs(M[:,0]))
 tau=np.stack(tau,1);bend=np.stack(bend,1)
 return t,p,q,omega,tau,bend
if __name__=='__main__':
 for s in [-1,1]:
    for tool,F in [(300,0),(300,5),(770,5),(300,10)]:
        t,p,q,o,m,b=calc(tool,F,s)
        print(s,tool,F,'max',np.round(m.max(0),1),'design',np.round(1.5*m.max(0),1),'side',np.round(b.max(0),1))
    print('range',np.degrees(q.min(0)).round(1),np.degrees(q.max(0)).round(1),'vel',np.degrees(abs(o).max(0)).round())
