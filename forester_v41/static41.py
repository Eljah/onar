from motion import *
def lp(P,J,K,D,q,body=None,up=False,width=.37,dual=False,free=None):
 if body is None:body=J[1]
 w0,w1,w2=[q[t][:,None] for t in ('w0','w1','w2')]
 cg=((P.world(centre)*sum(basekg)+getattr(P,"delta",0))*G+(J*w0+K*w1+D*w2).sum(0))/W
 corners=np.array([[x,0,z] for x in (-width,width) for z in (-1.55,1.55)])
 pts=np.vstack([body,D[:2],D[2]+corners,D[3]+corners])
 if dual:pts[1]=J[1]
 A=np.vstack([np.ones(11),pts[:,[0,2]].T])
 rows=[];rhs=[]
 angle=np.arange(48)*2*np.pi/48
 dirs=np.c_[np.cos(angle),np.sin(angle)]
 for j,sl in enumerate([slice(1,2),slice(2,3),slice(3,7),slice(7,11)]):
    if dual and j==0:continue
    for L,cap in [(J,68.937 if j<2 else 356.07),(K,q['limits'][0,j]),(D,111.666)]:
        if L is D and j<2:continue
        mat=np.zeros((48,11));mat[:,sl]=dirs@(pts[sl]-L[j])[:,[0,2]].T
        wt=np.zeros(48) if L is D else dirs@((K[j]-L[j])*w1[j]+(D[j]-L[j])*w2[j])[[0,2]]
        rows.extend(mat);rhs.extend(cap*np.cos(np.pi/48)+wt)
 bnds=[(0,None)]*11
 if not up and not dual:bnds[1]=(0,0)
 if free!=None:
    for idx in [[1],[2],list(range(3,7)),list(range(7,11))][free]:bnds[idx]=(0,0)
 r=linprog(np.eye(11)[0],rows,rhs,A,W*np.r_[1,cg[[0,2]]],bounds=bnds)
 if not r.success:return np.full(5,np.nan)
 assert max(abs(A@r.x-W*np.r_[1,cg[[0,2]]]))<1e-6
 return np.r_[r.x[:3],r.x[3:7].sum(),r.x[7:].sum()]
if __name__=='__main__':
 for a in [0,3,5,8,10,12,15]:
    P,J,K,D,q=state(a);print(a,lp(P,J,K,D,q),lp(P,J,K,D,q,width=0))
    d,k,h=target(a)
    if len(h):
        D[0]=d[0];K[0]=k[0];print('  ',lp(P,J,K,D,q,up=True))
