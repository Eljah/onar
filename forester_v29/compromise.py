import gait
from rails import walk23,lines
from steps import *
with open("trade.csv","w") as f:
 w=csv.writer(f);w.writerow('phase v grade min_stroke_margin_mm min_supply_margin_MPa max_pressure_MPa max_length'.split())
 for ph in [11,13,15,26]:
    gait.PHASE=ph
    margin=min(pose(a['d'],0,ph,a['lift'])['cyl']-1.61 for a in [leg(t) for t in np.linspace(0,1,201)])
    for d in [1,-1]:
        a=walk23(d*1.35,110 if d<0 else 0,grade=-3,pitch=8,steps=20,N=120)
        w.writerow([ph,d*1.35,-3,1000*margin,lines(a)[0][2],a['p'].max(),a['q'][:,:,4].max()])
