from limbs import *
def options(m,i,arm,side,lift,n=72,g=.2,ankle=True):
 J=joint(m,arm,side,lift)[i];rad=.14 if arm else .32
 x,z=np.meshgrid(np.arange(-1,1.01,g),np.arange(2.8,6.61,g) if arm else np.arange(-4.8,.01,g))
 D=np.c_[x.ravel(),np.full(x.size,.48 if arm else .50),z.ravel()]
 K,ok,cap=chains(J,D,arm,n)
 theta=m['t' if arm else 'u'][i]
 good=ok[:,None]&(abs(K[:,:,0])<=1.5-rad)&(K[:,:,1]>=rad)&(abs((K-J)@np.array([np.cos(theta),-np.sin(theta),0]))<=.707107*(1.85 if arm else 2.5))
 if not arm and ankle:
    good&=K[:,:,1]-.5>=2.5*np.cos(np.radians(51))
 rows=[]
 for offset in ([0] if arm else [0,.4,.8,1.2,1.55]):
    P=D+[0,0,offset]
    lever=np.where(good,norm((K-P[:,None,:])[:,:,[0,2]]),np.inf)
    d=norm((P-J)[:,[0,2]])
    f=np.minimum((68.937 if arm else 356.07)/np.maximum(d,1e-8),cap/np.maximum(lever.min(1),1e-8))
    if offset:f=np.minimum(f,111.666/offset)
    rows.append(np.c_[P,f,D,K[np.arange(len(D)),lever.argmin(1)]])
 a=np.vstack(rows);return a[a[:,3]>0]
def case(m,i,lift,g,n,ankle=True):
 return [options(m,i,arm,side,lift,n,g,ankle) for arm in [True,False] for side in [-1,1]]
if __name__=='__main__':
 m=poses();rows=[]
 for h in [.05,.30,.60,1.0]:
    for ankle in [True,False]:
        for i in range(0,len(m['a']),48):
            opts=case(m,i,h,.2,72,ankle)
            row=[h,ankle,m['a'][i],m['b'][i]]
            for off in [0,.4,.8,1.2,1.55]:
                q=[v[v[:,2]-v[:,6]<=off+1e-6] for v in opts]
                row.append(support([(v[:,:3],v[:,3]) for v in q],m['cx'][i],m['cz'])/m['W'])
            rows.append(row)
        print(h,ankle,np.round(rows[-20][4:],3),np.min(np.array(rows[-20:])[:,4:],axis=0).round(3),flush=True)
 save('shift',rows,'lift,ankle,chest,pelvis,zero,shift40,shift80,shift120,shift155')
