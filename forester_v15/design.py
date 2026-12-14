from model import *
from itertools import product
# Service poses. Upper hand touches the axis via the offset end tool.
with open('results/variants.csv','w') as f:
 w=csv.writer(f,lineterminator='\n')
 w.writerow('height_m upper_m forearm_m extension_m max_elbow_deg min_margin_m reach15'.split())
 for h,l,r,cap in product([13.,15.,17.],[1.85,2.1,2.35],[1.95,2.25],[0.,3.,3.5,4.2,5.]):
    reach=math.hypot(1.12,h+.18-7.85)
    stroke=max(0,math.hypot(max(0,reach-l+.24),.445)-r)
    d=math.hypot(1.12,.445)
    b=np.degrees(math.acos(np.clip((d*d-l*l-r*r)/(2*l*r),-1,1)))
    w.writerow([h,l,r,cap,round(b,2),round(cap-stroke,4),int(cap>=stroke and abs(l-r)<d)])
with open('results/forces.csv','w') as f:
 w=csv.writer(f,lineterminator='\n')
 w.writerow('tree_kg friction axial_kN side_kN left_tool_kg grip_normal_kN hold_moment_kNm top_moment_kNm right_joint_bound_kNm left_joint_bound_kNm'.split())
 H,arms,tr,saw,g=pose(26)
 def gravity(arm,tool,fore):
    _,_,_,S,E,W,C,_=arm
    return .00981*(540*np.linalg.norm((E-S)[:2])/2+fore*np.linalg.norm(((E+W)/2-S)[:2])+tool*np.linalg.norm((C-S)[:2]))
 for mass,mu,F,side,tool in product([100,150,250],[.25,.4,.6],[0,2,5,10],[0,.5,1],[300,770]):
    N=1.5*(mass*.00981+F)/mu
    bend=side*7.5
    top=side*7.33
    lever=math.hypot(1.44,1.055)
    w.writerow([mass,mu,F,side,tool,*np.round([N,bend,top,gravity(arms[0],600,407)+(mass*.00981+F)*lever+bend,gravity(arms[1],tool,950)+F*lever+top],4)])
# Projected branch points on cabin boundary, before delimbing.
with open('results/crown.csv','w') as f:
 w=csv.writer(f,lineterminator='\n');w.writerow('t branches_contacted max_shift_x_m'.split())
 for t in np.linspace(0,9,91):
    H,arms,tr,saw,g=pose(t);shift=[]
    for j in range(56):
        z=8.68+j*.105;theta=j*2.39996;length=(1.92-.24*(z-8.68))*(.9+.1*sin(j*8.1))
        v=V(cos(theta),sin(theta),0)
        ds=[]
        for d in [.25,.5,.75,1]:
            q=tr+z*Z+v*length*d+Z*(.43*d-.27*sin(pi*d))
            if q[2]<10.25 and abs(q[1])<.87:ds.append(max(0,H[0]+.87-q[0]))
        shift.append(max(ds+[0]))
    w.writerow([t,sum(x>0 for x in shift),max(shift)])
