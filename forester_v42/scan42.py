from stage import *
def scan(a,j,x,z):
 P=pose42(a);h=np.arange(0,6.28,.01)
 D=np.tile([x,.48 if j==1 else .50,z],(len(h),1))
 old=P.T
 if j>1:P.T=P.L
 K,g,_=joints(P,j,D,h);P.T=old
 v=np.stack([np.tile(P.Js[j],(len(h),1)),K,D],axis=1)[:,:,None,:]
 m=P.local(v);n=P.low(v)
 for b in [0,1]:
    g&=both(m,n,0,b,40)>(.19 if j>1 else .01)
 if j==1:g&=clearance(P.local(D),P.low(D))>.49
 return h[g]
if __name__=='__main__':
 for j,x,z in [(2,-.85,-3.69),(2,-.8,-3.2),(2,-.7,-3),(1,.9,6.25),(1,.8,6.15)]:
    print(j,x,z)
    for a in [45,55,60,65,70,75,80,85,90]:
        h=scan(a,j,x,z)
        print(a,[(round(float(r[0]),2),round(float(r[-1]),2)) for r in np.split(h,np.where(np.diff(h)>.02)[0]+1) if len(r)])
