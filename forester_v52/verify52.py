from audit52 import *
data=np.loadtxt('bridge.csv',delimiter=',',skiprows=1)
v=np.loadtxt('points.csv',delimiter=',',skiprows=1).reshape(-1,3,4,3)
forces=np.loadtxt('forces.csv',delimiter=',',skiprows=1).reshape(-1,16,3)
results=[]
for i,(p,t,(Q,L,_,d,c,g)) in enumerate(path()):
    u=v[i];f=forces[i]
    pts=np.zeros((16,3));pts[2:4]=u[2,:2]
    for j in range(2):
        pts[4+j*4:8+j*4]=u[2,2+j]+np.array([[x,0,z] for x in [-.37,.37] for z in [-1.55,1.55]])
    pts[12:14]=L.world(np.array([P,P*[1,-1,1]]))
    pts[:,1]=0
    pos=[Q.world((M*centre-350*seatLocal)/(M-350)),L.world(seatLocal)]
    kg=[M-350,350]
    for j in range(4):
        J,K,B=u[:,j];pos.extend([(J+K)/2,K,(K+B)/2,B]);kg.extend([540,260,407,600] if j<2 else [900,0,600,1230])
    grav=np.array(kg)[:,None]*[0,-G,0]
    m=np.cross(np.array(pos)-Q.o,grav)
    mf=np.cross(pts-Q.o,f)
    err=norm(f.sum(0)+grav.sum(0));res=norm(m.sum(0)+mf.sum(0))
    waist=norm(m[0]+m[2:10].sum(0)+mf[2:4].sum(0)+data[i,15:18])
    assert np.min(f[:,1])>=-1e-7 and np.max(norm(f[:,[0,2]])-.51*f[:,1])<1e-6
    assert np.max(abs(f[:2]))<1e-7
    if p>0:assert np.max(abs(f[:4]))<1e-7
    if p in (0,3):assert np.max(abs(f[12:]))<1e-7
    results.append([err,res,waist])
print('residuals',np.max(results,0));assert np.max(results)<1e-4
save('residuals',results,'force,moment,waist')
