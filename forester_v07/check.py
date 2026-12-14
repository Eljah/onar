from layout import *
import math
ax=list(csv.DictReader(open('results/axle.csv')))
assert len(ax)==10*2*6*3
F=max(float(x['rod_kN']) for x in ax if x['id']=='1')*1000
with open('results/tube.csv','w') as out:
    w=csv.writer(out,lineterminator='\n');w.writerow(['wall_mm','kg','F_kN','Euler_kN','stress_MPa','ecc10_MPa'])
    for t in [.012,.016,.020]:
        r=.075;A=math.pi*(r*r-(r-t)**2);I=math.pi*(r**4-(r-t)**4)/4
        B=math.pi**2*210e9*I/2.5**2
        w.writerow([round(z,3) for z in (t*1000,A*2.5*7850,F/1000,B/1000,F/A/1e6,(F/A+F*.01*r/I/(1-F/B))/1e6)])
suffix='9' if 'fast' in sys.argv else ''
data=np.loadtxt('results/poses'+suffix+'.csv',delimiter=',',skiprows=1)
with open('results/space'+suffix+'.csv','w') as out:
    w=csv.writer(out,lineterminator='\n');w.writerow(['carry','width_m','swept_width_m','pair','separation_mm'])
    for k in [0,1]:
        rows=data[data[:,0]==k];items,P=parts(rows,k)
        lo=[];hi=[]
        for a,u in items.items():
            e=abs(u.basis[:,:,1])
            dy=e@u.half if not u.cyl else u.half[0]*norm(e[:,:2],axis=1)+u.half[2]*e[:,2]
            lo.append(u.center[:,1]-dy+P[:,1]);hi.append(u.center[:,1]+dy+P[:,1])
        width=round(max(np.max(hi,axis=0)-np.min(lo,axis=0)),4)
        swept=round(np.max(hi)-np.min(lo),4)
        for a,b in [('Tie','RollGFT'),('Tie','FlexWheel'),('FlexGFT','KdriveWheel'),('CrankH','FlexWheel'),('Thigh','Gripper'),('Shin','Foot')]:
            gap=min(min(separating(items[s+a],items[s+b],np.arange(len(rows)))) for s in 'RL')
            w.writerow([k,width,swept,a+'-'+b,round(gap*1000,2)])
            assert gap>0
