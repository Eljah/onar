from power import *
import reference
def audit(v,w,name=None,**kw):
 a=cycle(v,w,**kw);N=a['N'];s=slice(6*N,16*N)
 z,b=storage(a);H=a['H'];p=a['p'];t=a['t'];q=a['q']
 rail=np.where(p>15,z[:,9,None,None],z[:,3,None,None])
 yaw=abs(q[:,:,5]).max()
 pull=lambda D,d,r:(1.25*yaw*.001/.9/r+.8*pi*D**2/4)/(pi*(D**2-d**2)/4)
 vals=[v,w,a['m'].sum(),a['grade'],a['steps'],N,(H[16*N,0]-H[6*N,0])/9.8,(H[-1,0]-H[0,0])/(t[-1]-t[0]),a['pressure'].max(),a['mu'].max(),a['clearance'].min()*1000,5-norm(a['d']).max(),yaw,pull(.09,.05,.24),pull(.16,.09,.26),abs(a['T']).max((0,1))[0],np.max(abs(np.gradient(q[:,:,0],a['dt'],axis=0))),p.max(),(rail-p).min()-1.5,a['flow'].max(),*b, np.maximum(-a['power'][s],0).sum((1,2)).mean(),storage(a,recovery=.45)[1][-2],a['power'][s].sum((1,2)).mean()]
 if name:
    labels='s x y z share0 mu kPa'.split()
    for joint,columns in [('q','hip_rad roll_rad knee_rad ankle_rad length_m yaw_kNm')]+[(k,'hip side knee pitch roll') for k in ['T_kNm','p_MPa','Q_lpm','P_kW']]:
        labels.extend(joint+str(i)+'_'+c for i in range(2) for c in columns.split())
    labels.extend(r+c for r in ['low_','high_'] for c in 'demand pump deficit_L MPa kW recovered'.split())
    np.savetxt('results/'+name+'.csv',np.c_[t,H,a['w'],a['mu'],a['pressure'],*[a[k].reshape(len(t),-1) for k in ['q','T','p','Q','power']],z],delimiter=',',fmt='%.6f',header=','.join(labels+['shaft_kW']),comments='')
    print(name,np.round(vals,4),flush=True)
 return vals
with open('results/sweep.csv','w') as f:
 f.write('v,load,mass,grade,steps,N,steady,overall,kPa,mu,side_mm,reach_m,yaw_kNm,old_MPa,new_MPa,hip_kNm,hip_rad_s,peak_MPa,reserve_MPa,peak_lpm,'+','.join(r+c for r in ['low_','high_'] for c in 'mean peak available_L used_L min_MPa lps end_L'.split())+',shaft_mean,shaft_peak,brake_kW,with_recovery_kW,net_mech_kW\n')
 for d,w,name in [(1,0,'forward'),(-1,110,'back')]:
    for args in [{},{'N':200},{'steps':50},{'ballast':1183},{'ballast':3183},{'extra':620},{'grade':1},{'grade':-1},{'grade':3},{'grade':-3}]:
        csv.writer(f).writerow(audit(1.52*d,w,None if args else name,**args))
    for v in [1,1.25,1.4,1.5,1.55,1.6,1.7,1.8]:csv.writer(f).writerow(audit(v*d,w))
with open('results/ankle_range.csv','w') as f:
 writer=csv.writer(f);writer.writerow('case pitch_min pitch_max roll_min roll_max pitch_kNm roll_kNm'.split())
 for name,t,B,K,A,n,q,M,G,D in reference.data():
    u=K-A;roll=np.arctan2(-u[:,1],u[:,2]);ank=np.arctan2(u[:,0],np.hypot(u[:,1],u[:,2]))
    writer.writerow([name,*np.rad2deg([ank.min(),ank.max(),roll.min(),roll.max()]),abs(M[:,1]*np.cos(roll)+M[:,2]*np.sin(roll)).max(),abs(M[:,0]).max()])
