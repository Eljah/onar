from pivot52 import *
tilt=55.
height=seatheight(tilt);targetZ=-1.46
def down(t):
 p=angle+(tilt-angle)*t
 return swivel(pose(y0+(height-y0)*t,z0+(targetZ-z0)*t,13*(1-t),138+22*t,180),p)
start=down(1)
def upArm(t):
 Q,L,v,d,c,g=start
 knots=np.array([[*map(polar,np.diff(v[:,1],axis=0))],[-52,0],[-35,60],[-10,66],[12,68],[45,84],[90,114],[135,155],[160,180]])
 a,b=[np.interp(t,np.linspace(0,1,len(knots)),u) for u in knots.T]
 return Q,L,arm(v,1,a,b),d,c,g
def bend(t):
 Q,L,v,d,c,g=start
 d=d+tilt-angle
 h=d+(44-d)*t
 Q=torso(h,0);Q.o=L.o.copy();v=v.copy()
 v[0,:2]=Q.world(A.local(V[0,:2]))
 for i in [0,1]:v=arm(v,i,160+10*t,180+10*t,1.347-.007*t,1.008-.008*t)
 return Q,L,v,h+angle-tilt,c,g
def up(t):
 return swivel(lean(1,height+t*(y0-height),targetZ+t*(z0-targetZ)),tilt+(angle-tilt)*t)
if __name__=='__main__':
 print('joins',*[np.max(abs(f(1)[2]-g(0)[2])) for f,g in [(down,upArm),(upArm,bend),(bend,up)]])
 for f in [down,upArm,bend,up]:
    for t in np.linspace(0,1,9):
        s=f(t);Q,L,v,d,c,g=s
        load0=run(s,7 if f==down else 10,seat=f in (upArm,bend))
        print(f.__name__,t,g,round(d,1),np.round([L.world(P)[1],*gaps52(s)[:4],gaps52(s)[5],*load0[[0,7]]],3),flush=True)
