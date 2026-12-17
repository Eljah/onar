from transfer import *
from itertools import product
import csv
signs=np.array(list(product([-1,1],repeat=3)))
parts=boxes[:-1]+extra
pts=np.array([np.array(t[2:5])+signs*np.array(t[5:])/2 for t in parts])
def scan(deg,a,details=False):
 P=pose(deg);c,s=np.cos(np.radians(a)),np.sin(np.radians(a))
 def turn(v):return P.world((v-[.6,0,0])@np.array([[c,-s,0],[s,c,0],[0,0,1]])+[.6,0,0])
 v=turn(pts);S=turn(np.array([-.35,1.35,2.8]))
 y=v[:,:,1].min(1)
 if details==2:return v[:,:,1]
 if details:return y-S[1]+.14
 return y.min(),parts[y.argmin()][0],1.5-abs(v[:,:,0]).max(),S[1]-.14,y.min()-S[1]+.14
with open('twist.csv','w') as f:
 out=csv.writer(f);out.writerow('pitch,twist,floor,part,side,shoulder,relativeGap'.split(','))
 for deg in [12,10,8,6,4,2,0]:
    for a in np.linspace(-24,24,481):out.writerow([deg,a,*scan(deg,a)])
    t=brentq(lambda a:scan(deg,a)[-1],0,24)
    print(deg,t,scan(deg,t))
for a in (-24,-12,-6,0,1,6,12): print(a,scan(12,a))
N=(68.937+49.851)/1.85+(733.5+803.5)*G
M=68.937+G*(733.5*1.85+803.5*3.8)
z= -1.45
print(N,M,W*(cg[2]-z),N*(J[1,2]-z)+M,(W*cg[2]-N*J[1,2]-M)/(W-N))
pads=np.array([t[0].startswith('pad') or t[0] in ('upper','lower') for t in parts])
def contact(deg):
 t=brentq(lambda a:scan(deg,a,True)[pads].min(),0,24)
 y=scan(deg,t,True)
 return t,y[~pads].min(),-scan(deg,t)[3],scan(deg,t)[2]
with open('pads.csv','w') as f:
 out=csv.writer(f);out.writerow(['pitch','angle','equipmentGap','lift','roadGap'])
 for deg in np.linspace(0,12,241):out.writerow([deg,*contact(deg)])
for deg in [0,1,2,3,12]:print(deg,contact(deg))
for gap in (0,.02):
 if contact(0)[1]>=gap:print('pitch limit',gap,brentq(lambda d:contact(d)[1]-gap,0,12))
struct=pads|np.array([t[0].startswith(('runner','cross')) for t in parts])
with open('arc.csv','w') as f:
 out=csv.writer(f);out.writerow(['pitch','angle','equipmentGap','lift','fixedRoadGap','dxMin','dxMax','dxRoll','rollRoadGap'])
 for deg in [0,1,2,3,12]:
    rows=[];dx=0
    for a in np.linspace(0,90,901):
        y=scan(deg,a,True);g=min(0,y[struct].min())
        r0=scan(deg,a)
        c,s=np.cos(np.radians(a)),np.sin(np.radians(a))
        x=1.2625+(pts[:,:,0]-.6)*c+pts[:,:,1]*s
        lo=-1.5-min(x.min(),1.2625-.95*c-1.35*s-.14);hi=1.5-max(x.max(),1.2625-.95*c+1.35*s+.14)
        # transverse rolling only, instantaneous zero x velocity at support
        radius=(.95*s+1.35*c+.14) if g==0 else ((.6-pts[:,:,0])*s+pts[:,:,1]*c)[y.argmin(),scan(deg,a,2)[y.argmin()].argmin()]
        if a:dx-=np.radians(.1)*(radius+prev)/2
        prev=radius
        rows.append([deg,a,y[~struct].min()-g,-r0[3]-g,r0[2],lo,hi,dx,min(dx-lo,hi-dx)])
    out.writerows(rows)
    print('arc',deg,np.min(rows,axis=0)[[2,8]],rows[-1][-2],min(t[6] for t in rows))
