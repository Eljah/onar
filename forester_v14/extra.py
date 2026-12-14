import cycle as c
from rise import *
import csv
# Extra vertical sag while braced on feet and palms. Same joint geometry.
def test(drop,T):
 tt=np.linspace(0,1.5,301)
 c.times=tt;c.dt=.005;c.off=np.zeros((len(tt),3));c.side_load=np.zeros((len(tt),2,5))
 def params2(t):
    feet,frac,H,U,D,W=params(44)
    H=H-drop*(sm((t-.05)/T)-sm((t-.65)/.8))*Z
    return feet,frac,H,U,D,W
 state.__globals__['params']=params2
 c.run()
 arr=[]
 for j,t in enumerate(tt):
    f=c.V[j,2]*22/248.72274
    v=c.analyse(j,f)
    arr.append([t,*v,c.V[j,2]])
 a=np.array(arr)
 return a
orig=params
with open('results/sag.csv','w') as fh:
 w=csv.writer(fh,lineterminator='\n')
 w.writerow('drop_m time_s peak_ms min_Fz_kN max_Fz_kN hand_kN foot_kPa pad_kPa hip knee ankle shoulder elbow gearH gearK rod'.split())
 for d in (.05,.1,.15,.20,.25):
    for T in (.25,.40,.55):
        a=test(d,T);q=a.max(0)
        state.__globals__['params']=orig
        w.writerow([d,T,1.875*d/T,a[:,-1].min(),q[-1],q[12],q[1],q[13],*q[2:10]])
        if d==.20 and T==.55:np.savetxt('results/sag_detail.csv',a,delimiter=',',header=','.join(c.header.split(',')[:16])+',Fz',comments='',fmt='%.6f')
# Planar extra force on right tool, static snapshots in the cut.
with open('results/cut.csv','w') as fh:
 w=csv.writer(fh,lineterminator='\n')
 w.writerow('tree_kg Fx_kN COPx COPy foot_kPa shoulder_kNm elbow_kNm ankle_kNm hip_kNm knee_kNm'.split())
 H,U,D,pair,parts,_=state(18,np.zeros(3));m,p=zip(*parts);m=np.array(m)*.00981;p=np.array(p)
 for mass in (0,100,150,250):
    for fx in (-5,0,5):
        load=mass*.00981;V=sum(m)+load
        x=(m@p[:,0]+load*4.22-.398*fx)/V;y=(m@p[:,1]-load*1.01)/V
        pressure=.5*V/((3.10-2*abs(x))*(1.07-2*abs(y)))
        B,K,A,S,E,M=pair[0]
        def arm(o,i):return abs((4.22-o[0])*load+(o[2]-.398)*fx+(p[i:17,0]-o[0])@m[i:17])
        def leg(o,i):return abs(((x-o[0])*V+o[2]*fx)/2-(p[i:12,0]-o[0])@m[i:12])
        w.writerow([mass,fx,x,y,pressure,arm(S,12),arm(E,14),leg(A,11),leg(B,8),leg(K,9)])
