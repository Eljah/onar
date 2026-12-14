from animate import *
from scipy.spatial import ConvexHull
def data(s):return np.genfromtxt('results/'+s+'.csv',delimiter=',',names=True)
a=data('preload');b=data('rise')
with open('results/contact.csv','w') as f:
 w=csv.writer(f,lineterminator='\n');w.writerow(['patch','peak_kPa','elapsed','loss_limit_pct','loss5_kPa','loss10_kPa','loss15_kPa'])
 for k in ('back_kPa','track_kPa','foot_kPa'):
    p=np.r_[a[k][:-1],b[k] if k!='back_kPa' else b['t']*0]
    q=p.max()
    w.writerow([k,*np.round([q,p.argmax()*.05,100*(1-q/80),q/.95,q/.9,q/.85],5)])
# Total footprint needed at every angle of a rigid roll. Allow optimal translation.
with open('results/roll.csv','w') as f:
 w=csv.writer(f,lineterminator='\n');w.writerow(['pose_t','roll_deg','width_m','com_height_m','energy_kJ'])
 for t in [-16,-13,-10,-7,-4]:
    q=model(t)[0].reshape(-1,3)[:,1:]
    q=q[ConvexHull(q).vertices]
    m,p=masspoints(t);z=m@p[:,2]/sum(m)
    rows=[]
    for a in np.arange(0,180.01,.25):
        c=cos(a*pi/180);s=sin(a*pi/180)
        span=np.ptp(q@[c,-s]);h=z*c-min(q@[s,c])
        rows.append([t,a,span,h,h*sum(m)*.00981])
    w.writerows(np.round(rows,6))
    print(t, 'side',rows[360][2],'max side to back',max(r[2] for r in rows[:361]), 'max prone to back',max(r[2] for r in rows))
