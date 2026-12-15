from rise import *
def checkrise(p):
 best=(99,'')
 u=np.linspace(0,1,121)[:,None]
 for i,o in enumerate(p):
    H,D,N=o[:3]
    for side in [0,1]:
        B,K,A=o[3][side][:3]
        for P,Q in [(B,K),(K,A)]:
            x=(P-H+u*(Q-P))@np.array([N,Y,D]).T
            best=min(best,min((float(dist(x,b).min()-.32),b[0],i) for b in boxes))
 return best
def save():
 for dx in [0,.26]:
    a,p,m=run(dx=dx);print('rise',dx,m,a.max(0).round(3),a[:,6].min(),checkrise(p),min(gaps(o) for o in p))
    np.savetxt('results/rise'+str(round(dx*100))+'.csv',a,header='s,x,z,hand_kN,copX,foot_kPa,ground_m,hip_kNm,knee_kNm,ankle_kNm,hip_MPa,knee_MPa,ankle_MPa,shoulder_kNm,elbow_kNm,reach_m',delimiter=',',comments='',fmt='%.6f')
 with open('results/rise_sweep.csv','w') as f:
    w=csv.writer(f);w.writerow('dx hand dt max_kPa max_hip_MPa max_knee_MPa max_ankle_MPa shoulder_kNm elbow_kNm reach'.split())
    for dx in [0,.20,.24,.26,.28,.30]:
        for h in [16,22,28]:
            for dt in [.05,.025]:
                a,p,m=run(h,dx=dx,dt=dt)
                w.writerow([dx,h,dt,*a.max(0)[[5,10,11,12,13,14,15]]])
if __name__=='__main__':save()
