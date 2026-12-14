from clearance import *
from scipy.linalg import solve_banded
import csv
dt=.05
ts=np.arange(0,73.001,dt);n=len(ts)
off=np.zeros((n,3))
def masses(a):
 H,D,N,arms,T,U,F,roll,grip,release,frac,saw=a
 m=[(4220,H),(180,H-1.91*N+.9*D),(1200,H+2*D),(3000,H+3.03*D-.97*N),(400,H+2.1*D+.1*N),(300,H+4.1*D),(700,H-.2*N+.6*D),(6120,H-1.18*N+.79*D)]
 for i,(B,K,A,S,E,P,Q,W,C,*_) in enumerate(arms):
    m.extend([(900,(B+K)/2),(600,(K+A)/2),(560,A-.30*Z),(250,saw if i==0 else A+.44*(K-A)),(220,S),(540,(S+E)/2),(130,E)])
    m+=([(600,(E+P)/2),(100,P),(600,(P+Q)/2),(100,Q),(155,(Q+W)/2),(75,W),(300,C)] if i else [(407,(E+W)/2),(600,C)])
 return m
def run():
 global poses,V,cop,fr,fpos,m,p,force
 poses=[pose(t,d) for t,d in zip(ts,off)]
 fr=np.array([v[10] for v in poses])
 fpos=np.array([[a[2] for a in v[3]] for v in poses])
 parts=[masses(v) for v in poses]
 m=np.array([x[0] for x in parts[0]]+[0])
 u=np.linspace(0,length,2001)
 cm=(u@rad(u)**2)/sum(rad(u)**2)
 wood=np.array([v[4]+cm*v[5] for v in poses])
 p=np.array([[x[1] for x in row]+[z] for row,z in zip(parts,wood)])
 w=np.tile(m,(n,1))
 w[:,-1]=(150-40*r(ts,23.6,25))*r(ts,15,15.5)*(1-r(ts,63,63.2))
 force=w[:,:,None]*(np.diff(np.pad(p,((1,1),(0,0),(0,0)),mode='edge'),n=2,axis=0)/dt**2+9.81*Z)*.001
 V=force.sum(1)
 cop=(p[:,:,:2]*force[:,:,2:]-p[:,:,2:]*force[:,:,:2]).sum(1)/V[:,2:]
def correct():
 run()
 target=fpos[:,0,:2]*fr[:,None]+(1-fr[:,None])*fpos[:,1,:2]
 err=target-cop
 err[((ts>7.5)&(ts<30))|(ts>41.5)]=0
 k=5/9.81/dt**2
 band=np.tile(np.array([-k,1+2*k,-k])[:,None],(1,n));band[1,[0,-1]]-=k
 off[:,:2]+=.83*solve_banded((1,1),band,err)
for _ in range(4):correct()
off*=((1-r(ts,7.5,10))+r(ts,28,30)*(1-r(ts,41.5,44)))[:,None]
run()
np.savetxt('results/offset.csv',off,delimiter=',',fmt='%.9f')
print(m.sum(),off.min(0),off.max(0))
fr+=(-cop[:,1]/1.12)*r(ts,41,43)
cx=cop[:,0]-(fr*fpos[:,0,0]+(1-fr)*fpos[:,1,0])
cy=cop[:,1]-.56*(1-2*fr)
area=(3.10-2*abs(cx))*(1.07-2*abs(cy))
press=V[:,2]*np.maximum(fr,1-fr)/area
for lo,hi in [(0,8),(8,30),(30,42),(42,60),(60,73)]:
 k=(ts>=lo)&(ts<=hi)
 print(lo,hi,'press',press[k].min(),press[k].max(),'cx',cx[k].min(),cx[k].max(),'cy',max(abs(cy[k])), 'co', max(abs(a[9]) for z in np.array(poses,dtype=object)[k,3] for a in z))
np.savetxt('results/balance.csv',np.column_stack([ts,V,cop,cx,cy,press,fr]),delimiter=',',fmt='%.6f',comments='',header='time,Fx,Fy,Fz,cop_x,cop_y,dx,dy,pressure_kPa,right_fraction')
