from frame import *
a=run(dx=.26,details=True,scale=6)
# neutral geometry excluding legs
m=a['m'];R=a['x'][-1]-a['H'][-1];m0=sum(m)
indexes=[8,9,10,11,17,18,19,20]
other=~np.isin(np.arange(len(m)),indexes)
with open('results/seat.csv','w') as f:
 w=csv.writer(f);w.writerow('from_horizontal_deg hip_height allowed_poses best_COP_m ankle_deg hip_deg knee_deg x_foot_m'.split())
 for deg in range(0,89):
    th=radians(deg);H=2.045*cos(th)-.39*sin(th)
    # horizontal coordinates towards feet, torso axis points back
    top=(R[:,0]*sin(th)-R[:,2]*cos(th))@ (m*other)
    d=np.linspace(-4.95,4.95,9901)
    r2=d*d+(H-.5)**2+.13**2
    l=np.sqrt(np.maximum(0,6.25-r2/4)/r2)
    k=d/2+l*(H-.5);z=(H+.5)/2+l*d
    hip=np.degrees(np.arctan2(-k,H-z))+90-deg
    knee=np.degrees(np.arccos(np.clip(r2/12.5-1,-1,1)))
    ankle=np.degrees(np.arctan2(k-d,z-.5))
    cg=(top+1800*k/2+1200*(k+d)/2+1960*d+250*(d+1.67)+250*(d+.44*(k-d)))/m0
    length_cyl=np.sqrt(2.08**2+.53**2+2*2.08*.53*np.cos(np.radians(knee+26)))
    ok=(length_cyl>=1.61)&(length_cyl<=2.518)&(r2<25)&(z>.32)&(H>.35)&(ankle>=-14)&(ankle<=51)&(hip>=-168.66)&(hip<=20.55)&(d>0)
    if not ok.any():w.writerow([deg,H,0,'','','','','']);continue
    i=np.argmin(np.where(ok,abs(cg-d),np.inf))
    w.writerow([deg,H,ok.sum(),cg[i]-d[i],ankle[i],hip[i],knee[i],d[i]])
