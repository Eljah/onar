from mechanics import *
def fit(v,cap,mode='lift',mu=.5,free=-1):
 J,K,D=v
 cg=(P.world(centre)+J[2]-P.Js[2])*sum(basekg)*G
 weights=np.repeat(w,2,axis=1)
 cg=(cg+(weights[:,:,None]*v).sum((0,1)))/W
 # two elbows and palms, 4 corners per sole, four support points on rails
 C=np.array([[x,0,z] for x in (-.37,.37) for z in (-1.55,1.55)])
 pts=np.vstack([K[:2],D[:2],D[2]+C,D[3]+C,J[2]+[.43,0,0]+np.array([[x,0,z] for x in (-.56,.56) for z in (.39,4.97)])])
 pts[:,1]=0
 I=np.eye(49);H=I[:-1].reshape(16,3,49)[:,[1,0,2]]
 def moment(pos,forces):return np.cross(pos[:,None,:],forces.transpose(0,2,1)).sum(0).T
 A=np.vstack([H.sum(0),moment(pts,H)])
 b=np.r_[0,W,0,np.cross(cg,[0,W,0])]
 R=[];rhs=[];bounds=[]
 for k in range(16):
    inactive=(free==6 and k<2) or (free in (4,5) and k==free-4) or (mode=='prep' and k<12) or (mode=='lift' and k>=12) or (k in (free,free+2) and free in (0,1)) or (free in (2,3) and 4*(free-1)<=k<4*free)
    if inactive:bounds.extend([(0,0)]*3);continue
    bounds.extend([(0,None)]+[(None,None)]*2)
    for t in np.arange(12)*np.pi/6:
        R.append(H[k,0]*np.cos(t)+H[k,2]*np.sin(t)-mu*np.cos(np.pi/12)*H[k,1]);rhs.append(0)
 limits=[]
 for j,sl in enumerate([[0,2],[1,3],list(range(4,8)),list(range(8,12))]):
    for i,limit in enumerate(([68.937,49.851] if j<2 else [356.07,cap[j-2],111.666])):
        indices=sl[1:] if j<2 and i==1 else sl
        L=v[i,j];M=moment(pts[indices]-L,H[indices])
        wt=np.cross(((v[i+1:,j]-L)*weights[i+1:,j,None]).sum(0),[0,1,0])
        limits.append((M,wt,limit))
        for u in np.vstack([np.eye(3),-np.eye(3)]):R.append(u@M-limit*I[-1]);rhs.append(u@wt)
 for _ in range(60):
    r=linprog(I[-1],R,rhs,A,b,bounds=bounds+[(0,None)])
    if not r.success:return np.full(10,np.nan)
    cuts=0
    for M,wt,lim in limits:
        value=M@r.x-wt
        if norm(value)>lim*r.x[-1]+.0001:
            u=unit(value);R.append(u@M-lim*I[-1]);rhs.append(u@wt);cuts+=1
    if not cuts:
        f=(H@r.x);n=f[:,1]
        assert np.max(abs(A@r.x-b))<1e-5
        return np.r_[r.x[-1],n[:4],n[4:8].sum(),n[8:12].sum(),n[12:].sum(),max(norm(f[:,[0,2]])/np.maximum(n,1e-6)),max(abs(f[:2,2]))]
 raise RuntimeError()
def make(beta):
 Q,A=lift(beta,0)
 v=start.copy();v[:,1]=A;v[:,0]=A*[-1,1,1];g=True;caps=[]
 for j,h in [(2,3.05),(3,p[3,3])]:
    k,ok,cap=joints(Q,j,v[2,j:j+1],np.array([h]))
    v[0,j]=Q.Js[j];v[1,j]=k[0];g&=ok[0];caps.append(cap[0])
 return Q,v,caps,g
if __name__=='__main__':
 for b in (beta0,30,28,26,25,24):
    Q,v,c,g=make(b);print(b,g,np.max(abs(v[:,2:]-start[:,2:])),fit(v,c).round(3))
 print(fit(start,[350,350],'prep'))
