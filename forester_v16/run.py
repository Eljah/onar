from gaps import *
from pathlib import Path
Path('results').mkdir(exist_ok=True)
A=pi*.10**2/4
B=A-pi*.063**2/4
eta=.85;r=.14
cap=250*100*(A+B)*r*eta
def demand(v):return v*1.5/((A+B)*r*eta*100)
t,p,q,o,m,b=calc(dt=.025)
d=scan(t,p)
with open('results/gaps.csv','w') as f:
 w=csv.writer(f,lineterminator='\n');w.writerow(['pair','separation_mm','time_s'])
 for k,v in sorted(d.items(),key=lambda x:x[1].min()):w.writerow([k,round(v.min()*1000,3),t[v.argmin()]])
print('min gap',min(v.min() for v in d.values()))
flow=abs(o[:,2:4])*r*(A+B)*60000
power=(flow*demand(m[:,2:4])).sum(1)/600
print('drive',cap,'req',demand(m.max(0)),'moments',1.5*m.max(0),'lateral',1.5*b.max(0),'stroke',r*np.ptp(q[:,2]),'flow',flow.sum(1).max(),'power',max(power))
names='shoulder elbow pivot distal wrist'.split()
cols=['time']+[k+'_'+v for k in ['angle_deg','speed_deg_s','torque_kNm','lateral_kNm'] for v in names]+['P_bar','Q_bar','flow_lmin','hydraulic_kW']
np.savetxt('results/duty.csv',np.column_stack([t,np.degrees(q),np.degrees(o),m,b,demand(m[:,2:4]),flow.sum(1),power]),delimiter=',',header=','.join(cols),comments='',fmt='%.6f')
np.savetxt('results/path.csv',np.column_stack([t,p.reshape(len(t),-1)]),delimiter=',',header='time,'+','.join(i+'_'+j for i in 'SEPQWC' for j in 'xyz'),comments='',fmt='%.7f')
with open('results/tests.csv','w') as f:
 w=csv.writer(f,lineterminator='\n');w.writerow(['tool_kg','resistance_kN','side','pre_deg','dt','gap_mm','P_design','Q_design','P_bar','Q_bar','shoulder_design','pass_gap_drive'])
 for s,pre,tool,F,dt in [(-1,16,300,5,i) for i in [.1,.05,.025,.0125]]+[(s,i,300,5,.05) for s in [-1,1] for i in [10,12,14,15,16,18,20]]+[(-1,16,a,b,.05) for a in [150,300,500,770] for b in [0,2,5,8,10,15,20]]:
    t,p,q,o,m,b=calc(tool,F,s,pre,dt=dt)
    gap=min(v.min() for v in scan(t,p).values())*1000
    peak=m.max(0)
    w.writerow([tool,F,s,pre,dt,*np.round([gap,*peak[2:4]*1.5,*demand(peak[2:4]),peak[0]*1.5],3),int(gap>=10 and demand(peak[2:4]).max()<=250)])
