from test47 import *
from scipy.optimize import brentq
seat=np.array([-1.415561240126343,-.8,-.6038191282090512])
H=brentq(lambda h:roll(h,R,a)[0].world(seat)[1],21,35)
B=roll(H,R,a)[0]
def pose(h):return turn(h,0,-1.347,1.347,seat,B)
if __name__=='__main__':
 print(H)
 for h in [21,22,23,24,25,H,27,30]:
    Q=roll(h,R,a)[0]
    print(h,[(n,round(float(Q.world(np.array([x,y,z]))[1]-abs(Q.T[:,1])@np.array([w,b,l])/2),4)) for n,m,x,y,z,w,b,l in boxes+extra if n in ['pump_group','pad1_0','seat','lower']])
 for h in [H,26,28,30,32,34,36,38,40]:
    vstart[2,:2,2]=D[:2,2]-.6-(h-H)*.07
    Q,v,c,g=pose(h)
    print(h,g,feet(Q,v),clearance46(Q,['seat','lower']),np.round([solve45(Q,v,c,'rail',.25,k,m,point=seat,pair=True)[0] for k,m in [(6,30),(6,2),(7,2)]],3))
