from math import radians
from size import *
D=list(data())
w=[]
for d in D:
 z=calc(d);F=z[:,5];n=d[5];B,K,A=d[2:5];P=z[:,14:17];R=z[:,17:]
 v=(A-K)/2.5
 J=K+.89*v
 for name,O,Q in [('base',P+.172*(B-K)/2.5,P),('rod',J,R)]:
    M=np.linalg.norm(np.cross(Q-O,(P-R)/z[:,3,None]),axis=1)*abs(F)
    depth=.32 if name=='rod' else .26;stress=M*.001/2/(.04*depth**2/6)+abs(F)*.001/(2*.04*depth)
    w.append([d[0],name,max(M),max(stress)])
np.savetxt('results/forks.csv',w,fmt='%s',delimiter=',',header='case,eye,M_kNm,sigma_bound_MPa',comments='')
print(w)
z=np.vstack(list(map(calc,D)))
F=max(abs(z[:,5]));J=max(z[:,11])
with open('results/metal.csv','w') as f:
 out=csv.writer(f,lineterminator='\n')
 out.writerow('part,load_kN,bending_MPa,shear_MPa,VM_MPa,bearing_MPa'.split(','))
 for name,force,L,n,t in [('eye',F,.18/4,2,.04),('pivot60pct',.6*J,.068,1,.042),('pivot100pct',J,.068,1,.042)]:
    sigma=force*L*.001*32/(pi*.12**3)
    tau=force*.001/(n*pi*.12**2/4)
    out.writerow([name,force,sigma,tau,np.hypot(sigma,sqrt(3)*tau),force*.001/n/t/.12])
print('rod MPa, Euler kN',F*.001/(pi*.13**2/4),pi**2*210e6*pi*.13**4/64/2.75**2)
print('tube hoop at 32',32*(135**2+110**2)/(135**2-110**2))
# Blocked cylinder, full pressure, no friction reduction. Sensitivity to local reinforcement.
with open('results/blocked.csv','w') as f:
 out=csv.writer(f,lineterminator='\n')
 out.writerow('bend_deg,ideal_force_kN,rod_fork_lever_mm,sigma_40x260_MPa,sigma_40x320_MPa'.split(','))
 for q0 in np.linspace(12.28,130.08,1179):
    P=np.array([0.,a]);R=-b*np.array([sin(radians(q0)+phase),cos(radians(q0)+phase)]);J=-.89*np.array([sin(radians(q0)),cos(radians(q0))])
    arm=abs(np.linalg.det(np.array([J-R,unit(P-R)])))
    force=32000*A1
    out.writerow([q0,force,1000*arm,*[force*.001/(2*.04*h)*(1+6*arm/h) for h in [.26,.32]]])
print(np.loadtxt('results/blocked.csv',delimiter=',',skiprows=1).max(0))
