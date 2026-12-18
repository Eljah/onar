from start50 import *
M=sum(basekg)
seatLocal=np.array([-1.27556124,0,-.19085038248445363])
wt=np.repeat(w,2,axis=1)
def calc(d,carry=True):
 Q,v,c,g=pose49(angle+d,y0,z0)
 if carry:v[:,:2]=Q.world(A.local(V[:,:2]))
 total=G*(M*Q.world(centre)+350*(A.world(seatLocal)-Q.world(seatLocal)))+(wt[:,:,None]*v).sum((0,1))
 cg=total/W
 F=W/2
 ankle=(cg[2]-V[2,2,2])*F
 knee=(cg[2]-V[1,2,2])*F-wt[2,2]*(V[2,2,2]-V[1,2,2])
 hip=(cg[2]-z0)*F-wt[1:,2]@(V[1:,2,2]-z0)
 return [d,cg[2],cg[2]+1.36,ankle,knee,hip,2*hip-350*G*(A.world(seatLocal)[2]-z0),norm(Q.Js[0]-V[2,0]),min(v[2,:2,1])-.48]
if __name__=='__main__':
 for i in range(0,91,5):print(np.round(calc(i),3))
