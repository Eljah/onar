from geometry import *
from anchors import dz
sys.path.insert(0,str(root/'forester_v32'))
from cycle import cycle
def mass():
 r=cycle(.2);p=r['X'][0];kg=np.array(r['mass'])
 X=p[:,1]-r['H'][0];Z=r['bx'][0]-p[:,0]
 upper=np.ones(len(X),bool);upper[-19:-16]=False
 for j in [-16,-8]:
    upper[j:j+4]=False
    X[j+4:j+8 if j!=-8 else None]-=.35
 return (kg*(X-.60))[upper].sum(),(kg*(X-.60))[~upper].sum(),(kg@Z+500*1.8),kg.sum()+500
def contact(m,i):
 t=m['t'][i];s,c=np.sin(t),np.cos(t);h=m['h'][i];x=m['x'][i]
 pts=[]
 for name,_,X,Y,Z,W,H,L in boxes[:-1]:
    for y in (Y-H/2,Y+H/2):
        if abs(h+(X-W/2-.6)*c-y*s)<1e-6:pts.append((x+(X-W/2-.6)*s+y*c,Z-L/2,Z+L/2))
 if abs(h-.95*c-1.35*s-.14)<1e-6:pts.append((x-.95*s+1.35*c,2.8,2.8))
 assert pts
 return min(v[0] for v in pts),max(v[0] for v in pts),min(v[1] for v in pts),max(v[2] for v in pts)
def test(m,i,step=41,limit=90,extension=0,forward=False):
 e,k=[tuple(y[i] for y in m[q]) for q in ['e','k']]
 t,u=m['t'][i],m['u'][i]
 A,B,C,M=m['mass'];cx=m['x'][i]+(A*np.sin(t)+B*np.sin(u))/M;cz=C/M;W=M*.00981
 lo,hi,l,r=contact(m,i)
 if m.get("final") and abs(r-1.75)<1e-6:l,r=-.30,3.95
 if abs(r-1.75)<1e-6:r+=extension
 xb=np.clip(cx,lo,hi)
 def points(v,ang):
    x=np.linspace(v[4],v[5],step)
    alpha=np.degrees(np.arcsin(np.clip(((x-v[0])*np.cos(ang)+v[3]*np.sin(ang))/np.hypot(v[1],v[3]),-1,1)))
    return x[abs(alpha)<=limit+1e-7]
 xe=points(e,t);xk=points(k,u)
 if m.get("final"):
    from work import gap
    # Filter contact candidates against same-side pelvic drive, upper elbow branch only.
    def safe(v,xx,R,Z,sgn):
        f=np.linspace(0,1,101)[:,None];dx=v[0]+f*(xx-v[0])-m["x"][i];dy=R+v[3]*(1-f)-m["h"][i];z=Z+sgn*f*dz(v,xx)
        points=np.stack([.6+dx*np.sin(u)+dy*np.cos(u),dx*np.cos(u)-dy*np.sin(u),z],axis=-1)
        if "radius" in m:
            X,Y,Z=points.transpose(2,0,1)
            distance=np.hypot(np.maximum(np.hypot(X,Z)-m["radius"],0),np.maximum(abs(Y-1.04)-.06,0))
            return xx[distance.min(0)>R+np.hypot(v[1],v[3])/200]
        return xx[gap(None,points.reshape(-1,3),1)[m.get("parts",[0,1,2,3])].min(0).reshape(101,len(xx)).min(0)>R+np.hypot(v[1],v[3])/200]
    if m.get("arm",True):xe=safe(e,xe,.14,2.8,1)
    if m.get("leg",True):xk=safe(k,xk,.32,0,-1)
 result=[m['a'][i],m['b'][i],cx,cz,xb,l,r]
 if not len(xe)*len(xk):return result+[np.nan]*10
 xe=np.r_[xe,xe][:,None];ze=2.8+dz(e,xe)*np.repeat([1,1] if m.get("final") else [1,-1],len(xe)//2)[:,None]
 zk=(1 if forward else -1)*dz(k,xk)
 # Eliminate the larger lateral lever by choosing knee load as free variable when elbow lever is nonzero.
 de=xe-xb;dk=xk-xb
 with np.errstate(divide='ignore',invalid='ignore'):
    a=(cx-xb)*W/de;b=-dk/de
    lower=np.zeros_like(b);upper=lower+356.07/k[1]
    def le(p,q): # p*fk <= q
        nonlocal lower,upper
        lower=np.where(p<0,np.maximum(lower,q/p),lower)
        upper=np.where(p>0,np.minimum(upper,q/p),upper)
        upper=np.where((p==0)&(q<0),-1,upper)
    le(-b,a);le(b,68.937/e[1]-a);le(1+b,W-a)
    le(b*(ze-l)+zk-l,W*(cz-l)-a*(ze-l))
    le(-b*(ze-r)-zk+r,-W*(cz-r)+a*(ze-r))
    fk=np.where(1+b>0,upper,lower);fe=a+b*fk
    good=(upper>=lower-1e-8)&(abs(de)>1e-8)&np.isfinite(fe)
    if not good.any():return result+[np.nan]*10
    j,n=np.unravel_index(np.argmax(np.where(good,fe+fk,-np.inf)),b.shape)
    E,K=fe[j,n],fk[j,n];F=W-E-K
    Z=(W*cz-E*ze[j,0]-K*zk[n])/F if F>1e-7 else l
    assert abs(E*xe[j,0]+K*xk[n]+F*xb-W*cx)<1e-5 and l-1e-5<=Z<=r+1e-5
    return result+[xe[j,0],ze[j,0],xk[n],zk[n],E,K,F,Z,E*e[1],K*k[1]]
newpads=[('extra'+str(s),25,-1.75,s*.982,2.75,.24,.12,.4) for s in [-1,1]]
def modified(m):
 # 450 kg joint + 50 kg pads, in place of the 500 kg point allowance
 A,B,C,M=m['mass'];return A-50*2.35,B,C+50*.95,M
if __name__=='__main__':
 m=motion();base=mass();rows=[]
 for name,ext,lim,fwd in [('original',0,90,False),('forward',0,90,True),('pads30',1.20,30,False),('pads45',1.20,45,False)]:
    m['mass']=base
    if ext:m['mass']=modified(m)
    for step in (41,81,161):
        q=np.array([test(m,i,step,lim,ext,fwd) for i in range(len(m['a']))])
        ok=np.isfinite(q[:,7])
        print(name,step,ok.sum(),flush=True)
        rows.append([len(rows)//3,step,lim,ok.sum(),len(q)])
        if step==81:save(name,q,'chest,pelvis,cx,cz,baseX,minZ,maxZ,xe,ze,xk,zk,elbow,knee,body,baseZ,shoulderMoment,hipMoment')
 save('counts',rows,'case,grid,angleLimit,balanced,total')
