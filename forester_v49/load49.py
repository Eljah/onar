from pose49 import *
def solve49(Q,v,cap,mode='lift',mu=.5,free=-1,minfoot=0,railLoad=0,dx=0,dz=0,point=None,elbow=49.851,pair=False):
 J,K,D=v
 cg=Q.world(centre)*sum(basekg)*G
 weights=np.repeat(w,2,axis=1)
 cg=(cg+(weights[:,:,None]*v).sum((0,1)))/W
 # two elbows and palms, 4 corners per sole, four support points on rails
 C=np.array([[x,0,z] for x in (-.37,.37) for z in (-1.55,1.55)])
 pts=np.vstack([K[:2],D[:2],D[2]+C,D[3]+C,J[2]+[.43,0,0]+np.array([[x,0,z] for x in (-.56,.56) for z in (.39,4.97)])])
 if mode=="rail":pts[12]=Q.world(np.array([-2.045,-.56,.39]) if point is None else point);assert abs(pts[12,1])<1e-7
 pts[2:4,2]-=dz;pts[2:4,0]+=np.array([-1,1])*dx
 if pair and mode=="rail":pts[13]=Q.world(point*[1,-1,1]);assert abs(pts[13,1])<1e-6
 pts[:,1]=0
 I=np.eye(49);H=I[:-1].reshape(16,3,49)[:,[1,0,2]]
 def moment(pos,forces):return np.cross(pos[:,None,:],forces.transpose(0,2,1)).sum(0).T
 A=np.vstack([H.sum(0),moment(pts,H)])
 b=np.r_[0,W,0,np.cross(cg,[0,W,0])]
 R=[];rhs=[];bounds=[]
 for k in range(16):
    inactive=(free==10 and k<4) or (free in (2,3) and k<2) or (free==9 and (k<2 or k>=12)) or (free in [7,8] and k in (0,1,free-5)) or (mode=="rail" and k>12+int(pair)) or (free==6 and k<2) or (free in (4,5) and k==free-4) or (mode=='prep' and k<12) or (mode=='lift' and k>=12) or (k in (free,free+2) and free in (0,1)) or (free in (2,3) and 4*(free-1)<=k<4*free)
    if inactive:bounds.extend([(0,0)]*3);continue
    bounds.extend([(0,None)]+[(None,None)]*2)
    for t in np.arange(12)*np.pi/6:
        R.append(H[k,0]*np.cos(t)+H[k,2]*np.sin(t)-mu*np.cos(np.pi/12)*H[k,1]);rhs.append(0)
 for j,sl in enumerate([slice(4,8),slice(8,12)],2):
    if j==free:continue
    R.append(-H[sl,1].sum(0));rhs.append(-minfoot)
 if mode=="rail" and railLoad:R.append(-H[12:14,1].sum(0));rhs.append(-railLoad)
 limits=[]
 for j,sl in enumerate([[0,2],[1,3],list(range(4,8)),list(range(8,12))]):
    for i,limit in enumerate(([68.937,elbow] if j<2 else [356.07,cap[j-2],111.666])):
        indices=sl[1:] if j<2 and i==1 else sl
        L=v[i,j];M=moment(pts[indices]-L,H[indices])
        wt=np.cross(((v[i+1:,j]-L)*weights[i+1:,j,None]).sum(0),[0,1,0])
        limits.append((M,wt,limit))
        for u in np.vstack([np.eye(3),-np.eye(3)]):R.append(u@M-limit*I[-1]);rhs.append(u@wt)
 for _ in range(120):
    r=linprog(I[-1],R,rhs,A,b,options={"threads":1},bounds=bounds+[(0,None)])
    if not r.success:return np.full(10,np.nan)
    cuts=0
    for M,wt,lim in limits:
        value=M@r.x-wt
        if norm(value)>lim*r.x[-1]+.001:
            u=unit(value);R.append(u@M-lim*I[-1]);rhs.append(u@wt);cuts+=1
    if not cuts:
        f=(H@r.x);n=f[:,1]
        assert np.max(abs(A@r.x-b))<1e-5
        ratios=np.array([norm(M@r.x-wt)/lim for M,wt,lim in limits]);solve49.ratios=ratios;solve49.forces=f
        return np.r_[r.x[-1],n[:4],n[4:8].sum(),n[8:12].sum(),n[12:].sum(),max(norm(f[:,[0,2]])/np.maximum(n,1e-6)),max(abs(f[:2,2]))]
 raise RuntimeError()
