from profile45 import *
z=.90
rail=point(z);pad=np.array([-1.87,-1.042,-.30])
slope=.175/(z+.30)
switch=np.degrees(np.arctan(slope))
def setup():
 v0[2,2:,2]=vstart[2,2:,2]=-2.24
def initial(h,b):return state(0,h,b,1.347)
def bases():
 setup()
 h0=entry(z,0,27.5)[0];A=initial(h0,27.5)[0]
 B=turn(switch,0,-1.347,1.347,rail,A)[0]
 return h0,A,B
def rock(h):
 h0,A,B=bases()
 if h<=switch:return turn(h,0,-1.347,1.347,rail,A)
 return turn(h,0,-1.347,1.347,pad,B)
def feet(Q,v):
 g=100
 for n,m,x,y,Z,w,H,L in boxes+extra:
    center=Q.world(np.array([x,y,Z]))
    for foot in v[2,2:]:
        g=min(g,norm(np.maximum(0,abs(center-foot+[0,.25,0])-np.array([w,H,L])@abs(Q.T)/2-[.37,.25,1.55])))
 return g
if __name__=='__main__':
 print(switch)
 for h in np.r_[bases()[0],np.arange(3,21)]:
    Q,v,c,g=rock(h)
    point0=rail if h<=switch else pad
    print(round(h,2),g,round(feet(Q,v),3),block(Q,z)[1],check([(Q,v,c,g)],180)[0,4:].round(3),solve45(Q,v,c,'rail',.25,6,30,point=point0,pair=True)[0].round(3))
