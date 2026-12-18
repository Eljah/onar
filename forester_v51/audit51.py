from test51 import *
def path():
 yield 0,0,0,A,V
 for a,b,v in motion(8):yield 1,0,0,A,v
 for yaw in np.linspace(0,13,27):
    d,Q,v=rotating(yaw)
    yield 2,yaw,d,Q,v
def audit():
 seq=list(path());u=np.array([s[-1] for s in seq])
 assert np.max(abs(u[0]-origin))<1e-6 and np.max(abs(u[:,2,1:]-V[2,1:]))<1e-7
 assert np.max(abs(u[65]-u[66]))<1e-6
 assert np.max(abs(norm(np.diff(u,axis=1))-[[1.85,1.85,2.5,2.5],[1.95,1.95,2.5,2.5]]))<1e-7
 cr=cross(dict(J=u[:,0],K=u[:,1],D=u[:,2]))
 rows=[];comp=[]
 for i,(p,yaw,d,Q,v) in enumerate(seq):
    cg,_=mass(Q,v)
    f=load(Q,v,k=7 if p else 9)
    assert np.isfinite(f).all() and max(solve49.ratios)<1 and (p==0 or abs(f[3])<1e-7),(i,f)
    force=solve49.forces
    gravity=G*(M*centre-350*seatLocal)@Q.T+((v[:,:2]-Q.o)*wt[:,:2,None]).sum((0,1))
    reaction=np.cross(v[2,:2]-[0,.48,0]-Q.o,force[2:4]).sum(0)
    torque=-(reaction+np.cross(gravity,[0,-1,0]))
    body=min(geom51(Q,v,d))
    other=[0,min(clearance(Q.local(v[2,:2]),A.local(v[2,:2])))-.48,0,(1.5-abs(v[:,:,0])-[[.14,.14,.32,.32],[.14,.14,.32,.32],[.48,.48,.37,.37]]).min()]
    edge=min(other[3],wall(Q)[0])
    floor=min(clearance46(Q,['seat'])[0],A.world(P)[1],v[2,0,1]-.48,min(v[1,:2,1])-.14)
    leg=min(norm(v[2,0]-v[b,j]-np.linspace(0,1,201)[:,None]*(v[b+1,j]-v[b,j])).min()-.48-.32-.00625 for j in [2,3] for b in [0,1])
    foot=min(norm(np.maximum(0,abs(v[2,0]-v[2,j]+[0,.25,0])-[.37,.25,1.55]))-.48 for j in [2,3])
    assert min(body,other[1],edge,cr[i],leg,foot)>0 and floor>=-1e-7,(i,body,other,edge,cr[i],leg,foot,floor)
    rows.append([i,p,yaw,d,getattr(Q,'roll',0) if p==2 else 0,cg[2]+1.36,*f[3:7],max(solve49.ratios),*torque,norm(torque),body,other[1],edge,cr[i],floor,leg,foot,*solve49.ratios])
    if i%16==1 or i==len(seq)-1:
        comp.append([i,*[load(Q,v,m)[0] for m in [.25,.49,.51,.60]]])
        print(i,rows[-1][10],edge,flush=True)
 save('path',rows,'index,phase,yaw,bend,roll,outside,W1,W2,F1,F2,peak,Tx,Ty,Tz,Tnorm,body,wrist,edge,links,floor,wristLeg,wristFoot,shoulder1,elbow1,shoulder2,elbow2,hip1,knee1,ankle1,hip2,knee2,ankle2')
 save('points',u.reshape(len(u),-1),','.join(f'{i}{j}{k}' for i in ('base','mid','end') for j in range(4) for k in 'xyz'))
 save('friction',comp,'index,mu025,mu049,mu051,mu060')
if __name__=='__main__':audit()
