from animate import *
import csv
with open('results/geometry.csv','w') as f:
 wri=csv.writer(f,lineterminator='\n');wri.writerow('t ground_min width left right limb_error'.split())
 for j in range(241):
    t=j*48/240-10
    H,U,F,S,E,M,K,B=pose(t)
    err=max(abs(np.linalg.norm(p-q)-r) for p,q,r in [(S,E,2.1),(E,M,2.25),(K,H+.43*Y,2.5),(B,K,2.5)])
    tri,_=model(t)
    y=np.ptp(tri[:,:,1]);z=tri[:,:,2].min()
    wri.writerow([t,round(z,7),round(y,6),tri[:,:,1].min(),tri[:,:,1].max(),err])
a=np.loadtxt('results/geometry.csv',delimiter=',',skiprows=1)
print(a.min(0),a.max(0));assert a[:,1].min()>=-1.e-6 and max(a[:,2])<3 and max(a[:,5])<1e-6
