from solve import *
def analyze():
 result=simulate(save='results/rise.csv')
 t=result['t']
 poses=np.array([pose(s) for s in t]);H,U,F,S,E,W,K,A=np.moveaxis(poses,1,0)
 Q=H+.43*Y
 bend=lambda a,b:np.degrees(np.arccos(np.clip(np.sum(a*b,axis=1)/np.linalg.norm(a,axis=1)/np.linalg.norm(b,axis=1),-1,1)))
 angle=lambda a:np.unwrap(np.arctan2(a[:,0],-a[:,2]))
 vel=lambda a:np.gradient(a,t)
 u=angle(-U);a=angle(K-Q);b=angle(A-K)
 qa=a-u;qb=b-u
 step=np.gradient(t)
 gauges={'elbow_deg':bend(E-S,W-E),'hip_deg':np.degrees(qa),'ankle_deg':np.degrees(b),'hand_reach':np.linalg.norm(S-W,axis=1),'belt_ms':vel(W[:,0]),'stroke_m':np.array([ext(s)-.9 for s in t])}
 gauges['extension_ms']=vel(gauges['stroke_m'])
 gauges['extension_kW']=gauges['extension_ms']*result['hand']
 for key,q,k,r in [('hip',qa,2.05,'gftH'),('knee',qb,2,'gftK')]:
    rate=vel(q)*97.7*k
    m=result[r]*1000*.94/(.84*97.7)+abs(vel(rate))
    gauges[key+'_rpm']=rate*30/pi
    gauges[key+'_Nm']=m
    gauges[key+'_kW']=abs(rate*m)/1000
 gauges['wrist_M']=abs(result['handX'])*(gauges['stroke_m']+.9)
 gauges['arm_side']=abs((W[:,1]-S[:,1])*result['hand'])
 gauges['power_arm_kW']=abs(vel(angle(E-S)-u)*result['shoulder'])+abs(vel(angle(W-E)-angle(E-S))*result['elbow'])
 np.savetxt('results/drives.csv',np.column_stack([t,*gauges.values()]),delimiter=',',header='time,'+','.join(gauges),fmt='%.6f',comments='')
 for k,v in gauges.items():print(k,round(min(v),3),round(max(v),3))
 with open('results/tests.csv','w') as out:
    w=csv.writer(out,lineterminator='\n')
    columns=['hand','foot_kPa','track_kPa','ankle','hip','knee','rod','gftH','gftK','mu','util']
    w.writerow(['dt','kg_per_arm','grade_deg','resistance','time_factor','crank_offset_deg',*columns])
    for case in [(dt,420,0,.025,1,0) for dt in (.1,.05,.025)]+[(.05,420,g,.025,1,0) for g in (-5,-3,-2,-1,1,2,3,5)]+[(.05,420,0,.1,1,0),(.05,420,0,.025,.5,0),(.05,420,0,.025,1,35),(.05,600,0,.025,1,0),(.05,900,0,.025,1,0)]:
        v=simulate(*case);w.writerow([*case,*[round(max(v[k]),4) for k in columns]]);out.flush()
if __name__=='__main__':analyze()
