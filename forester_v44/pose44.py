import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'forester_v43'))
from mechanics import *
v0=np.loadtxt(root/'forester_v43/step_points.csv',delimiter=',',skiprows=1)[-1].reshape(3,4,3)
def state(r,h,b,x=1.347):
 Q,_=lift(b,h)
 a=np.radians(r);c,s=np.cos(a),np.sin(a)
 Q.T=np.array([[c,-s,0],[s,c,0],[0,0,1]])@Q.T
 Q.o=Q.Js[0]-np.array([-.35,-1.35,2.8])@Q.T
 Q.Js=Q.world(np.array([[-.35,-1.35,2.8],[-.35,1.35,2.8],[0,-.43,0],[0,.43,0]]))
 v=v0.copy();v[0]=Q.Js
 S=v[0,1];D=v[2,1];u=D[1:]-S[1:];d=norm(u)
 l=1.85**2-(x-S[0])**2;m=1.95**2-(x-D[0])**2
 t=(l-m+d*d)/(2*d)
 v[1,1]=np.r_[x,S[1:]+(u*t+np.array([-u[1],u[0]])*np.sqrt(max(0,l-t*t)))/d]
 cap=[];ok=l>=t*t
 for j in [2,3]:
    k,g,lim=joints(Q,j,v[2,j:j+1],np.array([np.pi]))
    v[1,j]=k[0];cap.append(lim[0]);ok&=g[0]
 return Q,v,cap,ok
from itertools import product
corners=np.vstack([np.array([x,y,z])+np.array(list(product([-1,1],repeat=3)))*[w/2,h/2,l/2] for name,m,x,y,z,w,h,l in boxes+extra])
def check(states,ns=60):
 l=np.array([Q.local(v) for Q,v,*_ in states])
 v=np.array([v for Q,v,*_ in states])
 c=np.array([Q.world(corners) for Q,*_ in states])
 return np.c_[v[:,1,1,1]-.14,c[:,:,1].min(1),1.5-abs(c[:,:,0]).max(1),np.min(1.5-abs(v[:,:,:,0])-[[.14,.14,.32,.32],[.14,.14,.32,.32],[.48,.48,.37,.37]],(1,2)),clearance(l[:,2,:2],l[:,2,:2]).reshape(-1,2).min(1)-.48,np.min([both(l[:,:,i:i+1],l[:,:,i:i+1],0,b,ns)-(0 if i<2 else .18) for i in range(4) for b in (0,1)],0)]
