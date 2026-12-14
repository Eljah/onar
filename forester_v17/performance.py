from render import *
import csv
timeline=np.genfromtxt('results/work.csv',delimiter=',',names=True)
t=timeline['t']
d=np.deg2rad(timeline['roll_deg'])
speed=np.gradient(d,t);acc=np.gradient(speed,t)
with open('results/rollers.csv','w') as f:
 wr=csv.writer(f,lineterminator='\n')
 wr.writerow('time,omega_stem_rad_s,rpm1,rpm2,rpm_feed1,rpm_feed2'.split(','))
 for i,tt in enumerate(t):
    if 17.5<=tt<=63:
        z=timeline[i]
        wr.writerow([tt,*np.round(np.array([speed[i],*(speed[i]*rad(x)*30/pi/.046 for x in [z['s1'],z['s2']]),*(v*30/pi/.046 for v in [z['v1'],z['v2']])]),6)])
# single holder, combined friction for gravity, axial cutting drag and twisting
with open('results/traction.csv','w') as f:
 wr=csv.writer(f,lineterminator='\n');wr.writerow('mu,drag_kN,torque_Nm,total_normal_kN,pass25'.split(','))
 for mu in [.2,.3,.4,.5]:
    for drag in [0,2,5,8]:
        for M in [0,50,100,200,300]:
            force=1.5*np.hypot(150*.00981+drag,M*.001/rad(7.31))/mu
            wr.writerow([mu,drag,M,round(force,3),int(force<=25)])
print('rotation',max(speed), 'static',rad(7.31),length)
# Reference envelopes include the robot and tool, not the tree.
with open('results/mesh.csv','w') as f:
 wr=csv.writer(f,lineterminator='\n');wr.writerow('time,ground,left,right,margin'.split(','))
 for tt in np.arange(0,73.01,.25):
    ar=scene(tt,True)
    lo=ar[:,:,1].min();hi=ar[:,:,1].max()
    wr.writerow([tt,ar[:,:,2].min(),hi,lo,min(1.58-hi,lo+1.42)])
v=np.loadtxt('results/mesh.csv',delimiter=',',skiprows=1)
print('mesh',v.min(0),v.max(0))
print('roller',np.max(abs(np.loadtxt('results/rollers.csv',delimiter=',',skiprows=1)),0))
with open('results/modes.csv','w') as f:
 w=csv.writer(f,lineterminator='\n');w.writerow('drag_kN,twist_Nm,simultaneous_kN,alternate_kN'.split(','))
 for drag in [2,5,8]:
    for M in [50,100,200,300]:
        req=lambda drag,M:1.5*np.hypot(.00981*150+drag,.001*M/rad(7.31))/.4
        w.writerow([drag,M,req(drag,M),max(req(drag,0),req(0,M))])
with open('results/regrip.csv','w') as f:
 w=csv.writer(f,lineterminator='\n');w.writerow('duration_s,peak_feed_ms,peak_rpm'.split(','))
 for tau in [2,3,4,5]:
    x=np.linspace(0,tau,1001);v=np.gradient(1.96*smooth(x/tau),x)
    w.writerow([tau,max(v),max(v)*30/pi/.046])
