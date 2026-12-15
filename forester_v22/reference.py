from trials import *
def read(name):
 a=np.loadtxt('results/'+name+'.csv',delimiter=',',skiprows=1)
 t=a[:,0]
 if name=='balance':
    p=[pose(u,v) for u,v in zip(t,np.loadtxt('results/offset.csv',delimiter=','))]
    F=a[:,1:4];share=a[:,-1];cx=a[:,6];cy=a[:,7]
 else:
    rise=name=='rise'
    p=[state(u,rise,v) for u,v in zip(t,a[:,1:3])]
    F=a[:,5:8].copy();F[:,2]-=2*a[:,8];cx=a[:,9]
    share=t*0+.5 if rise else .3125*(1-r(t,0,1.75)+r(t,8.25,10))
    cy=a[:,4]-.56*(1-2*share)
 parts=[masses(q) for q in p];m=np.array([z[0] for z in parts[0]])
 X0=np.array([[b[1] for b in u] for u in parts])
 f=(np.diff(np.pad(X0,((1,1),(0,0),(0,0)),mode='edge'),n=2,axis=0)/dt**2+9.81*Z)*m[None,:,None]*.001
 for i,w in enumerate([share,1-share]):
    B,K,A=np.array([q[3][i][:3] for q in p]).transpose(1,0,2)
    g=A+np.c_[cx,cy,t*0];g[:,2]=0
    k=8+9*i; idx=slice(k+2,k+4-i)
    axis=np.cross(B-K,A-K);axis/=np.linalg.norm(axis,axis=1)[:,None]
    moment=np.cross(g-A,F*w[:,None])-np.cross(X0[:,idx]-A[:,None],f[:,idx]).sum(1)
    T=(moment*axis).sum(1)
    angle=np.arccos(((B-K)*(K-A)).sum(1)/6.25)
    yield name+str(i),t,B,K,A,-axis,angle,moment,F*w[:,None]-f[:,idx].sum(1),np.array([q[1] for q in p])
def data():
 for name in ['rise','step','balance']:yield from read(name)
from scipy.spatial.transform import Rotation
def frame(x,y,z):return np.stack([x,y,z],axis=-1)
def dot(x,y):return np.sum(x*y,axis=-1)
def angles(d,order):
 key,t,B,K,A,n,flex,M,G,D=d
 z=(B-K)/2.5;y=np.tile(Y,(len(t),1));x=np.cross(y,D)
 base=frame(x,y,D);thigh=frame(np.cross(n,z),n,z)
 rot=base.transpose(0,2,1)@thigh
 q=np.unwrap(Rotation.from_matrix(rot).as_euler(order),axis=0)
 q[:,order.index("Y")]-=2*pi*round(q[-1,order.index("Y")]/(2*pi))
 axes=[]
 for j,c in enumerate(order):
    axes.append(base[:,:,ord(c)-88])
    base=base@Rotation.from_euler(c,q[:,j,None]).as_matrix()
 assert np.max(abs(base-thigh))<1e-8
 return q,np.stack([dot(M,b) for b in axes],axis=1),np.stack(axes,axis=2)
if __name__=='__main__':
 for d in data():
    q,T,ax=angles(d,'ZXY');print(d[0],*[np.round(z,2) for z in [np.degrees(q.min(0)),np.degrees(q.max(0)),np.max(abs(T),0),np.max(abs(np.gradient(q,.05,axis=0)),0)]])
