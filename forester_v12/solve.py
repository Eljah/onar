from rise import *
from scipy.ndimage import gaussian_filter1d
# Wrench balance per side in 2D about ankle ground origin.
def simulate(dt=.05,extra=420,slope=0,drag=.025,scale=1,phase=0,save=None):
 t=np.linspace(0,38,round(38*scale/dt)+1)
 dt=38*scale/(len(t)-1)
 M,pts=zip(*(masspoints(u,extra) for u in t))
 m=M[0];p=np.array(pts)
 d2=np.diff(np.pad(p,((1,1),(0,0),(0,0)),mode='reflect'),n=2,axis=0)/dt**2
 ang=np.deg2rad(slope)
 f=(d2+9.81*point(sin(ang),cos(ang)))*m[None,:,None]/1000
 def col(a):return a[:,None]
 def mom(p,f):return p[...,0]*f[...,2]-p[...,2]*f[...,0]
 def about(o,i,j):return col(mom(p[:,i:j]-o[:,None,:],f[:,i:j]).sum(1))
 H,U,F,S,E,W,K,A=np.moveaxis(np.array([pose(x) for x in t]),1,0)
 B=H+.43*Y
 beta=np.arccos(((K-B)*(A-K)).sum(1)/6.25)
 lever=.5*abs(np.sin(beta+np.deg2rad(phase)))
 V=col(f[:,:,2].sum(1)/2);T=col(f[:,:,0].sum(1)/2);Q=col(mom(p,f).sum(1)/2)
 base=col(np.array([1-smooth((s-15)/3) for s in t]))
 mu=col(np.array([drag*smooth(s/1.5)*smooth((15-s)/1.5) for s in t]))
 def checks(r):
    v=V-r;rx=-mu*r;fx=T-rx;mx=Q-col(W[:,0])*r
    cop=mx/np.maximum(.001,v)
    pressure=v/(2*1.07*np.maximum(1.55-abs(cop),1e-6))
    track=r/(1.80*.58)
    def hand(o,i):return (col(W[:,0]-o[:,0])*r+col(o[:,2])*rx-about(o,i,15))
    def leg(o,i):return mx-col(o[:,0])*v+col(o[:,2])*fx-about(o,i,26)
    sh=abs(hand(S,8));el=abs(hand(E,11))
    hip=leg(B,22);knee=leg(K,23);ankle=abs(leg(A,25))
    tie=1.25*abs(knee)/col(lever)
    gh=1.25*abs(hip-knee)/(2.05*.94);gk=1.25*abs(knee)/(2*.94)
    ratios=[r/100,sh/200,el/120,abs(hip)/300,abs(knee)/300,ankle/150,pressure/80,track/80,gh/220,gk/220,tie/1250,abs(fx)/np.maximum(.00001,v)/.45]
    return dict(hand=r,foot=v,handX=rx,footX=fx,COP=cop,foot_kPa=pressure,track_kPa=track,shoulder=sh,elbow=el,hip=abs(hip),knee=abs(knee),ankle=ankle,rod=tie,gftH=gh,gftK=gk,mu=abs(fx)/np.maximum(.001,v),util=np.maximum.reduce(ratios))
 r=base*np.linspace(0,105,421)
 cost=checks(r)['util']
 # smooth the reaction before enforcing zero at release
 opt=np.take_along_axis(r,np.argmin(cost,axis=1)[:,None],1)
 r=np.minimum(105*base,gaussian_filter1d(opt,.21*scale/dt,axis=0))
 val=checks(r);u=val['util'][:,0]
 data=dict(t=t*scale,Hx=H[:,0],Hz=H[:,2],body_deg=np.degrees(np.arctan2(U[:,0],U[:,2])),knee_deg=np.degrees(beta),lever=lever,COMx=(p[:,:,0]*m).sum(1)/sum(m),ZMP=(Q/V)[:,0],supportX=W[:,0],**{k:a[:,0] for k,a in val.items()})
 if save:np.savetxt(save,np.column_stack(list(data.values())),delimiter=',',header=','.join(data),comments='',fmt='%.7f')
 return data
if __name__=='__main__':
 data=simulate(save='results/rise.csv')
 for key,v in data.items():print(key,round(v.min(),3),round(v.max(),3),round(data['t'][v.argmax()],2))
 for j in range(0,500,20):print(*[round(data[k][j],2) for k in ['t','hand','COP','foot_kPa','elbow','knee','util']])
