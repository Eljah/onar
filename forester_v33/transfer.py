from balance import *
def near(deg):
 a=np.radians(deg);s,u=np.sin(a),np.cos(a)
 low,edge,z0,z1=contact(a)
 # choose rearward projection of lower knee with longitudinal coordinate -1.4 m
 planar=np.sqrt(2.5**2-(-low-.32-.43*s)**2)
 zk=-1.4;xk=.43*u-np.sqrt(planar**2-zk**2)
 fk=weight*(cx*s-edge)/(xk-edge)
 fbase=weight-fk;zbase=(weight*cz-fk*zk)/fbase
 return [deg,edge,xk,fk,fbase,zbase,z0,z1,fk*planar/356.07]
if __name__=='__main__':
 a=np.array([near(i) for i in np.arange(.01,6.01,.01)])
 print('near',a.min(0),a.max(0))
 assert min(a[:,5]-a[:,6])>=0 and min(a[:,7]-a[:,5])>=0 and min(a[:,3])>=0 and a[:,8].max()<=1
 save('transfer',a,'deg,edge,knee_x,knee_kN,base_kN,base_z,z0,z1,hip_use')
 for shift in [0,.53]:
    lim=combine(limits(body),drive(b)-shift*np.sin(b),shoulders(b)-shift*np.sin(b))
    print(shift,max(width(lim)))
 for shift in [0,.53]:
    sep=[]
    for name,kg,x,y,z,l,w,h in boxes:
        if z+h/2<1.5 or z-h/2>1.556:continue
        distance=np.linalg.norm(np.maximum(0,np.abs([.5-shift-x,1.04-y])-[l/2,w/2]))-.22
        sep.append((distance,name))
    print(shift,min(sep))
