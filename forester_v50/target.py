from waist import *
def model(d,phi=0,psi=0):
 Q=copy(A)
 a=np.radians(angle+d)
 Q.T=np.array([[0,np.cos(a),-np.sin(a)],[1.,0,0],[0,np.sin(a),np.cos(a)]])
 Q.local=lambda p:(p-Q.o)@Q.T.T
 v=V.copy();v[0,:2]=Q.world(A.local(V[0,:2]))
 for i,(l,e) in enumerate([(1.85,phi),(1.95,psi)]):
    v[i+1,:2]=v[i,:2]+l*np.array([0,np.sin(np.radians(e)),-np.cos(np.radians(e))])
 return Q,v
def mass(Q,v):
 offset=350*(A.world(seatLocal)-Q.world(seatLocal))
 cg=(G*(M*Q.world(centre)+offset)+(wt[:,:,None]*v).sum((0,1)))/W
 T=(W*(cg[2]-z0)-wt[:,2:].flatten()@(v[:,2:,2]-z0).flatten()-350*G*(A.world(seatLocal)[2]-z0))
 return cg,T
def links(Q,v):
 l=Q.local(v)[None];k=A.local(v)[None]
 return [float(both(l[:,:,i:i+1],k[:,:,i:i+1],0,b,240)[0]-(0 if i<2 else .18)) for i in (0,2) for b in (0,1)]
def static(Q,v):
 old=centre.copy()
 try:
    centre[:]+=350/M*(Q.local(A.world(seatLocal))-seatLocal)
    return effort((Q,v,C,True),10)
 finally:centre[:]=old
if __name__=='__main__':
 for d in [20,27,30,35,40,42,44,45,50,55,60]:
    Q,v=model(d)
    print(d,np.round(links(Q,v),3),round(mass(Q,v)[1],1),round(static(Q,v)[0],3),solve49.ratios.round(2),flush=True)
