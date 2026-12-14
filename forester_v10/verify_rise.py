from animate import *
import csv
from PIL import Image
a=Image.open('results/onar-rise.gif')
assert a.n_frames==241 and a.info['loop']==0
base=np.loadtxt('results/rise.csv',delimiter=',',skiprows=1)
with open('results/bounds.csv','w') as f:
 wri=csv.writer(f,lineterminator='\n');wri.writerow('t ground_min width arm_min_kN limb_error'.split())
 for j in range(a.n_frames):
    a.seek(j);a.load()
    t=j/10
    H,U,F,S,E,M,K,B=pose(t)
    err=max(abs(np.linalg.norm(p-q)-r) for p,q,r in [(S,E,2.1),(E,M,2.25),(K,H+.43*Y,2.5),(B,K,2.5)])
    tri,_=model(t)
    y=np.ptp(tri[:,:,1]);z=tri[:,:,2].min()
    assert err<1.e-6 and y<3 and z>=-1.e-6
    c=base[j*2,4];x=base[j*2,6]
    floor=24.514*9.81*.5*(c+1.55)/(x+1.55) if c< -1.55 and x< -1.55 else 0
    wri.writerow([t,round(z,6),round(y,6),round(floor,4),err])
print(a.n_frames,a.size,a.info['duration'])
