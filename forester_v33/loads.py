from work import *
def norm(v):return np.linalg.norm(v,axis=-1)
def loads(m):
 t=m['t'];H=m['H'];D=m['D'];N=m['N'];T=m['tree'];U=m['U']
 def force(P,kg):
    return kg*.001*(np.diff(np.pad(P,((1,1),(0,0)),mode='edge'),n=2,axis=0)/m['dt']**2+9.81*Z)
 pos=[(kg,H+x*N+z*D) for kg,x,z in core]+[(991,H+.5*N+2.2*D),(500,H)]
 hands=[];legs=[];A0=m['legs'][0][2]
 u=np.linspace(0,length,1001);cg=np.trapezoid(u*rad(u)**2,u)/np.trapezoid(rad(u)**2,u)
 weight=np.where(t<14,0,np.where(t<23,150,110))*(1-r(t,62.75,63))
 # Gravity transfer via two supports as trunk tilts.
 d0,d1=[np.sum((arm[-1]-T)*U,axis=1) for arm in m['arms']]
 f0=.5+.5*(r(t,17.5,18)-r(t,29,30))
 f0+=(r(t,47,48))*((d1-cg)/np.maximum(.1,d1-d0)-.5)
 log=weight[:,None]*.001*(force(T+cg*U,1000))
 for j,(S,E,W,C) in enumerate(m['arms']):
    B,K,A=m['legs'][j]
    leg=[(900,(B+K)/2),(600,(K+A)/2),(980,A),(250,np.array([o[-1] for o in m['poses']]) if j==0 else A+.44*(K-A))]
    legs.append(leg);pos+=leg
    arm=[(540,(S+E)/2),(260,E),(407,(E+W)/2),(600,W)]
    pos+=arm
    def moment(O):
        return norm(sum(np.cross(P-O,force(P,kg)) for kg,P in arm[(2 if O is E else 0):])+np.cross(C-O,(f0 if j==0 else 1-f0)[:,None]*log))
    hands.append([moment(S),moment(E)])
 assert sum(kg for kg,P in pos)==33186
 total=sum(force(P,kg) for kg,P in pos)+log
 torque=sum(np.cross(P,force(P,kg)) for kg,P in pos)+np.cross(T+cg*U,log)
 cop=-torque[:,1]/total[:,2]-A0[:,0]
 out=[]
 for j,(B,K,A) in enumerate(m['legs']):
    def moment(O,i):
        foot=A-.5*Z+cop[:,None]*X
        return abs((np.cross(foot-O,total/2)-sum(np.cross(P-O,force(P,kg)) for kg,P in legs[j][i:]))[:,1])
    out.append([moment(B,0),moment(K,1),moment(A,2)])
 data=np.c_[t,cop,np.max(hands,axis=0).T,np.max(out,axis=0).T]
 return data
if __name__=='__main__':
 for x in [0,-.3,-.6,-.9]:
    m=work(.05,offset=x);z=loads(m)
    for a,b in [(11,31),(43,65),(65,73)]:
        g=z[(z[:,0]>=a)&(z[:,0]<=b)]
        print(x,a,np.round(abs(g).max(0),2),max(norm(W-S).max() for S,E,W,C in m['arms']))
