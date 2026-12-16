from pack32 import *
from itertools import product
from collections import Counter
def table(fn,cols,rows):
 with open(fn+'.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow(cols)
    for row in rows:w.writerow([round(float(v),7) if not isinstance(v,str) else v for v in row])
def study():
 cases=[];dims=[]
 for k,area in [(0,.16),(30,.16),(15,.16),(10,.16),(10,.64),(5,.64)]:
    z=[]
    for l,h in product([-.20,-.10,0,.05,.10,.15,.20],repeat=2):
        r=settle(.2,(l,h),k,area)
        s=summary(r)
        cases.append([k,*s]);z.append(s[-1])
    print(k,area,Counter(z),flush=True)
 table('grid',['MPa_per_m']+head,cases)
 for k,ar,L,R in [(0,.16,0,0),(0,.16,.1,-.1),(10,.64,0,0),(10,.64,.1,-.1),(15,.16,0,0)]:
    r=settle(.1,(L,R),k,ar)
    dims.append([k,ar,L,R,*check(r,1.04,1.50).flatten(),summary(r)[-1]])
 table('fit','k area left right leg_barrel leg_flange leg_rack leg_gear arm_barrel arm_flange arm_rack arm_gear loads'.split(),dims)
 print(dims,flush=True)
 more=[]
 for dt in [.2,.1,.05,.025]:
    for extra in [500,1000,1500]:
        more.append(summary(cycle(dt,extra=extra)))
 table('mass',head,more)
 for name,levels,k,ar in [('flat',(0,0),0,.16),('uneven',(.1,-.1),10,.64)]:
    r=settle(.05,levels,k,ar)
    print(name,summary(r),flush=True)
    table(name,'s angle H hip_x seat hand_Z hand_X foot_L foot_R seat_cop_y hinge shoulder elbow hip knee_MPa ankle COP mu use relative_deg wrist_distance legL hipL ankleL cylL legR hipR ankleR cylR sink_seat sink_L sink_R sink_hand'.split(),np.c_[r['y'],r['sink'].T][::10])
    assert np.isfinite(r['y']).all()
    if name=='flat':
        assert summary(r)[-1]=='OK'
        # independent global vertical and pitch balances
        res=r['U']+2*r['F']+r['Z1']+r['Z2']-r['fz']
        assert abs(res).max()<1e-8
        p=r['seat'][:,0]*r['U']+r['xa']*r['Z1']+r['xb']*r['Z2']+2*r['P']+2*r['J'][:,0]*r['F']-r['total']
        assert abs(p).max()<1e-6
if __name__=='__main__':study()
