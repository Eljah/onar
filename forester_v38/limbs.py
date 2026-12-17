import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'forester_v36'))
from sector import *
from scipy.optimize import linprog
def poses(count=10):
 m=model(route(.25)[0][::-count],.53,1.04,.43)
 A,B,C,M=m['mass'];m['cx']=m['x']+(A*np.sin(m['t'])+B*np.sin(m['u']))/M;m['cz']=C/M;m['W']=M*.00981
 return m
def norm(p):return np.linalg.norm(p,axis=-1)
def unit(p):return p/np.maximum(norm(p)[...,None],1e-12)
def joint(m,arm,side,lift):
 a=m['t' if arm else 'u'];x,y,z=(-.95,1.35,2.8) if arm else (-.6,.43,0)
 return np.c_[m['x']+x*np.sin(a)+side*y*np.cos(a),m['h']+lift+x*np.cos(a)-side*y*np.sin(a),np.full_like(a,z)]
def chains(J,D,arm,n):
 L,R=(1.85,1.95) if arm else (2.5,2.5)
 v=D-J;d=norm(v);axis=unit(v);base=unit(np.cross(axis,[0,0,1]));other=np.cross(axis,base)
 a=(L*L-R*R+d*d)/(2*np.maximum(d,1e-8))
 phi=np.arange(n)[:,None]*2*np.pi/n
 K=(J+a[...,None]*axis)[...,None,:]+np.sqrt(np.maximum(0,L*L-a*a))[...,None,None]*(base[...,None,:]*np.cos(phi)+other[...,None,:]*np.sin(phi))
 ok=(d<L+R)&(d>abs(L-R))
 if arm:cap=49.851
 else:
    beta=np.arccos(np.clip(d*d/12.5-1,-1,1))+np.radians(13)
    length=np.sqrt(2.08**2+.53**2+2*2.08*.53*np.cos(beta))
    lever=2.08*.53*np.sin(beta)/length
    ok&=(length>=1.58)&(length<=2.55)
    cap=lever*(33*np.pi*(.24**2-.13**2)/4-.8*np.pi*.24**2/4)*1000*.90/1.25
 return K,ok,cap
def capacities(m,i,arm,side,lift=.05,n=72,grid=.2,restrict=True):
 J=joint(m,arm,side,lift)[i];rad=.14 if arm else .32
 x,z=np.meshgrid(np.arange(-1.0,1.01,grid),np.arange(2.8,6.61,grid) if arm else np.arange(-4.8,.01,grid))
 D=np.c_[x.ravel(),np.full(x.size,.48 if arm else .50),z.ravel()]
 K,ok,cap=chains(J,D,arm,n)
 good=ok[:,None]&(abs(K[:,:,0])<=1.5-rad)&(K[:,:,1]>=rad)
 if restrict:
    theta=m['t' if arm else 'u'][i]
    good&=(abs((K-J)@np.array([np.cos(theta),-np.sin(theta),0]))<(.707107*(1.85 if arm else 2.5)))
 d=norm((D-J)[:,[0,2]])
 f=np.minimum((68.937 if arm else 356.07)/np.maximum(d,1e-8),np.atleast_1d(cap)/np.maximum(np.where(good,norm((K-D[:,None,:])[:,:,[0,2]]),np.inf).min(1),1e-8))
 return D,f
def support(options,cx,cz):
 # relaxed LP allows load sharing among multiple placements per limb, total fraction <=1
 mat=[];A=[]
 for j,(D,F) in enumerate(options):
    yes=F>0;mat.extend(np.c_[F,F*(D[:,0]-cx),F*(D[:,2]-cz)][yes]);A.extend([j]*sum(yes))
 if not mat:return 0
 v=np.array(mat).T
 res=linprog(-v[0],np.eye(4)[A].T,np.ones(4),v[1:],np.zeros(2),method='highs')
 return -res.fun
def scan(n,grid,restrict,lift):
 m=poses(10);rows=[]
 for i in list(range(0,len(m['a']),24))+[len(m['a'])-1]:
    opts=[capacities(m,i,arm,side,lift,n,grid,restrict) for arm in [True,False] for side in [-1,1]]
    w=support(opts,m['cx'][i],m['cz']);rows.append([m['a'][i],m['b'][i],w,w/m['W']])
 return np.array(rows)
if __name__=='__main__':
 for n,g,rest,h in [(36,.2,True,.05),(72,.1,True,.05),(72,.1,False,.05),(72,.1,True,.3)]:
    a=scan(n,g,rest,h);print(n,rest,h,a[::5,3].round(2),a[:,3].min(),a[:,3].max(),flush=True)
    save(f'four{n}_{int(rest)}_{int(100*h)}',a,'chest,pelvis,kN,ratio')
