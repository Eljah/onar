from start50 import *
rows=np.loadtxt('rise.csv',delimiter=',',skiprows=1)
points=np.loadtxt('points.csv',delimiter=',',skiprows=1).reshape(-1,3,4,3)
def rot(h):
 c,s=np.cos(np.radians(h)),np.sin(np.radians(h))
 return np.array([[0,c,-s],[1,0,0],[0,s,c]])
def verify():
 err=[]
 for a,u in zip(rows,points):
    y,z,h,b=a[:4];o=np.array([0,y,z]);seat0=np.array([-1.27556124,0,-.19085038248445363])
    xb=o+(sum(basekg)*centre-350*seat0)@rot(h)/(sum(basekg)-350)
    xs=o+seat0@rot(b)
    pos=[xb,xs];m=[sum(basekg)-350,350]
    for j in range(4):
        J,K,D=u[:,j]
        pos.extend([(J+K)/2,K,(K+D)/2,D])
        m.extend([540,260,407,600] if j<2 else [900,0,600,1230])
    # leg masses correspond to 450,750,1530 kg at the three joint centres
    F=np.array(m)[:,None]*np.array([0,-G,0])
    torque=np.cross(np.array(pos)-o,F)
    waist=(torque[0]+torque[2:10].sum(0))[0]
    forces=np.zeros(3);moment=np.zeros(3)
    for j in [2,3]:
        for i in [-1,1]:
            for k in [-1,1]:
                corner=u[2,j]+[i*.37,-.5,k*1.55]
                f=np.array([0,W/8*(1+k*(a[7]-u[2,j,2])/1.55),0])
                assert f[1]>0
                forces+=f;moment+=np.cross(corner-o,f)
    err.append([norm(forces+F.sum(0)),norm(moment+torque.sum(0)),abs(waist-a[8])])
 print('max residuals',np.max(err,0))
 assert np.max(err)<.0001
if __name__=='__main__':verify()
