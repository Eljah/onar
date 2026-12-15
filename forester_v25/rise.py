from check import *
def run(handN=22,delay=0,dx=0,dt=.05,scale=1,details=False):
 t=np.arange(0,12.001,dt);p=[state(u,True,dx=dx) for u in t]
 H=np.array([o[0] for o in p]);D=np.array([o[1] for o in p]);N=np.array([o[2] for o in p])
 parts=[masses(o) for o in p];x=np.array([[v for m,v in part] for part in parts]);m=np.array([m for m,v in parts[0]],float)
 m[[10,19]]+=420;m[0]+=1500-1006;m[7]=0
 x=np.concatenate([x,np.stack([H+row[2]*N+row[3]*Y+row[4]*D for row in boxes],axis=1)],axis=1)
 m=np.r_[m,[row[1] for row in boxes]]
 f=(np.diff(np.pad(x,((1,1),(0,0),(0,0)),mode='edge'),n=2,axis=0)/(dt*scale)**2+9.81*Z)*m[None,:,None]*.001
 hand=handN*(1-r(t,2+delay,3.25+delay))
 v=f.sum(1);cop=(x[:,:,:2]*f[:,:,2:]-x[:,:,2:]*f[:,:,:2]).sum(1)/v[:,2:]
 foot=v[:,2]-2*hand;cx=(cop[:,0]*v[:,2]-2*hand*(3.02-1.2*dx))/foot;cy=cop[:,1]*v[:,2]/foot
 press=foot/2/(1.07-2*abs(cy))/(3.10-2*abs(cx))
 rows=[];axes=[]
 for j in range(2):
    B,K,A,S,E,_,_,W,C=np.array([o[3][j][:9] for o in p]).transpose(1,0,2)
    k=8+j*9;R=v/2-hand[:,None]*Z;G=A+np.c_[cx,cy,t*0];G[:,2]=0
    def moment(O,offset):
        sl=slice(k+offset,k+4-(j if offset==2 else 0))
        return (np.cross(G-O,R)-np.cross(x[:,sl]-O[:,None],f[:,sl]).sum(1))[:,1]
    th,tk,ta=[moment(O,i) for i,O in enumerate([B,K,A])]
    beta=np.arccos(dot(B-K,K-A)/6.25)
    arm=.53*2.08*np.sin(beta+np.deg2rad(26))/np.sqrt(2.08**2+.53**2+2*2.08*.53*np.cos(beta+np.deg2rad(26)))
    ab=pi*.24**2/4;ar=ab-pi*.13**2/4;aa=np.where(tk>=0,ab,ar)
    pk=(abs(tk)*.001*1.25/.90/arm+.8*(ab+ar-aa))/aa
    ph=abs(th)*1.25/(15.708*.88)+.8;pa=abs(ta)*1.25/(4.926*.88)+.8
    def handtorque(O,offset):
        sl=slice(k+offset,k+9)
        return norm(np.cross(W-O,hand[:,None]*Z)-np.cross(x[:,sl]-O[:,None],f[:,sl]).sum(1))
    axes.append((th,tk,ta,beta,arm,S,E,W,B,K,A,ph,pk,pa))
    rows.append(np.c_[abs(th),abs(tk),abs(ta),ph,pk,pa,handtorque(S,4),handtorque(E,6),norm(S-W)])
 base=np.min([H[:,2]-a[2]*D[:,0]+a[4]*D[:,2]-.5*(a[5]*D[:,0]+a[7]*D[:,2]) for a in boxes],axis=0)
 if details:return locals()
 return np.c_[t,H[:,0],H[:,2],hand,cx,press,base,np.maximum(*rows)],p,m.sum()
if __name__=='__main__':
 a,p,m=run();print(m,a.max(0),a.min(0));print(a[a[:,11].argmax()]);print(min(gaps(o) for o in p))
