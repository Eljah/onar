from model import *
off=np.loadtxt('results/offset.csv',delimiter=',')
rows=[]
for j,x in enumerate(off):
 t=j*.05
 H,D,N,arms,T,U,F,*_=pose(t,x)
 for i,a in enumerate(arms):
    B,K,A,S,E,P,Q,W,C,co,*_=a
    hub=C-.28*F+(2*i-1)*.22*Y
    g=np.linspace(0,1,24)[:,None]
    arm=np.vstack([S+g*(E-S),E+g*(W-E)])
    leg=np.vstack([B+g*(K-B),K+g*(A-K)])
    gap=np.linalg.norm(arm[:,None]-leg,axis=2).min()-.44
    rows.append([t,i,np.linalg.norm(S-W),np.linalg.norm(E-W),np.linalg.norm(hub-W),gap,np.linalg.norm(E-K),np.linalg.norm(W-K)])
z=np.array(rows)
for i in range(2,8):print(i,z[z[:,i].argmin()].round(4),z[z[:,i].argmax()].round(4))
assert np.max(z[:,2])<3.8 and np.max(abs(z[:,3]-1.95))<1e-7 and np.ptp(z[:,4])<1e-7
assert np.min(z[:,5])>0
np.savetxt('results/reach.csv',z,delimiter=',',header='t,left,reach,forearm,adapter,arm_leg_gap,elbow_knee,wrist_knee',comments='',fmt='%.6f')
