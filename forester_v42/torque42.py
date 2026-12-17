from audit42 import *
def torque(P,J,K,D,q,body=None,up=False,width=.37,dual=False,free=None):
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
 # Balance of torques about the rotating waist axis in the pelvic subassembly.
 lever=pts[:,0]-P.axis[0];lever[:3]=0
 gravity=G*(basekg[-5:-2]@(X[-3:]-.6))*P.L[0,0]
 for V,w in [(J,w0),(K,w1),(D,w2)]:gravity+=w[2:,0]@(V[2:,0]-P.axis[0])
 vals=[]
 for f in [lever,-lever]:
    r=linprog(f,rows,rhs,A,W*np.r_[1,cg[[0,2]]],bounds=bnds)
    assert r.success
    vals.append((lever@r.x-gravity)*P.T[2,2])
 return [*vals,max(0,vals[0],-vals[1])]
if __name__=='__main__':
 from contextlib import chdir
 with chdir(root/'forester_v41'):import audit41 as prev
 rows=[]
 for a,v,j in prev.frames():
    if a>40:break
    _,_,q=prev.test(a,v);P=q['P']
    rows.append([a,j or 0,*torque(P,q['J'],q['K'][0],q['D'][0],q,None if j in (None,1) else contact(P),dual=j in (2,3),free=j or None)])
 for a,v,j,pitch,t,rail in frames():
    _,_,q=calc(a,v,None,pitch,t,rail)
    rows.append([a,j,*torque(q['P'],q['J'],q['K'][0],q['D'][0],q,q['B42'],free=j if j in (1,2) else None)])
 save('waist',rows,'roll,phase,min,max,minAbs')
 m=np.array(rows);print(len(rows),m[m[:,4].argmax()],m[-906:][m[-906:,4].argmax()])
