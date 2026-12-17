from relay import *
def clearance(p,r):
 p=p.reshape(-1,3);r=r.reshape(-1,3).copy();r[:,1]=abs(r[:,1])
 g=np.minimum(original(None,r,1)[:3].min(0),sector(r,0))
 for name,m,x,y,z,w,h,l in boxes+extra:
    v=r if name=='seat' else p
    if name=='seat':w=.40
    d=np.maximum(0,abs(v-[x,y,z])-np.array([w,h,l])/2)
    g=np.minimum(g,norm(d))
 return g
def both(p,r,i,b,n=120):
 def segment(v):
    v=v[:,b:b+2,i];return v[:,0:1]+np.diff(v,axis=1)*np.linspace(0,1,n+1)[None,:,None]
 return clearance(segment(p),segment(r)).reshape(len(p),-1).min(1)-(.14 if i<2 else .32)-norm(p[:,b,i]-p[:,b+1,i])/(2*n)
