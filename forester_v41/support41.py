from static41 import *
def choose(a):
 P,J,K,D,q=state(a)
 B=P.world(np.array([-1.87,1.042,3.95]))
 rng=np.random.default_rng(5)
 vals=[]
 for j in [1,2,3]:
    n=40000
    d=np.c_[rng.uniform(*[(.6,1.02),(.05,.34),(.98,1.12)][j-1],n),np.full(n,.48 if j==1 else .5),rng.uniform(*[(5.8,6.55),(-3.8,-2.55),(-3.8,-2.55)][j-1],n)]
    h=rng.uniform(0,2*np.pi,n)
    k,ok,cap=joints(P,j,d,h)
    ix=np.where(ok)[0][:700]
    ix=ix[filterbody(P,np.broadcast_to(J[j],k[ix].shape),k[ix],d[ix],.14 if j==1 else .32,100)]
    vals.append(np.c_[d[ix],h[ix],k[ix],cap[ix]])
 print(a,list(map(len,vals)),flush=True)
 if not all(map(len,vals)):return
 n=6000
 m=np.stack([v[rng.integers(len(v),size=n)] for v in vals],axis=1)
 E=np.tile(K,(n,1,1));F=np.tile(D,(n,1,1));E[:,1:]=m[:,:,4:7];F[:,1:]=m[:,:,:3]
 ok=(cross(dict(J=J,K=E,D=F))>.01)&(F[:,3,0]-F[:,2,0]>.76)
 for i in np.where(ok)[0][:400]:
    q['limits'][0,1:]=m[i,:,7]
    x=lp(P,J,E[i],F[i],q,B)
    if np.isfinite(x[0]):
        print('found',x,m[i],flush=True)
        return m[i]
if __name__=='__main__':
 for a in [15.9,20,30,45,60]:choose(a)
