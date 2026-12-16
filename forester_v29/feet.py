from solve import *
from pack import H0 as H,D0 as D,B0 as B
import csv
p=state(70,[H,D,0,0],5.15)
def pose(d,t,phase=26,lift=0):
 a=np.radians(t);c=np.cos(a);s=np.sin(a)
 h=.5*c+1.55*abs(s)+lift
 R=np.hypot(d,H-h);r2=R*R+.13**2
 l=np.sqrt(np.maximum(0,6.25-r2/4))/R
 k=d/2+l*(H-h);z=(H+h)/2+l*d
 hip=np.degrees(np.arctan2(-k,H-z))+20
 ankle=np.degrees(np.arctan2(k-d,z-h))+t
 knee=np.arccos(np.clip(r2/12.5-1,-1,1))
 cyl=np.sqrt(2.08**2+.53**2+2*2.08*.53*np.cos(knee+np.radians(phase)))
 heel=d-1.55*c+.5*s
 tool=d+1.67*c+.31*s
 cg=p['cg']+(900*(k-p['k'])+600*(k+d-p['k']-D)+1960*(d-D)+250*(tool-D-1.67)+250*(d-D+.44*(k-d-p['k']+D)))/M
 V=W*(cg+B)/(heel+B)
 Ta=V*(d-heel)+250*G*(tool-d)
 ok=(r2<25)&(cyl>=1.61)&(cyl<=2.518)&(hip>=-168.66)&(hip<=20.55)&(ankle>=-14)&(ankle<=51)&(z>.32)&(np.degrees(knee)+phase<180)
 return locals()
if __name__=='__main__':
 for ph in [26,20,15,11]:
    t=np.arange(0,61,.1);d=D+1.55*(np.cos(np.radians(t))-1)-.5*np.sin(np.radians(t))
    r=pose(d,t,ph);i=np.where(~r['ok'])[0][0]
    print(ph,t[i],D-d[i],*[r[n][i] for n in ['ankle','hip','cyl','Ta']])
    for tilt in [0,10,20,30,40]:
        x=np.arange(.5,2.5,.001);r=pose(x,tilt,ph);print(tilt,x[r['ok']][:1])
