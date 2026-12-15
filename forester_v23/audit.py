from check import *
def calc(v,w,tag,drive={},**args):
 a=walk23(v,w,**args)
 m,z=lines(a,**drive)
 y=a['H'][:,1]
 low=min(-1.095,y.min()-1.125);high=max(1.095,y.max()+1.125)
 shift=-(low+high)/2
 d=shift+y
 s=a['N'];t=a['t']
 speed=(a['H'][16*s,0]-a['H'][6*s,0])/9.8
 if tag=='level':
    np.savetxt('results/'+('forward' if v>0 else 'back')+'.csv',np.c_[t,a['H'],a['p'].max((1,2)),a['flow'],z],delimiter=',',fmt='%.5f',header='time,x,y,z,p_peak,flow,'+','.join(h+str(i) for h in ['MPa','gapL','pump'] for i in range(4))+',shaft_kW,'+','.join(h+str(i) for h in ['spillL','demand'] for i in range(4)),comments='')
 return [tag,v,w,a['m'].sum(),a['grade'],a['steps'],s,speed,shift*1000,375-abs(d).max()*1000,405-abs(shift)*1000,a['mu'].max(),a['pressure'].max(),a['p'].max(),abs(a['T'][:,:,0]).max(),abs(a['T'][:,:,2]).max(),abs(a['q'][:,:,5]).max(),*m]
if __name__=='__main__':
 with open('results/sweep.csv','w') as f:
    wr=csv.writer(f);wr.writerow('case v load mass grade steps N speed shift_mm body_mm foot_mm mu kPa p_drive_MPa hip_kNm knee_kNm yaw_kNm mean_kW max_kW margin_MPa min0 min1 min2 min3 fraction0 fraction1 fraction2 fraction3 lps0 lps1 lps2 lps3 spill_L'.split())
    for v,w in [(1.52,0),(-1.52,110)]:
        for tag,params in [('level',{}),('long',dict(steps=50)),('refine',dict(N=200)),('mass',dict(ballast=2500)),('heavy',dict(ballast=3500))]+[('slope',dict(grade=i)) for i in (-6,-5,-4,-3,-2,2,3,4,5,6)]+[(tag,dict(drive=cfg,steps=50)) for tag,cfg in [('cap360',dict(cap=360)),('tau150',dict(tau=.15)),('loss',dict(eff=.78)),('loss425',dict(eff=.78,cap=425)),('deadband',dict(keep=.5)),('eight',dict(counts=(2,2,2,2)))]]:
            wr.writerow(calc(v,w,tag,**params))
        for u in [1.2,1.35,1.45,1.5,1.55,1.6]:wr.writerow(calc(np.sign(v)*u,w,'speed'))
