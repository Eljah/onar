from contacts import *
def pose(angle):
 # Round shoulder support, radius .14, pivot centre at fixed height
 return Pose(angle,.14*(1-np.cos(np.radians(angle))))
def joints(P,j,D,phi):
 J=P.Js[j];arm=j<2
 R,L=(1.85,1.95) if arm else (2.5,2.5)
 axis=unit(D-J);u=unit(np.cross(axis,[1,0,0]));v=np.cross(axis,u)
 d=norm(D-J);a=(R**2-L**2+d*d)/(2*d)
 K=J+a[:,None]*axis+np.sqrt(np.maximum(0,R**2-a*a))[:,None]*(u*np.cos(phi[:,None])+v*np.sin(phi[:,None]))
 good=(d<R+L)&(d>abs(R-L))&(abs(K[:,0])<1.5-(.14 if arm else .32))&(K[:,1]>(.14 if arm else .32))&(abs((K-J)@P.T[1])<R*.7071068)
 cap=49.851*np.ones(len(d))
 if not arm:
    beta=np.arccos(np.clip(d*d/12.5-1,-1,1))+np.radians(13)
    length=np.sqrt(2.08**2+.53**2+2*2.08*.53*np.cos(beta))
    lever=2.08*.53*np.sin(beta)/length
    local=(K-J)@P.T
    hip=np.degrees(np.arctan2(-local[:,0],-local[:,2]))
    good&=(hip>=-168.66)&(hip<=20.55)
    good&=(length>=1.61)&(length<=2.518)&(K[:,1]-.50>=2.5*np.cos(np.radians(51)))
    cap=lever*(33*np.pi*(.24**2-.13**2)/4-.8*np.pi*.24**2/4)*1000*.90/1.25
 return K,good,cap
def candidates(j,target=12):
 x,z,f=np.meshgrid(np.arange(*{1:(-1.05,-.14,.15),2:(-1.10,-.49,.10),3:(0,1.11,.15)}[j]),np.arange(4.8,6.51,.2) if j==1 else np.arange(-3.8,-1.74,.2),np.radians(np.arange(0,360,6)))
 D=np.c_[x.ravel(),x.ravel()*0+(.48 if j==1 else .5),z.ravel()];f=f.ravel()
 for a in (target,0,target/2):
    p=pose(a);K,good,_=joints(p,j,D,f)
    D,f,K=D[good],f[good],K[good]
    valid=filterbody(p,np.broadcast_to(p.Js[j],K.shape),K,D,.14 if j==1 else .32,60)
    D,f=D[valid],f[valid]
 return np.c_[D,f]
if __name__=='__main__':
 for j in [1,2,3]:
    a=candidates(j);print(j,len(a),a[:2]);np.save('/tmp/v39_%d'%j,a)
