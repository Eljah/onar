from join52 import *
def path():
 for i,(f,n) in enumerate([(down,40),(upArm,80),(bend,60),(up,40)]):
    for t in np.linspace(0,1,n+1):yield i,t,f(t)
def audit():
 seq=list(path());v=np.array([s[2][2] for s in seq])
 target=np.loadtxt(root/'forester_v50/points.csv',delimiter=',',skiprows=1)[0].reshape(3,4,3)
 print('ends',np.max(abs(v[0]-v0)),np.max(abs(v[-1]-target)),flush=True)
 assert max(np.max(abs(v[0]-v0)),np.max(abs(v[-1]-target)))<1e-6
 assert np.max(abs(v[:,2,2:]-v0[2,2:]))<1e-7
 assert np.max(abs(norm(np.diff(v,axis=1))-[[1.85,1.85,2.5,2.5],[1.95,1.95,2.5,2.5]]))<1e-7
 crossgap=cross(dict(J=v[:,0],K=v[:,1],D=v[:,2]))
 rows=[];forces=[];compare=[]
 for i,(p,t,s) in enumerate(seq):
    Q,L,u,d,c,g=s
    if i and seq[i-1][0]!=p:assert np.max(abs(u-v[i-1]))<1e-7
    assert g and min(u[1,2:,1]-u[2,2:,1])>=2.5*np.cos(np.radians(51))
    k=L.local(u[1,2])-L.local(u[0,2]);hip=np.degrees(np.arctan2(-k[0],-k[2]))
    assert -168.66<=hip<=20.55 and cylinder(norm(u[0,2]-u[2,2]))>=1.61
    seat=L.world(P);low=clearance46(Q,['seat'])[0]
    assert min(seat[1],low,min(u[2,:2,1])-.48,min(u[1,:2,1])-.14)>=-1e-7
    if p in [1,2]:assert norm(seat-start[1].world(P))<1e-7
    if p==0:assert norm(u[2,1]-D)<1e-7
    gaps=gaps52(s)
    armleg=10.;foot=10.
    for j in [2,3]:
        f=u[2,j]-[0,.25,0]
        for l in range(4):
            if l==j:continue
            for b in [0,1]:
                seg=u[b,l]+np.linspace(0,1,201)[:,None]*(u[b+1,l]-u[b,l])
                foot=min(foot,norm(np.maximum(0,abs(seg-f)-[.37,.25,1.55])).min()-(.14 if l<2 else .32)-.00625)
        for n,m,x,y,z,w1,h,l in boxes+extra:
            T=L if n=='seat' else Q
            foot=min(foot,norm(np.maximum(0,abs(T.world(np.array([x,y,z]))-f)-np.array([w1,h,l])@abs(T.T)/2-[.37,.25,1.55])))
        for wrist in u[2,:2]:
            foot=min(foot,norm(np.maximum(0,abs(wrist-f)-[.37,.25,1.55]))-.48)
            for b in [0,1]:
                seg=u[b,j]+np.linspace(0,1,201)[:,None]*(u[b+1,j]-u[b,j])
                armleg=min(armleg,norm(seg-wrist).min()-.80625)
    checks=[*gaps,crossgap[i],armleg,foot,wall(Q)[0]]
    assert min(checks)>0,(i,checks)
    def solve(mu):return run(s,7 if p==0 else 10,mu,p in [1,2])
    res=solve(.51);r=solve49.forces.copy();ratios=solve49.ratios.copy()
    assert np.isfinite(res).all() and max(ratios)<1 and max(abs(res[1:4]))<1e-7,(i,res)
    if p:assert res[4]<1e-7
    if p in [0,3]:assert res[7]<1e-7
    gravity=G*(M*centre-350*seatLocal)@Q.T+((u[:,:2]-Q.o)*wt[:,:2,None]).sum((0,1))
    reaction=np.cross(u[2,:2]-[0,.48,0]-Q.o,r[2:4]).sum(0)
    torque=-(reaction+np.cross(gravity,[0,-1,0]))
    cg=(G*((M*centre-350*seatLocal)@Q.T+350*seatLocal@L.T)+G*M*Q.o+(u*wt[:,:,None]).sum((0,1)))/W
    rows.append([p,t,*Q.o[1:],np.degrees(np.arctan2(L.T[2,1],L.T[2,2])),d,seat[1],cg[2],*res[3:8],max(ratios),norm(torque),*torque,*checks,*ratios,hip])
    forces.append(r.ravel())
    if i%20==0 or i in [41,122,182,183,223]:
        compare.append([i,*[solve(mu)[0] for mu in [.25,.35,.49,.51]]])
        print(i,round(max(ratios),3),round(min(checks),4),flush=True)
 save('bridge',rows,'phase,t,hipY,hipZ,pelvis,bend,seatGap,cgZ,W1,W2,F1,F2,seat,peak,waist,Tx,Ty,Tz,arm1,arm2,leg1,leg2,edge,wrist,cross,wristLeg,foot,wall,shoulder1,elbow1,shoulder2,elbow2,hip1,knee1,ankle1,hip2,knee2,ankle2,hipAngle')
 save('points',v.reshape(len(v),-1),','.join(f'{x}{j}{k}' for x in ('base','mid','end') for j in range(4) for k in 'xyz'))
 save('forces',forces,','.join(f'contact{j}{k}' for j in range(16) for k in 'xyz'))
 save('friction',compare,'index,mu025,mu035,mu049,mu051')
if __name__=='__main__':audit()
