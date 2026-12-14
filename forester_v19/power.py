from model import *
import csv
# signed normal distance to leading edge
t=np.linspace(12,14,2001)
theta=np.radians(55*r(t,12,14))
h=.20*np.cos(theta)-.39*np.sin(theta)-.055
rate=2*np.sqrt(np.maximum(.09**2-h*h,0))*(-np.gradient(h,t))*1e4
area=np.trapz(rate,t) if hasattr(np,'trapz') else np.trapezoid(rate,t)
assert abs(area-pi*81)<.02
motor=9.8*8000*250*.90/600000
print(area,rate.max(),motor,9.8*8000/.94/1000,t[rate>0][[0,-1]])
with open('results/power.csv','w') as f:
 out=csv.writer(f,lineterminator='\n')
 out.writerow('J_cm2,energy_kJ,peak_kW,motor_kW,scale_with_20pct_margin,stroke_s'.split(','))
 for e in [30,50,80,100,120]:
    k=max(1,rate.max()*e*.001*1.2/motor)
    out.writerow([e,area*e*.001,rate.max()*e*.001,motor,k,k*2])
with open('results/stump.csv','w') as f:
 out=csv.writer(f,lineterminator='\n')
 out.writerow('height,diameter,vertical_gap,guard_start,heel_end'.split(','))
 for high in (.19,.3,.4,.45,.5,.55,.6):
    for d in (.18,.3,.4,.5,.54):
        out.writerow([high,d,round(.55-high,4),round(2.07-1.80-d/2,4),round(1.82-1.55-d/2,4)])
