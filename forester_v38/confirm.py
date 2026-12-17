from study import *
from lift import baseline
def clearance(r):
 theta=r['a']-r['angle']
 def point(P,y):
    dx,dz=(P-r['B']).T
    return np.c_[dx*r['si']+dz*r['co'],np.full(len(dx),y),-dx*r['co']+dz*r['si']]
 g=[]
 for side in (0,1):
    K,A,_=r['legs'][side];E,J=r['arms'][side]
    for P,Q,yp,yq,rad in [(r['B'],K,.43,.495,.32),(K,A,.495,.56,.32),(r['S'],E,1.35,1.35,.14),(E,J,1.35,1.35,.14)]:
        P,Q=point(P,yp),point(Q,yq)
        def clear(f):
            v=P+f*(Q-P)
            return np.minimum(original(None,v,1)[:3].min(0),sector(v,theta))
        g.append(np.minimum.reduce([clear(f) for f in np.linspace(0,1,161)])-rad-norm(Q-P)/320)
 return np.min(g,0)
def run():
 rows=[]
 for dt in [.2,.1,.05]:
    r=calc(dt);t=r['clock'];s=(t>=0)&(t<=84)
    F,Q,U=r['F'],r['Q'],r['U']
    assert np.max(abs(Q)-.35*F)<1e-6
    assert np.max(F*(r['arms'][0][1][:,1]-.48))<1e-6
    assert min(U.min(),min(r['Z1']),min(r['Z2']))>-1e-5
    assert max(r['use'])<1
    angle=np.radians(r['a']-r['angle'])
    act=(U>3.44)
    print('load during motion',np.max(np.abs(np.diff(angle))*r['torque'][:-1]*(act[1:]&act[:-1])))
    assert np.max(abs(np.diff(angle))[act[1:]&act[:-1]])<1e-7
    g=clearance(r);print('g',min(g),min(g[s]),'reach',max(r['L'][t<=92]))
    rows.append([dt,*stats(r),max(abs(Q[s])),min(g),max(r['L'][t<=92])])
    assert min(g)>0 and max(r['L'][t<=92])<3.8
 save('checks',rows,'step,midUse,cycleUse,reach,elbowHeight,tiltTorque,tiltSeat,handForce,brakeMoment,seatGap,maxQ,driveGap,maxReach')
 a=baseline(.05)
 print('original kJ',np.trapezoid(a['torque'],np.radians(a['a']-a['angle'])),'positive',np.sum(a['torque'][:-1]*np.maximum(0,np.diff(np.radians(a['a']-a['angle'])))))
 save('stand',np.c_[r['y'][:,:20],g,r['arms'][0][1]][::4],'sec,angle,height,x,seat,hand,shear,foot1,foot2,lateral,brake,shoulder,elbow,hip,kneeMPa,ankle,COP,mu,use,relative,gap,wristX,wristHeight')
if __name__=='__main__':run()
