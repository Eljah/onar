from base37 import *
import cycle37 as c, verify
from forces37 import loads
def rise(kg,gain):
 c.mass_added=kg
 seq=c.core;seq[-1:-1]=[(100,-1.804,1.825),(400,.6,1.8),(kg,-1.80,2.40)]
 try:r=c.cycle(.05,gain=gain)
 finally:del seq[-4:-1]
 return [max(r['use']),*r['loads'].max(0),max(r['torque']),r['t'][r['use'].argmax()]+184]
if __name__=='__main__':
 m=work.work(.025,offset=-.35,lean=.1,twist=.42)
 update(0);verify.gap=work.gap
 a=verify.audit(m)
 t=m['t'];valid=((t>=11)&(t<=31.5))|(t>=43)
 rows=[]
 for kg in [0,20,21,22,23,24,25,50,100,150,200,300,400,420,440,450,460,480,500,600,800,1000]:
    seq=c.core;seq[-1:-1]=[(100,-1.804,1.825),(kg,-1.80,2.40)]
    try:d=loads(m,400,kg)['data']
    finally:del seq[-3:-1]
    print(kg,np.round([rise(kg,g)[0] for g in [0,.25,.5,.75,1]],4),abs(d[valid,6]).max())
    for g in np.arange(0,1.201,.05):rows.append([kg,g,*rise(kg,g),*abs(d[valid,1:]).max(0)])
 save('payload',rows,'kg,gain,use,shoulder,elbow,hip,kneeMPa,ankle,cop,mu,seat,sec,pineCOP,pineShoulder,pineElbow,pineHip,pineKnee,pineAnkle')
