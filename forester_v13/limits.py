from compact import *
# With free initial lateral placement, find smallest total corrective slip.
# At each step keep the interval of optimal corrections for the observed prefix.
data=np.genfromtxt('results/roll.csv',delimiter=',',names=True,dtype=None,encoding='utf8')
q=data[data['case']=='v13']
with open('results/correction.csv','w') as f:
 w=csv.writer(f,lineterminator='\n')
 w.writerow(['start_deg','side_reserve_mm','min_correction_m','fully_centered_m'])
 for n in [900,1800]:
    for margin in [0,.02,.04,.05,.06]:
        left,right=-1e6,1e6;total=0
        for row in q[:n+1]:
            mid=row['centered_y']-row['free_y']
            slack=(3-row['width'])/2-margin
            assert slack>=0
            lo,hi=mid-slack,mid+slack
            if lo>right:total+=lo-right;left=right=lo
            elif hi<left:total+=left-hi;left=right=hi
            else:left,right=max(left,lo),min(right,hi)
        w.writerow([n/10,int(1000*margin),round(total,6),q[n]['slip_distance']])
# grid of yaw errors, full projected mesh, one-sided directions paired by symmetry
p=mesh(.60,.36)[0].reshape(-1,3)
p=p[ConvexHull(p).vertices]
print('length',np.ptp(p[:,0]))
with open('results/yaw.csv','w') as f:
 w=csv.writer(f,lineterminator='\n');w.writerow(['yaw_deg','peak_width_m','margin_mm'])
 t=np.linspace(0,np.pi,1801)
 y=p[:,1,None]*np.cos(t)-p[:,2,None]*np.sin(t)
 for deg in np.arange(0,2.001,.05):
    b=np.radians(deg);width=np.ptp(p[:,0,None]*sin(b)+y*cos(b),axis=0).max()
    w.writerow([round(deg,2),round(width,6),round((3-width)*500,3)])
