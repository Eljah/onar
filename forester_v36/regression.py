from sector import *
from forces35 import loads
import verify,cycle as c
def runs():
 core=c.core
 core.insert(-1,(100,-1.804,1.825));core.insert(-1,(400,.6,1.8))
 try:r=c.cycle(.05)
 finally:core.pop(-2);core.pop(-2)
 m=work.work(.025,offset=-.35,lean=.1,twist=.42)
 core.insert(-1,(100,-1.804,1.825))
 try:d=loads(m,400)['data']
 finally:core.pop(-2)
 valid=((m['t']>=11)&(m['t']<=31.5))|(m['t']>=43)
 theta=r['a']-r['angle']
 rows=[]
 for tag,R,Y,B in options+[('sector',.53,1.04,.43),('single',.53,0,.43)]:
    if tag=='sector':update(0)
    else:work.gap=drive(R,Y)
    verify.gap=work.gap
    a=verify.audit(m)
    # Every second time sample in rise, sagittal arm and leg coordinates
    def point(P,y):
        dx,dz=(P-r['B']).T
        return np.c_[dx*r['si']+dz*r['co'],np.full(len(dx),y),-dx*r['co']+dz*r['si']][::2]
    g=[]
    for side in (0,1):
     K,A,_=r["legs"][side];E,J=r["arms"][side]
     for P,Q,yp,yq,rad in [(r['B'],K,.43,.495,.32),(K,A,.495,.56,.32),(r['S'],E,1.35,1.35,.14),(E,J,1.35,1.35,.14)]:
        P,Q=point(P,yp),point(Q,yq)
        def clear(f):
            v=P+f*(Q-P)
            if tag!='sector':return work.gap(None,v,1).min(0)
            return np.minimum(original(None,v,1)[:3].min(0),sector(v,theta[::2]))
        g.append((np.minimum.reduce([clear(f) for f in np.linspace(0,1,161)])-rad-np.linalg.norm(Q-P,axis=1)/320).min())
    rows.append([min(g),a[:,8].min(),r['loads'][:,4].max(),abs(d[valid,6]).max(),max(r['torque']),theta.max(),min(a[(m['t']>=43)&(m['t']<=63),13])])
    print(tag,rows[-1],flush=True)
 save('regression',rows,'riseGap,workGap,riseAnkle,workAnkle,seatTorque,angle,bottom')
 assert max(r['use'])<1 and rows[4][0]>0 and rows[4][1]>0
if __name__=='__main__':runs()
