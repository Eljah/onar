from energy import *
from pack import members,kg
from itertools import product
def corners(b):
 return np.array(b[2:5])+np.array(list(product([-1,1],repeat=3)))*np.array(b[5:])/2
def geometry():
 a=run(dx=.26,details=True,scale=6)
 p=a['p'][-1];H=p[0]
 cloud=list(boxes)+[('head',0,0,0,4.175,1.21,1.16,1.55)]
 for j in range(2):
    B,K,A,S,E,_,_,W,C=p[3][j][:9]
    cloud.append(('sole',0,*(A-H-.39*Z),3.1,1.07,.22))
    for pt in [B,K,A,S,E,W,C]:cloud.append(('joint',0,*(pt-H),.4,.4,.4))
 P=np.vstack([corners(b) for b in cloud])
 m=sum(a['m']);cg=np.average(a['x'][-1],axis=0,weights=a['m'])-H
 print('Mass, CG',m,cg)
 with open('results/turn.csv','w') as f:
    w=csv.writer(f);w.writerow('deg width_m longitudinal_CG_height_m gravity_kNm hand_reach_margin_m support_x_m'.split())
    for deg in np.arange(0,180.01,.25):
        b=radians(deg)
        width=np.ptp(P@(Y*cos(b)+X*sin(b)))
        up=X*cos(b)+Z*sin(b);along=Z*cos(b)-X*sin(b)
        z=P@up;h=-min(z)
        toes=P[abs(z-min(z))<1e-6]@along
        cp=np.clip(cg@along,min(toes),max(toes))
        w.writerow([deg,width,h+cg@up,(cg@along-cp)*m*.00981,3.8+.48-(h+2.8*Z@up),cp])
 return m
def section(m):
 I=(.14*.26**3-.12*.24**3)/12
 with open('results/frame.csv','w') as f:
    wr=csv.writer(f);wr.writerow('rail_share fall_m stop_m average_kN bending_MPa elastic_mm static_yield_ratio'.split())
    for share in [.5,.7,1]:
        for h in [0,.1,.3,.5,1,2]:
            for s in [.05,.15,.30]:
                F=m*9.81*(1+h/s)*share;L=1.36
                stress=F*L/4*.13/I*1e-6
                wr.writerow([share,h,s,F*.001,stress,1e3*F*L**3/(48*210e9*I),700/stress])
if __name__=='__main__':
 section(geometry())
