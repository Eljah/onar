from math import *
import numpy as np
from scipy.optimize import minimize
from pack import boxes
G=.00981
core=[(6264,0,0),(180,-1.91,.9),(1200,-.77,2),(3000,-.97,3.03),(400,-.55,2.1),(300,0,4.1),(700,-.56,.6),(1140,0,2.8)]+[(m,x,z) for _,m,x,y,z,*_ in boxes]
mx=sum(m*x for m,x,z in core);mz=sum(m*z for m,x,z in core)
M=sum(m for m,x,z in core)+2*(1807+900+600+980+250)
assert M==31695
W=M*G/2
def state(a,v,span,mu=.35):
 H,d,F,Q=v
 si,co=sin(radians(a)),cos(radians(a))
 sx=-2.8*co;sz=H+2.8*si
 wx=d-span;dx=wx-sx;dz=.48-sz
 L=hypot(dx,dz);t=(L*L+1.85**2-1.95**2)/(2*L*L);b=sqrt(max(0,1.85**2/L**2-t*t))
 ex=sx+t*dx+b*dz;ez=sz+t*dz-b*dx
 R=hypot(d,H-.5);r2=R*R+.13**2
 l=sqrt(max(0,6.25-r2/4))/R
 k=d/2+l*(H-.5);z=(H+.5)/2+l*d
 hip=degrees(atan2(-k,H-z))+90-a
 ankle=degrees(atan2(k-d,z-.5))
 knee=acos(min(1,r2/12.5-1))
 cyl=sqrt(2.08**2+.53**2+2*2.08*.53*cos(knee+radians(26)))
 arm=540*(sx+ex)/2+260*ex+407*(ex+wx)/2+600*wx
 cg=(mx*si-mz*co+2*arm+900*k+600*(k+d)+1960*d+250*(d+1.67)+250*(d+.44*(k-d)))/M
 V=W-F;Ta=W*(cg-d)+F*span
 Ts=F*dx+sz*Q-G*(arm-1807*sx)
 Te=(F-G*(407/2+600))*(wx-ex)+ez*Q
 lever=.53*2.08*sin(knee+radians(26))/cyl
 bore=pi*.24**2/4;rod=bore-pi*.13**2/4
 ratios=[abs(Ts)/68.937,abs(Te)/49.851,abs(Ta)/(V*1.55)]
 for tool in [d+1.67,d+.44*(k-d)]:
    Th=-V*d-Ta+H*Q+G*(900*k/2+600*(k+d)/2+980*d+250*tool)
    Tk=-V*(d-k)-Ta+z*Q+G*(600*(d-k)/2+980*(d-k)+250*(tool-k))
    Tfoot=-Ta+.5*Q+G*250*max(0,tool-d)
    aa=bore if Tk>=0 else rod
    pk=(abs(Tk)*.001*1.25/.90/lever+.8*(bore+rod-aa))/aa
    ratios.extend([abs(Th)/356.07,pk/33,abs(Tfoot)/111.666])
 gap=H-2.045*co+.39*si
 limits=[gap,3.799-L,L-.1,ez-.2,hip/40+168.66/40,(20.55-hip)/40,(ankle+14)/30,(51-ankle)/30,cyl-1.61,2.518-cyl,(mu*F-abs(Q))/50,(mu*V-abs(Q))/50,z-.32]
 return locals()
def opt(a,span,seed,mu=.35,fix=False):
 def cons(x):
    r=state(a,[x[0],x[1],100*x[2],100*x[3]],span,mu)
    return np.r_[r['limits'],x[4]-np.array(r['ratios'])]
 res=minimize(lambda x:x[4],seed,method='SLSQP',constraints=dict(type='ineq',fun=cons),bounds=[(2.045,2.045) if fix else (.65,3),(0.2,4),(.001,1.48),(-.7,.7),(0,10)],options={'ftol':1e-9,'maxiter':100})
 return res.x,min(cons(res.x))
if __name__=='__main__':
 for span in [5.2,5.4,5.6]:
    x=[2.045,1.5,.68,0,1]
    for a in range(0,96,5):
        x,e=opt(a,span,x,fix=a==0)
        print(span,a,x.round(3),round(e,4))
        if e<-.01:break
