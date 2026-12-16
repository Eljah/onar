from profile33 import *
from verify import save
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'forester_v32'))
from cycle import cycle
r0=cycle(.2)
cx=np.average(r0['X'][0,:,1],weights=r0['mass'])-r0['H'][0]
weight=sum(r0['mass'])*.00981
def solve(case,c=cx,margin=0):
 rows=[]
 for angle in np.arange(0,90.01,.25):
    a=np.deg2rad(angle);s=np.sin(a);u=np.cos(a)
    # each entry: lateral projection of point, height relative to pelvis
    pts=list(zip(body@[s,u],body@[u,-s]))
    for x,y,rad in [(.5,1.04,.22),(0,1.35,.14)]:
        pts.append((x*s+y*u,x*u-y*s-rad))
    pts.append((-.53*s+1.10*u,-.53*u-1.10*s))
    x0,low=min(pts,key=lambda p:p[1])
    height=-low
    cg=c*s
    demand=weight*(cg-x0)
    sg=np.sign(demand)
    vv=[]
    for y,L,R,cap in [(1.35,1.85,.14,68.937),(.43,2.5,.32,356.07)]:
        v=height-y*s-R
        planar=np.sqrt(max(0,L*L-v*v))
        # directional best lateral reach. Actual longitudinal offset left free
        lever=max(0,sg*(y*u-x0)+planar)
        limit=min(weight,cap/max(planar,1e-10)) if abs(v)<=L else 0
        vv.append((lever,limit))
    best=0;left=weight
    for lever,f in sorted([vv[i] for i in case],reverse=True):
        take=min(f,left);best+=lever*take;left-=take
    rows.append([angle,height,x0,cg,demand,*vv[0],*vv[1],best,best-abs(demand)])
 return np.array(rows)
if __name__=='__main__':
 print('mass',weight,cx)
 core=limits(body)
 fixed=combine(core,drive(b),shoulders(b))
 # ideal reverse translation for all outboard drives and shoulder bases in local X
 front=np.maximum(drive(b)[1],shoulders(b)[1])
 shift=np.maximum(0,front-core[0]-3)/np.maximum(np.sin(b),1e-10)
 print('retraction',shift.max(),np.degrees(b[shift.argmax()]))
 displaced=combine(core,drive(b)-shift*np.sin(b),shoulders(b)-shift*np.sin(b))
 print('after',max(width(displaced)))
 save('width',np.c_[np.degrees(b),width(core),width(combine(core,shoulders(b))),width(combine(core,drive(b))),width(fixed),shift,width(displaced)],'angle,core,with_shoulders,with_drive,fixed,min_retraction,after')
 for c in [cx-.1,cx,cx+.1]:
    for case,label in [([0],'elbow'),([1],'knee'),([0,1],'both')]:
        x=solve(case,c);bad=x[x[:,-1]<-1e-6,0]
        print(round(c,3),label,len(bad),x[:,-1].min().round(1),x[x[:,-1].argmin(),0],x[-1,-1].round(2))
        if c==cx:save(label,x,'deg,height,contact,cg,demand,arm_lever,arm_cap,knee_lever,knee_cap,available,reserve')
