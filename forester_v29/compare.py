from steps import *
from scipy.optimize import brentq
with open('variants.csv','w') as f:
 w=csv.writer(f);w.writerow('phase_deg heel_deg heel_travel_m flat_travel_m'.split())
 for ph in [26,20,15,13,11]:
    def d(t):return D+1.55*(cos(radians(t))-1)-.5*sin(radians(t))
    t=brentq(lambda t:pose(d(t),t,ph)['cyl']-1.61,0,50)
    x=brentq(lambda x:pose(x,0,ph)['cyl']-1.61,1.25,D)
    w.writerow([ph,t,D-d(t),D-x])
with open('hands.csv','w') as f:
 w=csv.writer(f);w.writerow('t seat_kN foot_kN gap wrist_clearance'.split())
 for t in np.linspace(0,1,201):
    a=arm(t);r=shape(70,H,end,a['alpha'],a['beta'])
    U=reactions(r);g=min(gap(r))
    assert 0<U<W and g>0 and r['wz']>.47999
    w.writerow([t,2*U,W-U,g,r['wz']-.48])
