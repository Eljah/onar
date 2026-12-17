from base43 import *
def arm(P,y,x=1.32,wx=.9,wy=.48):
 S=P.Js[1]
 K=np.array([x,y,S[2]+np.sqrt(1.85**2-(x-S[0])**2-(y-S[1])**2)])
 D=np.array([wx,wy,K[2]+np.sqrt(1.95**2-(wx-x)**2-(wy-y)**2)])
 return np.array([S,K,D])
def armgap(P,v):
 u=P.local(v)[:,:,None,:]
 return np.c_[both(u,u,0,0,160),both(u,u,0,1,160),clearance(u[:,2],u[:,2])-.48]
if __name__=='__main__':
 for x in [1.24,1.30,1.34,1.36]:
    v=np.array([arm(P,y,x) for y in np.linspace(.14,1.465,101)])
    print(x,v[0],armgap(P,v).min(0),armgap(P,v)[0])
