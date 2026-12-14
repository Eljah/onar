from animate import *
import csv
# Envelope relative to the midpoint between ankles
cloud=np.vstack([model(t)[0].reshape(-1,3)[:,:2] for t in np.linspace(-10,38,241)])
from scipy.spatial import ConvexHull
p=cloud[ConvexHull(cloud).vertices]
with open('results/corridor.csv','w') as f:
 w=csv.writer(f,lineterminator='\n')
 w.writerow(['yaw_deg','margin_center_mm','margin_recenter_mm','best_shift_mm'])
 for a in np.arange(0,2.01,.05):
    s=p@np.array([np.sin(np.deg2rad(a)),np.cos(np.deg2rad(a))])
    w.writerow(np.round([a,1500-1000*abs(s).max(),1500-500*np.ptp(s),-500*(s.min()+s.max())],4))
print(p.min(0),p.max(0))
