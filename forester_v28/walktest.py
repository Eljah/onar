from roll import *
from rails import walk23
import csv
with open('walk.csv','w') as f:
 w=csv.writer(f);w.writerow('speed load grade kg edge_mm mean_kW peak_kW reserve_MPa max_MPa roll_kNm mu seat_ground_m seat_leg_m arm_gap_m'.split())
 for v in [1.35,1.2,1.45]:
    for d,load in [(1,0),(-1,110)]:
        for grade in [0,-3,3]:
            a=walk23(v*d,load,grade=grade,pitch=8,steps=50,N=200)
            m,_=lines(a);o=slope(v*d,load,grade,pitch=8,steps=50,N=200)
            C=a['x'][:,-1];gap=100
            for P,R in [(a['B'],a['K']),(a['K'],a['A'])]:
                for u in np.linspace(0,1,31):
                    D=abs(P+(R-P)*u-C[:,None,:])
                    gap=min(gap,np.sqrt(D[:,:,0]**2+D[:,:,2]**2).min()-.14-.32)
            w.writerow([v*d,load,grade,o[4],o[6],*m[:3],o[8],o[7],o[9],min(C[:,2])-.14-.8*abs(sin(radians(grade))),gap,gaps(a['tmp'])[0]])
            f.flush()
