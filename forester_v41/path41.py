from static41 import *
a=10
P,J,K,D,q=state(a)
d,k,h=target(a)
def angles(v):
 x,y,z=unit(v)@P.T.T
 return np.degrees([np.arctan2(x,z),np.arcsin(y)])
def direction(t,b):
 t,b=np.radians([t,b])
 return np.c_[np.sin(t)*np.cos(b),np.sin(b),np.cos(t)*np.cos(b)]@P.T
def path(way,i=0,n=40):
 w=np.vstack([[*angles(K[0]-J[0]),*angles(D[0]-K[0])],way,[*angles(k[i]-J[0]),*angles(d[i]-k[i])]])
 u=np.vstack([np.linspace(x,y,n,endpoint=False) for x,y in zip(w,w[1:])]+[w[-1:]])
 e=J[0]+1.85*direction(*u[:,:2].T);f=e+1.95*direction(*u[:,2:].T)
 return u,e,f
def check(e,f,n=80):
 j=P.local(np.broadcast_to(J[0],e.shape));m=P.local(e);r=P.local(f)
 E=np.tile(K,(len(e),1,1));F=np.tile(D,(len(e),1,1));E[:,0]=e;F[:,0]=f
 return np.c_[1.36-abs(e[:,0]),1.02-abs(f[:,0]),e[:,1]-.14,f[:,1]-.48,sample(j,m,.14,n),sample(m,r,.14,n),gap(r)-.48,cross(dict(J=J,K=E,D=F)),norm(e-D[1])-.62,norm(f-D[1])-.96]
if __name__=='__main__':
 w=[[50,-41,-10,-45],[90,-43,-15,-45],[135,-35,-20,-45],[145,0,-20,0]]
 u,e,f=path(w);g=check(e,f)
 print(u[::40]);print(g.min(0),g.argmin(0));print(np.c_[e,f,g[:,[1,4,5,6,7]]][::20].round(2))
