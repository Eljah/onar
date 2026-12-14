from model import *
def gaps(t):
 H,D,N,arms,T,U,F,*_=pose(t)
 u=np.linspace(0,length,251)
 p=T+U*u[:,None]
 def box(c,dims):
    v=(p-c)@np.array([N,Y,D]).T
    return min(np.linalg.norm(np.maximum(0,abs(v)-.5*np.array(dims)),axis=1)-rad(u))
 def seg(a,b,thick):
    k=np.clip((p-a)@(b-a)/np.sum((b-a)**2),0,1)
    return np.min(np.linalg.norm(p-a-k[:,None]*(b-a),axis=1)-rad(u)-thick)
 return [t,box(H+1.9*D-.10*N,[1.7,1.58,3.3]),box(H+4.175*D,[1.21,1.16,1.55]),min(seg(arm[0],arm[1],.34) for arm in arms),min(seg(arm[1],arm[2],.32) for arm in arms),seg(V(2.06,0,0),V(2.06,0,.19),.09)]
if __name__=='__main__':
 a=np.array([gaps(t) for t in np.arange(18,73.01,.05)])
 for i in range(1,6):print(i,a[a[:,i].argmin()])
