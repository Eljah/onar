from lean51 import *
def geom51(Q,v,d):
 p=Q.local(v);l=A.local(v)
 def gap(j,b):
    seg=v[b+1,j]-v[b,j]
    u=v[b,j]+np.linspace(0,1,161)[:,None]*seg
    a=Q.local(u);r=A.local(u)
    return np.minimum(clearance(a,r),sector(r,d)).min()-(.14 if j<2 else .32)-norm(seg)/320
 return [gap(j,b) for j in range(4) for b in range(2)]
if __name__=='__main__':
 for y in [0,3,6,9,12,14,15]:
    d,Q,v=rotating(y)
    print(y,round(d,3),np.round([*geom51(Q,v,d),wall(Q)[0],gaps(Q,v,d)[1],mass(Q,v)[0][2]+1.36,load(Q,v)[0]],3),flush=True)
