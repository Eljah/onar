from recover import *
m,cg=tucked([4,16,80])
with open('results/pads.csv','w') as f:
 w=csv.writer(f);w.writerow('slope_deg centre_x centre_z x z kN kPa'.split())
 for g in [-5,-3,0,3,5]:
    xg=cg[0]+(1.17-cg[1])*np.tan(np.radians(g));zg=cg[2]
    for x in [-1.18,-.30]:
        for z in [.52,2.27]:
            rx=1-abs(xg-x)/.88;rz=1-abs(zg-z)/1.75
            F=m.sum()*.00981*rx*rz*cos(radians(g))
            w.writerow([g,xg,zg,x,z,F,F/.096])
print('needed knee abduction',np.rad2deg(np.arcsin((1.17-.32-.43)/2.5)))
print('mass',m.sum(),cg)
