from base52 import *
def pose(y,z,yaw=13,alpha=138,beta=180):
 def reach(d,full=False):
    Q=torso(d,yaw);Q.o=np.array([0.,y,z])
    U=Q.world(A.local(V[0,1]));u=D[1:]-U[1:]
    l=norm(u);a=1.85**2-(1.347-U[0])**2;b=1.95**2-(1.347-D[0])**2
    if not full:return np.sqrt(a)+np.sqrt(b)-l-.005
    t=(a-b+l*l)/(2*l)
    k=np.r_[1.347,U[1:]+(u*t+np.array([-u[1],u[0]])*np.sqrt(max(0,a-t*t)))/l]
    return Q,k
 d=brentq(reach,-4,70);Q,k=reach(d,True)
 L=copy(A);L.o=Q.o.copy();L.local=lambda x:(x-L.o)@L.T.T
 L.Js=L.world(A.local(V[0]))
 v=V.copy();v[0]=L.Js;v[0,:2]=Q.world(A.local(V[0,:2]));v[1,1]=k
 v=arm(v,0,alpha,beta);caps=[];ok=True
 for i in [2,3]:
    K,g,c=joints(L,i,v[2,i:i+1],np.array([np.pi]))
    ok&=g[0];v[1,i]=K[0];caps.append(c[0])
 Q.Js=v[0]
 return Q,L,v,d,caps,ok
def test(s,mu=.51,k=7):
 Q,L,v,d,c,g=s
 prev=centre.copy()
 try:
    centre[:]+=350/M*(Q.local(L.world(seatLocal))-seatLocal)
    return effort((Q,v,c,g),k,mu)
 finally:centre[:]=prev
def loc(y,add=0):
 return max(z0,F[2]+np.sqrt(max(0,rmin*rmin-.48**2-(y-.5)**2))+.012)+add
if __name__=='__main__':
 for y in np.linspace(y0,y0-A.world(P)[1],8):
    for add in [0,.25,.55]:
        s=pose(y,loc(y,add));Q,L,v,d,c,g=s
        print(round(y,2),round(Q.o[2],2),round(d,2),g,np.round([wall(Q)[0],gaps(Q,v,d)[3],test(s)[0],test(s)[4],clearance46(Q,['seat'])[0]],3),flush=True)
