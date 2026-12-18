from lean51 import *
def lower(d,yaw,free=1):
 Q=torso(d,yaw)
 v=V.copy();v[0,:2]=Q.world(A.local(V[0,:2]))
 for i in range(free):
    v[1,i]=v[0,i]-[0,0,1.85];v[2,i]=v[0,i]-[0,0,3.8]
 if free==1:
    v[1,1,2]=max(v[0,1,2]-1.85,v[2,1,2]-1.95)
 z=mass(Q,v)[0][2]
 heel=V[2,2,2]+1.55
 need=max(0,(z-V[2,2,2])*W-2*111.666)/(V[2,1,2]-V[2,2,2])
 return z-heel,need
def report():
 rows=[]
 for yaw in np.arange(0,15.01,1):
    d,Q,v=rotating(yaw)
    z=mass(Q,v)[0][2]
    lim=brentq(lambda x:lower(x,yaw,2)[0]+1.55-2*111.666/W,20,60)
    rows.append([yaw,d,wall(Q)[0],z+1.36,(z+2.91)*W/2,*lower(d,yaw),lim,room(lim,yaw)])
 save('bounds',rows,'yaw,bend,wall,outside,noHandAnkle,idealOutside,idealMinWrist,idealBend,reachReserve')
 print(rows[0],rows[-3],rows[-1])
if __name__=='__main__':report()
