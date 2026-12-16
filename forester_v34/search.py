from twist import *
from scipy.integrate import cumulative_trapezoid
def save(name,x,cols):np.savetxt(name+'.csv',x,delimiter=',',header=cols,comments='',fmt='%.8f')
def matrix(a,p,mode,sh,rad):
 u,l=bounds(a,p,mode,sh)
 return np.maximum(np.maximum(u[1,:,None],l[1]),rad)-np.minimum(np.minimum(u[0,:,None],l[0]),-rad)
def route(step,p=.60,sh=.35,rad=.12,k=24):
 a=np.deg2rad(np.arange(0,90+.01,step))
 W=matrix(a,p,'split',sh,rad)
 value,q=path(W,round(k/step),-1)
 v=np.arange(0,len(q)-1+.001,.05)
 t,l=[np.deg2rad(step*np.interp(v,np.arange(len(q)),q[:,j])) for j in [0,1]]
 U=bounds(t,p,'split',sh)[0];L=bounds(l,p,'split',sh)[1]
 lo=np.minimum(np.minimum(U[0],L[0]),-rad);hi=np.maximum(np.maximum(U[1],L[1]),rad)
 # height = support in direction b - pi/2: projection at that angle is -x*cos b+y*sin b
 def support(theta,upper):
    s,c=np.sin(theta),np.cos(theta)
    if upper:return np.maximum((body@np.array([-c,s])).max(0)+p*c,(sh+p)*c+1.35*s+.14)
    return np.maximum.reduce([(p-.5)*c+1.04*s+.22,(p+.53)*c+1.10*s,(p+1.476)*c+.8*s,(p+.14)*c+.75*s])
 h1=support(t,True);h2=support(l,False);h=np.maximum(h1,h2)
 # no slip for whichever segment is lower, dY=h*d(angle)
 dy=np.diff(t)*((h1[:-1]+h1[1:])>=(h2[:-1]+h2[1:]))+np.diff(l)*((h1[:-1]+h1[1:])<(h2[:-1]+h2[1:]))
 y=np.r_[0,np.cumsum(dy*(h[1:]+h[:-1])*.5)]
 need=-1.5-lo-y;cap=1.5-hi-y
 # minimum total variation of cumulative correction, free starting position
 low,high=need[0],cap[0];amount=0
 for x,z in zip(need,cap):
    if x>high:amount+=x-high;low=high=x
    elif z<low:amount+=low-z;low=high=z
    else:low=max(low,x);high=min(high,z)
 clear=np.min([u[0] for u in collisions(t-l,p)],0)
 z=np.c_[np.degrees(t),np.degrees(l),lo,hi,hi-lo,h,y,clear]
 return z,[step,value,max(hi-lo),min(clear),max(hi+y)-min(lo+y),amount]
if __name__=='__main__':
 rows=[]
 for i,mode in enumerate(['cut','split','separate','modified']):
    a=np.deg2rad(np.arange(0,90.1,.5))
    for p in [-.5,0,.35,.55,.6,.65]:
        w=matrix(a,p,'split' if i==3 else mode,.35 if i==3 else 0,.12)
        for order in [-1,1]:
            rows.append([i,p,order,*[path(w,k*2,order)[0] for k in (0,15,24,30,90)]])
 save('search',rows,'mode,pivot,order,limit0,limit15,limit24,limit30,limit90')
 out=[]
 for step in [1,.5,.25,.125]:
    z,line=route(step);out.append(line);print(line)
 save('check',out,'step,nodes,interpolated,clearance,sweep,correction')
 save('path',z[::5],'chest,pelvis,left,right,width,height,no_slip,drive_gap')
 save('large', [route(.25,rad=.24)[1]],'step,nodes,interpolated,clearance,sweep,correction')
