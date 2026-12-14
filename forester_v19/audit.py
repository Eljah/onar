from clearance import *
import csv
off=np.loadtxt('results/offset.csv',delimiter=',')
ts=np.arange(len(off))*.05
p=[pose(t,v) for t,v in zip(ts,off)]
u=np.linspace(0,length,4001)
cm=(u@rad(u)**2)/sum(rad(u)**2)
print(length,cm)
def acc(x):
 return np.diff(np.pad(x,[(1,1)]+[(0,0)]*(x.ndim-1),mode='edge'),n=2,axis=0)/.05**2
T=np.array([a[4] for a in p]);U=np.array([a[5] for a in p]);F=np.array([a[6] for a in p])
A=np.array([[q[:9] for q in z[3]] for z in p])
dist=np.array([[x[10] for x in z[3]] for z in p])
def grad(x):return np.gradient(x,.05,axis=0)
I=110*((u-cm)**2@rad(u)**2)/sum(rad(u)**2)
ang=np.arctan2(U[:,0],U[:,2])
force=110*(acc(T+cm*U)+9.81*Z)*.001
def dot(a,b):return (a*b).sum(axis=1)
trans=dot(force,F)
normal2=(trans*(cm-dist[:,0])+.001*I*acc(ang))/(dist[:,1]-dist[:,0])
normal1=trans-normal2
# Linearly share along-axis loads. Defined only while both contacts exist.
w=r(ts,25,26)*(1-r(ts,63,63.2))
reactions=[w[:,None]*(force/2+(norm-trans/2)[:,None]*F) for norm in (normal1,normal2)]
for i in range(2):
 print('reaction',i,max(np.linalg.norm(reactions[i],axis=1)))
def side_load(i):
 B,K,A0,S,E,P,Q,W,C=A[:,i].transpose(1,0,2)
 M=np.stack([(S+E)/2,E,(E+W)/2,C],1);kg=[540,130,407,600];O=[S,E]
 f=(acc(M)+9.81*Z)*np.array(kg)[None,:,None]*.001
 f[:,-1]+=reactions[i]
 return np.stack([np.cross(M[:,2*j:]-o[:,None,:],f[:,2*j:]).sum(1)[:,1] for j,o in enumerate(O)],1)
load=1.5*abs(np.c_[side_load(0),side_load(1)])
for l,h in [(26,32),(32,41),(41,60),(60,63),(63,73)]:
 ix=(ts>=l)&(ts<=h)
 print(l,'torques',np.round(load[ix].max(0),1),'feed',np.round(abs(grad(dist)[ix]).max(0),2))
# Re-evaluate clearance with the actual body shifts
geom=[]
for j,z in enumerate(p):
 H,D,N,arms,base,axis,*_=z
 stem=base+axis*u[::16,None]
 v=np.linspace(0,1,31)
 def segment(a,b,thick):
    l=np.clip((stem-a)@(b-a)/np.sum((b-a)**2),0,1)
    return min(np.linalg.norm(stem-a-l[:,None]*(b-a),axis=1)-thick-rad(u[::16]))
 def box(c,dims):
    b=(stem-c)@np.array([N,Y,D]).T
    return min(np.linalg.norm(np.maximum(0,abs(b)-np.array(dims)/2),axis=1)-rad(u[::16]))
 geom.append([box(H+1.9*D-.1*N,[1.7,1.58,3.3]),box(H+4.175*D,[1.21,1.16,1.55]),min(segment(a[0],a[1],.34) for a in arms),min(segment(a[1],a[2],.32) for a in arms),segment(V(2.06,0,0),V(2.06,0,.19),.09)])
print('clear',np.min(np.array(geom)[ts>=17.5],axis=0))
print('lay clear',np.min(np.array(geom)[ts>=43],axis=0))
print('elbow',max(abs(x[9]) for a in p for x in a[3]))
np.savetxt('results/work.csv',np.column_stack([ts,T,np.degrees(ang),np.degrees([x[7] for x in p]),dist,grad(dist),normal1*w,normal2*w,load,geom]),delimiter=',',header='t,buttX,buttY,buttZ,tilt_deg,roll_deg,s1,s2,v1,v2,F1,F2,Rshoulder,Relbow,Lshoulder,Lelbow,body,head,thigh,shin,stump',comments='',fmt='%.6f')
with open('results/threshold.csv','w') as f:
 out=csv.writer(f,lineterminator='\n');out.writerow(['top_mm','length','cutZ','tip_length','volume_m3','mass_kg_at_780'])
 for d in [.04,.05,.06,.07,.08]:
    l=stop(d);volume=pi*l*(diam**2+diam*d+d**2)/12
    out.writerow([int(d*1000),l,l+.19,H0-l-.19,volume,volume*780])
# Before topping, the lower arm supports the tree and resists axial drag.
k=(ts>=14)&(ts<=25)
with open('results/preload.csv','w') as stream:
 out=csv.writer(stream,lineterminator='\n')
 out.writerow(['drag_kN','Rshoulder','Relbow','Lshoulder','Lelbow'])
 for drag in [0,2,5,8]:
    ax=drag*(r(ts,19.5,19.9)-r(ts,22.6,23))
    reactions[0]=.15*(acc(T)+9.81*Z)+ax[:,None]*Z
    reactions[1]=-ax[:,None]*Z
    peaks=1.5*np.max(abs(np.c_[side_load(0),side_load(1)][k]),axis=0)
    out.writerow([drag,*np.round(peaks,3)])
