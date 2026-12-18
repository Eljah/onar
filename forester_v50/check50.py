from target import *
def candidate(d,phi=10,psi=-10):
 Q,v=model(d,phi,psi)
 for j,sign in [(0,-1),(1,1)]:
    for i,(l,e,x) in enumerate([(1.85,phi,1.34),(1.95,psi,1.)]):
        t=np.radians(e);dx=sign*x-v[i,j,0]
        v[i+1,j]=v[i,j]+[dx,np.sin(t)*np.sqrt(l*l-dx*dx),-np.cos(t)*np.sqrt(l*l-dx*dx)]
 return Q,v
def moments(Q,v):
 cg,T=mass(Q,v)
 ratios=[];values=[]
 for j in range(4):
    foot=j>=2
    f=W/2 if foot else 0
    anchor=np.array([v[2,j,0],0,cg[2]])
    for i,lim in enumerate(([356.07,C[j-2],111.666] if foot else [68.937,49.851])):
        x=f*(anchor-v[i,j])-((v[i+1:,j]-v[i,j])*wt[i+1:,j,None]).sum(0)
        val=norm(np.cross(x,[0.,1.,0.]))
        ratios.append(val/lim);values.append(val)
 return np.r_[cg[2],cg[2]+1.36,T,max(ratios),values[:2],values[4:7]]
def gaps(Q,v,d):
 l=Q.local(v);k=A.local(v)
 def clearance50(p,r):
    g=np.minimum(clearance(p,r),sector(r,d))
    return g
 def test(j,b):
    step=(v[b+1,j]-v[b,j])/400
    samples=v[b,j]+np.arange(401)[:,None]*step
    return min(clearance50(Q.local(samples),A.local(samples)))-(.14 if j<2 else .32)-norm(step)/2
 link=min(test(j,b) for j in [0,2] for b in [0,1])
 wrist=min(clearance50(l[2,:2],k[2,:2]))-.48
 crossGap=cross(dict(J=v[None,0],K=v[None,1],D=v[None,2]))[0]
 edge=min((1.5-abs(v[:,:,0])-[[.14,.14,.32,.32],[.14,.14,.32,.32],[.48,.48,.37,.37]]).ravel())
 foot=feet(Q,v)
 return [link,wrist,crossGap,edge,foot,clearance46(Q,['seat'])[0]]
if __name__=='__main__':
 for d in [35,40,42,43,44,45,46,48]:
    Q,v=candidate(d)
    print(d,moments(Q,v).round(3),np.round(gaps(Q,v,d),3))
 print(v)
