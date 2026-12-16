from audit import *
from pack import ax,az,H0,B0,D0,radius
from scipy.interpolate import PchipInterpolator
entry=CubicSpline(np.arange(71),np.loadtxt('entry.csv',delimiter=',',skiprows=1)[::10,1:5])
def shape(a,H,d,alpha,beta):
 r=state(a,[H,d,0,0],5.15)
 sx,sz=r['sx'],r['sz']
 ex=sx+1.85*sin(radians(alpha));ez=sz-1.85*cos(radians(alpha))
 wx=ex+1.95*sin(radians(beta));wz=ez-1.95*cos(radians(beta))
 arm=540*(sx+ex)/2+260*ex+407*(ex+wx)/2+600*wx
 cg=r['cg']+2*(arm-r['arm'])/M
 r.update({n:v for n,v in locals().items() if n in ('ex','ez','wx','wz','arm','cg','alpha','beta')})
 return r
def calc(r,U=0):
 H,d,k,z,cg,lever,sx,ex,ez,wx,wz,arm,sz,F,Q,si,co=[r[n] for n in 'H d k z cg lever sx ex ez wx wz arm sz F Q si co'.split()]
 x=ax*si-az*co
 V=W-F-U
 P=W*(cg-d)+(d-wx)*F+(d-x)*U
 Ts=F*(wx-sx)+sz*Q-G*(arm-1807*sx)
 Te=(F-G*803.5)*(wx-ex)+ez*Q
 ps=[]
 for tool in [d+1.67,d+.44*(k-d)]:
    Th=-V*d-P+H*Q+G*(900*k/2+600*(k+d)/2+980*d+250*tool)
    Tk=-V*(d-k)-P+z*Q+G*(600*(d-k)/2+980*(d-k)+250*(tool-k))
    Ta=-P+.5*Q+G*250*max(0,tool-d)
    aa=r['bore'] if Tk>=0 else r['rod']
    pk=(abs(Tk)*.001*1.25/.90/lever+.8*(r['bore']+r['rod']-aa))/aa
    ps.append([abs(Th),pk,abs(Ta)])
 return [V,P/V,Ts,Te,*np.max(ps,axis=0),H+ax*co+az*si-radius]
def reactions(r):
 x=ax*r['si']-az*r['co']
 return W*(r['d']-r['cg'])/(r['d']-x)
def angles(s):
 r=state(70,[H0,D0,0,0],s)
 return [degrees(atan2(r['ex']-r['sx'],r['sz']-r['ez'])),degrees(atan2(r['wx']-r['ex'],r['ez']-.48))]
def replant(t):
 key=[angles(5.15),[-64,4],[-42,54],[-18,62],angles(1.95)]
 v=min(int(t),len(key)-2);q=t-v;q=q**3*(10-15*q+6*q*q)
 return shape(70,H0,D0,*((1-q)*np.array(key[v])+q*np.array(key[v+1])))
def settle(t):
 r=state(70,entry(70)*[1,1,1-t,1-t],5.15);r['wz']=.48
 return r,t*reactions(r)
if __name__=='__main__':
 print(angles(5.15),angles(1.95))
 for t in np.arange(0,4.01,.5):
    r=replant(t);print(t,np.round([r['wx']-D0,r['wz'],r['beta']-r['alpha'],*gap(r)[2:4],reactions(r),*calc(r,reactions(r))[:4]],3))
