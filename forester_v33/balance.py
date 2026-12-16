from active import *
# Plane coordinates across the road, along the torso. Vertical reactions.
cz=-np.average(r0['X'][0,:,0]-r0['bx'][0],weights=r0['mass'])
def contact(a):
 s,u=np.sin(a),np.cos(a)
 points=[]
 for name,m,x,y,z,w,h,l in boxes[:-1]+[('head',0,0,0,4.175,1.21,1.16,1.55)]:
    xx=x-w/2;yy=y+h/2
    points.append((xx*u-yy*s,xx*s+yy*u,z-l/2,z+l/2))
 points.extend([(.50*u-1.04*s-.22,.50*s+1.04*u,1.5,1.556),(-1.35*s-.14,1.35*u,2.8,2.8),(-.53*u-1.10*s,-.53*s+1.10*u,0,0)])
 p=min(points);same=[q for q in points if abs(q[0]-p[0])<1e-8 and abs(q[1]-p[1])<1e-8]
 return p[0],p[1],min(q[2] for q in same),max(q[3] for q in same)
def test(deg,step=5):
 a=np.radians(deg);s,u=np.sin(a),np.cos(a)
 low,x,z0,z1=contact(a);h=-low
 # from elbow/hip axes, residual horizontal length after touching floor
 re=np.sqrt(max(0,1.85**2-(h-.14-1.35*s)**2))
 rk=np.sqrt(max(0,2.5**2-(h-.32-.43*s)**2))
 e,k,z=np.meshgrid(np.radians(np.arange(-180,180,step)),np.radians(np.arange(-90,91,step)),np.linspace(z0,z1,7),indexing='ij')
 xe=1.35*u+re*np.sin(e);ze=2.8+re*np.cos(e)
 xk=.43*u+rk*np.sin(k);zk=-rk*np.cos(k)
 X=cx*s-x;Y=cz-z
 det=(xe-x)*(zk-z)-(xk-x)*(ze-z)
 with np.errstate(divide='ignore',invalid='ignore'):
    fe=weight*(X*(zk-z)-(xk-x)*Y)/det
    fk=weight*((xe-x)*Y-X*(ze-z))/det
    fb=weight-fe-fk
    score=np.maximum(fe*re/68.937,fk*rk/356.07)
    ok=(fe>=0)&(fk>=0)&(fb>=0)&(h-.14-1.35*s<=1.85)
    score=np.where(ok,score,np.inf)
 i=np.unravel_index(np.argmin(score),score.shape)
 if not np.isfinite(score[i]):return [deg,h,x,cz,re,rk]+[np.nan]*9
 return [deg,h,x,cz,re,rk,*[v[i] for v in [score,fe,fk,fb,xe,ze,xk,zk,z]]]
if __name__=='__main__':
 print('CG',cx,cz)
 for step in [5,2]:
    rows=np.array([test(d,step=step) for d in range(0,91)])
    print(step,sum(rows[:,6]<=1),rows[rows[:,6]>1,0],rows[-1].round(3))
    save('supports'+str(step),rows,'angle,h,edge,cg_long,lever_E,lever_K,use,elbow,knee,base,xE,zE,xK,zK,zBase')
