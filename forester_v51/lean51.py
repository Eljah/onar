from route51 import *
def torso(d,yaw):
 Q,_=model(d)
 t=np.radians(yaw);c,s=np.cos(t),np.sin(t)
 Q.T=np.array([[c,s,0],[-s,c,0],[0,0,1]])@Q.T
 center=np.array([-.35,0,2.8])@Q.T
 r=np.arctan2(center[0],center[1])+np.radians(.0042*yaw*yaw)
 Q.T=Q.T@np.array([[np.cos(r),np.sin(r),0],[-np.sin(r),np.cos(r),0],[0,0,1]])
 Q.roll=np.degrees(r)
 return Q
def room(d,yaw):
 Q=torso(d,yaw)
 U=Q.world(A.local(V[0,1]));D=V[2,1]
 return np.sqrt(1.85**2-(1.347-U[0])**2)+np.sqrt(1.95**2-(1.347-D[0])**2)-norm(D[1:]-U[1:])
def rotating(yaw,margin=.005):
 d=brentq(lambda d:room(d,yaw)-margin,-2,40) if yaw else 0
 Q=torso(d,yaw)
 v=V.copy();v[0,:2]=Q.world(A.local(V[0,:2]))
 v=arm(v,0,138,180)
 U=v[0,1];D=v[2,1];u=D[1:]-U[1:];l=norm(u)
 a=1.85**2-(1.347-U[0])**2;b=1.95**2-(1.347-D[0])**2
 t=(a-b+l*l)/(2*l)
 v[1,1]=np.r_[1.347,U[1:]+(u*t+np.array([-u[1],u[0]])*np.sqrt(max(0,a-t*t)))/l]
 return d,Q,v
def wall(Q):
 return min((1.5-abs(Q.world(np.array([x,y,z]))[0])-abs(Q.T[:,0])@np.array([w,h,l])/2,n) for n,m,x,y,z,w,h,l in boxes+extra if n!='seat')
def load(Q,v,mu=.51,k=7):
 prev=centre.copy()
 try:
    centre[:]+=350/M*(Q.local(A.world(seatLocal))-seatLocal)
    return effort((Q,v,C,True),k,mu)
 finally:centre[:]=prev
if __name__=='__main__':
 for yaw in range(0,23,2):
    d,Q,v=rotating(yaw);f=load(Q,v)
    print(yaw,round(d,2),wall(Q),np.round([*links(Q,v),gaps(Q,v,d)[3],f[0],mass(Q,v)[0][2]+1.36],3),flush=True)
