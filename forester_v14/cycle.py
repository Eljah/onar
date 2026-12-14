from rise import *
from scipy.linalg import solve_banded
import csv
n=len(times)
off=np.zeros((n,3))
def run():
 global a,m,p,w,V,cop,frac,J,points
 a=[state(t,k) for t,k in zip(times,off)]
 frac=np.array([z[-1] for z in a])
 J=np.array([z[3] for z in a])
 m=np.array([x[0] for x in a[0][4]])
 p=np.array([[x[1] for x in z[4]] for z in a])
 w=m[None,:,None]*(9.81*Z+np.diff(np.pad(p,((1,1),(0,0),(0,0)),mode='edge'),n=2,axis=0)/dt**2)/1000
 V=w.sum(1)
 cop=((p[:,:,:2]*w[:,:,2:]-p[:,:,2:]*w[:,:,:2]).sum(1)/V[:,2:])
def adjust():
 run()
 target=frac[:,None]*J[:,0,2,:2]+(1-frac[:,None])*J[:,1,2,:2]
 # prescribe the ZMP only in the walking sections
 err=(target-cop)
 err[(times>12)&(times<24)]=0
 err[times>36]=0
 k=5/9.81/dt**2
 band=np.tile(np.array([-k,1+2*k,-k])[:,None],(1,n))
 band[1,[0,-1]]-=k
 upd=solve_banded((1,1),band,err)
 off[:,:2]+=.88*upd
for i in range(5):adjust()
off*=np.array([1-sm((t-36)/3) for t in times])[:,None]
run()
np.savetxt('results/offset.csv',off,delimiter=',',fmt='%.10f')
print('kg',m.sum(),'offset',off.min(0),off.max(0))
def angle(a,b):return np.degrees(np.arccos(np.clip(unit(a)@unit(b),-1,1)))
def analyse(j,R):
 H,U,D,pair,_,fr=a[j];v=V[j];q=cop[j];P=pair[0][-1][0]
 foot=v[2]-2*R
 cx=(v[2]*q[0]-2*R*P)/foot
 cy=v[2]*q[1]/foot
 out=[]
 for i,(B,K,A,S,E,M) in enumerate(pair):
    start=8+i*9
    def mom(o,l,h):return np.cross(p[j,start+l:start+h]-o,w[j,start+l:start+h]).sum(0)[1]
    r=[fr,1-fr][i]
    def leg(o,l):return r*((cx-o[0])*foot+o[2]*v[0])+mom(o,l,4)
    def arm(o,l):return (P-o[0])*R+mom(o,l,9)
    h=leg(B,0);k=leg(K,1);ank=leg(A,3)
    pressure=foot*r/(max(.001,(3.1-2*abs(cx-A[0])))*max(.001,(1.07-2*abs(cy-.56*(1-2*fr)))))
    beta=angle(K-B,A-K)
    side_load[j,i]=[h,k,ank,arm(S,4),arm(E,7)]
    out.append([pressure,abs(h),abs(k),abs(ank),abs(arm(S,4)),abs(arm(E,7)),1.25*abs(h-k)/(2.05*.94),1.25*abs(k)/(2*.94),1.25*abs(k)/(.50*max(.001,sin(np.radians(beta)))),beta,angle(E-S,M-E)])
 return [*np.max(out,0),R,R/(1.6*.55),cx,cy]
side_load=np.zeros((n,2,5))
rows=[]
for j,t in enumerate(times):
 R=0
 f=sm((t-36)/7.5)-sm((t-45)/10)
 R=sm((f-.82)/.17)*22
 rows.append([t,*analyse(j,R),*V[j],*cop[j]])
header='t,foot_kPa,hip,knee,ankle,shoulder,elbow,gearH,gearK,rod,knee_deg,elbow_deg,hand,pad_kPa,cx,cy,Fx,Fy,Fz,zmpX,zmpY'
np.savetxt('results/cycle.csv',rows,header=header,comments='',delimiter=',',fmt='%.5f')
for l,h in [(0,12),(12,24),(24,36),(36,43.5),(43.5,45),(45,56)]:
 z=np.array(rows)[(times>=l)&(times<=h)]
 print(l,np.round(z.max(0)[1:14],1),z[:,0][z[:,1].argmax()])
