from audit42 import *
from twist import collisions
from itertools import product
signs=np.array(list(product([-1,1],repeat=3)))
a=np.loadtxt('audit.csv',delimiter=',',skiprows=1)
v=np.loadtxt('points.csv',delimiter=',',skiprows=1).reshape(-1,3,4,3)
rows=[]
for i,(ang,p,j,pitch,t,rail) in enumerate(frames()):
 P=pose42(ang,pitch);c,s=P.L[0,1],-P.L[1,1]
 u=P.axis[1]
 lower=min(u-.1*c-1.04*s-.22-.01746*1.556,u-1.13*c-1.10*s-.01746*.53)
 pts=[]
 for name,m,x,y,z,w,h,l in boxes+extra:
    local=np.array([x,y,z])+signs*np.array([w,h,l])/2
    pts.append(P.world(local) if name!='seat' else (local-[.6,0,0])@P.L+P.axis)
 pts=np.vstack(pts)
 contact=P.world(np.array([-1.87,1.042,3.95]))
 drive=min(r[0] for r in collisions(np.array([np.radians(P.b-ang)]),.6))[0]
 feet=v[i,2,2:];sg=abs(feet[0,0]-feet[1,0])-.74
 rows.append([ang,P.b,min(lower,pts[:,1].min()),1.5-abs(pts[:,0]).max(),P.Js[1,1]-.14,contact[1],sg,drive,min(pts[:,2].min(),P.o[2]-.8)-max(feet[:,2])-1.55])
rows=np.array(rows)
save('envelope',rows,'roll,pelvis,floor,wall,shoulderGap,padGap,feetGap,driveGap,footBodyGap')
ok=a[:,0]<=90
print(rows[ok].min(0),a[ok].min(0),len(a[ok]),rows[ok][-1])
assert np.isfinite(a[ok]).all() and a[ok,7:10].min()>0 and a[:,13:].min()>0 and a[:,12].min()>-1e-7 and abs(a[:,11]).max()<1e-7 and a[:,10].min()>-1e-7 and rows[ok,2:].min()>-1e-7
