from frame import *
from roll import slope
with open('results/long.csv','w') as f:
 w=csv.writer(f);w.writerow('v load grade level kg shift_mm clearance_mm waist_kNm peak_MPa mu mean_kW peak_kW margin_MPa used_fraction max_lps extension_m hip_kNm'.split())
 for u in [1.2,1.35]:
    for d in [-1,1]:
        for g in [0,-3,3]:
            w.writerow(slope(u*d,110 if d<0 else 0,g,pitch=8 if d<0 else 12,steps=50,N=200))
with open('results/clearance.csv','w') as f:
 w=csv.writer(f);w.writerow(['case','t','gap','nearest'])
 for j,p in enumerate(run(dx=.26,scale=6)[1]):w.writerow(['rise',j*.30,*gaps(p)])
 for u in np.arange(0,73.01,.1):w.writerow(['work',u,*gaps(pose(u))])
