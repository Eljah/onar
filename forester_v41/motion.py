from reach41 import *
def state(a):
 P=position(a);q=solve(P,data[None,:,:4].copy(),data[None,2:,4],np.array([22.11829231]))
 return P,q['J'],q['K'][0],q['D'][0],q
def target(a):
 P,J,K,D,q=state(a)
 rng=np.random.default_rng(21)
 n=40000
 d=np.c_[rng.uniform(.55,1.01,n),np.full(n,.48),rng.uniform(2.8,3.9,n)]
 h=rng.uniform(0,2*np.pi,n)
 k,ok,_=joints(P,0,d,h)
 ix=np.where(ok&(gap(P.local(d))>.49))[0]
 g=filterbody(P,np.broadcast_to(J[0],k[ix].shape),k[ix],d[ix],.14,100)
 ix=ix[g]
 return d[ix],k[ix],h[ix]
if __name__=='__main__':
 for a in [0,3,5,8,10,12,15,18,20,22,24]:
    d,k,h=target(a);print(a,len(h),d[:1],k[:1],h[:1],flush=True)
