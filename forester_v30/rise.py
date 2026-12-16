import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'forester_v29'))
from audit import *
from pack import H0,ax,az,radius
# time, torso from horizontal, pelvis height, ankle ahead, hand span, hand force
keys=np.array([
[0,70,H0,1.65,3.37,90],[10,80,H0,1.65,2.86,96],[20,90,H0,1.65,2.36,98],
[30,100,H0,1.65,1.97,90],[40,110,H0,1.65,1.53,86],
[50,119,1.27,1.53,1.39,60],[60,125,1.45,1.39,1.29,40],
[70,130,1.60,1.27,1.20,32],[78,130,1.60,1.27,1.20,0],
[90,130,1.90,1.05,0,0],[102,126,2.4,.84,0,0],
[114,118,3.2,.54,0,0],[126,107,4.2,.04,0,0],
[140,98,5.05,-.35,0,0],[150,90,5.05,-.35,0,0]])
def path(t):
 i=min(len(keys)-2,np.searchsorted(keys[:,0],t,side='right')-1)
 u=(t-keys[i,0])/(keys[i+1,0]-keys[i,0])
 return keys[i,1:]+u**3*(10-15*u+6*u*u)*(keys[i+1,1:]-keys[i,1:])
ref=state(130,[1.6,1.27,0,0],1.2)
def pose(t,rr):
 a,h,d,s,f=path(t)
 r=state(a,[h,d,f,-rr*f],s)
 r['wz']=.48
 if t>78:
    u=min(1,(t-78)/62);u=u**3*(10-15*u+6*u*u)
    for label,origin,length,goal in [('e','s',1.85,-.13),('w','e',1.95,.34)]:
        ang=atan2(ref[label+'x']-ref[origin+'x'],ref[origin+'z']-(.48 if label=='w' else ref['ez']))
        ang+=(goal-ang)*u
        r[label+'x']=r[origin+'x']+length*sin(ang)
        r[label+'z']=r[origin+'z']-length*cos(ang)
    r['span']=d-r['wx']
 return r
def run(dt=.05,rr=.02):
 t=np.linspace(0,150,round(150/dt)+1)
 rows=[pose(u,rr) for u in t]
 angles,H,d,F,Q,k,z,sx,sz,ex,ez,wx,wz,si,co,cyl,lever,span=[np.array([r[n] for r in rows]) for n in 'a H d F Q k z sx sz ex ez wx wz si co cyl lever span'.split()]
 def pt(x,y):return np.stack(np.broadcast_arrays(x-d,y),1)
 B=pt(0,H);K=pt(k,z);A=pt(d,.5);S=pt(sx,sz);E=pt(ex,ez);J=pt(wx,wz)
 mass=[m for m,x,h in core];pos=[pt(x*si-h*co,H+x*co+h*si) for m,x,h in core]
 n=len(pos)
 for l in [0,1]:
    pos.extend([(B+K)/2,(K+A)/2,A,pt(d+1.67,.19) if l==0 else A+.44*(K-A),(S+E)/2,E,(E+J)/2,J])
    mass.extend([900,600,980,250,540,260,407,600])
 X=np.stack(pos,axis=1)
 forces=(np.diff(np.pad(X,((1,1),(0,0),(0,0)),mode='edge'),axis=0,n=2)/dt**2+[0,9.81])*np.array(mass)[None,:,None]*.001
 def moment(O,sl):
    x,h=(X[:,sl]-O[:,None]).transpose(2,0,1);fx,fz=forces[:,sl].transpose(2,0,1)
    return (x*fz-h*fx).sum(1)
 Vx,Vz=forces.sum(1).T/2-[Q,F]
 P=moment(B*0,slice(None))/2+span*F
 mu=np.maximum(abs(Q/np.maximum(F,1e-15)),abs(Vx/Vz))
 Ts=F*(-span-S[:,0])+Q*sz-moment(S,slice(n+4,n+8))
 Te=F*(-span-E[:,0])+Q*ez-moment(E,slice(n+6,n+8))
 tau=[]
 for j in [n,n+8]:
    def leg(O,sl):return -P+O[:,0]*Vz-O[:,1]*Vx+moment(O,sl)
    Th=leg(B,slice(j,j+4));Tk=leg(K,slice(j+1,j+4));Ta=leg(A,slice(j+2,j+3+(j==n)))
    bore=pi*.24**2/4;rod=bore-pi*.13**2/4;aa=np.where(Tk>=0,bore,rod)
    pk=(abs(Tk)*.001*1.25/.90/lever+.8*(bore+rod-aa))/aa
    tau.append(np.c_[abs(Th),pk,abs(Ta)])
 hip,pk,ankle=np.maximum(*tau).T
 usage=np.stack([abs(Ts)/68.937,abs(Te)/49.851,abs(P/Vz)/1.55,hip/356.07,pk/33,ankle/111.666,mu/.35],1)
 return rows,np.c_[t,angles,H,d,-span,wz,F,Q,Vx,Vz,P/Vz,mu,Ts,Te,hip,pk,ankle,cyl,usage.max(1),X[:,:,0]@np.array(mass)/M]
if __name__=='__main__':
 rows,y=run()
 print(y.min(0),y.max(0))
 for r,v in zip(rows[::200],y[::200]):
    print(*np.round([v[0],r['hip'],r['ankle'],min(gap(r)),*v[10:11],*v[12:14],*v[15:17],v[18]],3))
