from stand import *
S=3.90
def arm(t):
 k=angles(5.15);m=angles(S)
 v=2*t
 if t<.5:l,h=k,[-62,-8]
 else:l,h=[-62,-8],m;v-=1
 q=v**3*(10-15*v+6*v*v)
 return shape(70,H0,D0,*((1-q)*np.array(l)+q*np.array(h)))
def onward(a,x):
 def c(x):
    r=state(a,[H0,D0,x[0]*100,x[1]*100],S)
    return np.r_[r['limits'],x[2]-np.array(r['ratios']),x[2]-abs(x[1])*100/(.35*min(x[0]*100,W-x[0]*100))]
 res=minimize(lambda x:x[2],x,method='SLSQP',constraints=dict(type='ineq',fun=c),bounds=[(.1,1.5),(-.5,.5),(0,3)],options=dict(ftol=1e-10))
 return res.x
if __name__=='__main__':
 print(angles(S))
 x=[1.05,0,1]
 for a in range(70,91):
    x=onward(a,x);r=state(a,[H0,D0,*x[:2]*100],S)
    print(a,x.round(3),min(gap(r)),r['L'],min(r['limits']))
 print(min(arm(t)['wz'] for t in np.linspace(0,1,101)))
def smooth(v):return v**3*(10-15*v+6*v*v)
x=[1.05,0,1];arr=[]
for angle in range(70,91):
 x=onward(angle,x);arr.append(x[:2]*100)
forces_fn=CubicSpline(np.arange(70,91),arr)
def cycle(t):
 if t<90:
    a=70*smooth(t/90);r=state(a,entry(a),5.15);U=0;phase=0
 elif t<100:
    r,U=settle(smooth((t-90)/10));phase=1
 elif t<120:
    r=arm((t-100)/20);U=reactions(r);phase=2
 elif t<130:
    q=smooth((t-120)/10);r=state(70,[H0,D0,*forces_fn(70)*q],S);U=(1-q)*reactions(r);phase=3
 else:
    a=70+20*smooth((t-130)/40);r=state(a,[H0,D0,*forces_fn(a)],S);U=0;phase=4
 r.setdefault('wz',.48);r.update(U=U,phase=phase)
 return r
