from audit42 import *
def friction(P,J,K,D,q,B,mu=.6,ratio=None):
 # Variables N,T_x,T_z at body, wrist, eight corners.
 C=np.array([[x,0,z] for x in (-.37,.37) for z in (-1.55,1.55)])
 pts=np.vstack([B,D[1],D[2]+C,D[3]+C]);pts[:,1]=0
 H=np.eye(30).reshape(10,3,30)[:,[1,0,2]]
 def moment(pos,forces):return np.cross(pos[:,None,:],forces.transpose(0,2,1)).sum(0).T
 w0,w1,w2=[q[t][:,None] for t in ('w0','w1','w2')]
 cg=((P.world(centre)*sum(basekg)+getattr(P,"delta",0))*G+(J*w0+K*w1+D*w2).sum(0))/W
 A=np.vstack([H.sum(0),moment(pts,H),H[0,2]])
 b=np.r_[0,W,0,np.cross(cg,[0,W,0]),0]
 if ratio is not None:
    A=np.vstack([A,H[0,0]+ratio*H[0,1]]);b=np.r_[b,0]
 R=[];rhs=[]
 for k in range(1,10):
    for t in np.arange(12)*np.pi/6:
        R.append(H[k,0]*np.cos(t)+H[k,2]*np.sin(t)-mu*np.cos(np.pi/12)*H[k,1]);rhs.append(0)
 limits=[]
 for j,sl in enumerate([slice(1,2),slice(2,6),slice(6,10)],1):
    for L,cap in [(J,68.937 if j==1 else 356.07),(K,q['limits'][0,j]),(D,111.666)]:
        if L is D and j==1:continue
        M=moment(pts[sl]-L[j],H[sl])
        wt=np.zeros(3) if L is D else np.cross((K[j]-L[j])*w1[j]+(D[j]-L[j])*w2[j],[0,1,0])
        limits.append((M,wt,cap))
        for u in np.vstack([np.eye(3),-np.eye(3)]):R.append(u@M);rhs.append(cap+u@wt)
 bounds=[(0,None),(None,0),(0,0)]+[(0,None),(None,None),(None,None)]*9
 for _ in range(40):
    r=linprog(H[0,0],R,rhs,A,b,bounds=bounds)
    if not r.success:return [np.nan]*3
    cuts=0
    for M,wt,cap in limits:
        v=M@r.x-wt
        if norm(v)>cap+1e-4:
            u=unit(v);R.append(u@M);rhs.append(cap+u@wt);cuts+=1
    if not cuts:return [-r.x[1],r.x[0],-r.x[1]/r.x[0]]
 raise RuntimeError()
def sweep():
 from contextlib import chdir
 with chdir(root/"forester_v41"):import audit41 as prev
 for a,v,j in prev.frames():
    if a>40:break
    if j not in (0,None) or a<4:continue
    _,_,q=prev.test(a,v)
    yield a,0 if j is None else 1,q,q['J'][1] if j is None else contact(q['P'])
 for a,v,j,pitch,t,rail in frames():
    if j or a==40:continue
    _,_,q=calc(a,v,None,pitch,t,rail)
    yield a,2 if rail or a>switch else 1,q,q['B42']
if __name__=='__main__':
 rows=[]
 for a,k,q,B in sweep():
    if abs(a-round(a))>.0001 and a not in [a0,switch]:continue
    args=(q['P'],q['J'],q['K'][0],q['D'][0],q,B)
    rows.append([a,k,*friction(*args),*[friction(*args,ratio=r)[0] for r in [.03,.10,.20]]])
 save('resistance',rows,'roll,support,maxDrag,normal,ratio,drag003,drag010,drag020')
 m=np.array(rows);print(m[np.nanargmin(m[:,4])],np.isfinite(m).sum(0))
