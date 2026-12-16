from frame import *
a=run(dx=.26,scale=6,details=True)
m=a['m'];R=a['x'][-1]-a['H'][-1];ids=[13,14,15,16,22,23,24,25]
with open('results/bounds.csv','w') as f:
 w=csv.writer(f);w.writerow('angle fixed_offset arm_gain_limit min_offset per_ankle_lower_kNm available_kNm'.split())
 for row in list(csv.reader(open('results/seat.csv')))[1:]:
    if not row[3]:continue
    th=radians(float(row[0]));proj=X*sin(th)-Z*cos(th)
    gain=m[ids]@(-2.8*cos(th)+np.tile([.925,1.85,2.825,3.8+norm(V(.44,.87,.32))],2)-R[ids]@proj)/sum(m)
    gap=max(0,abs(float(row[3]))-gain)
    # full transfer to two flat feet, distal masses corrected with worst longitudinal offset
    demand=max(0,(gap*sum(m)-250*1.67-250*.44*2.50)*.00981/2)
    w.writerow([row[0],abs(float(row[3])),gain,gap,demand,(34.5-1.5-.8)*4.926*.88/1.25])
