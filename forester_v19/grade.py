from trials import *
import csv
# Sole tangent frame, positive cross-slope accelerates mass toward +Y.
a=np.loadtxt('results/step.csv',delimiter=',',skiprows=1)
a=a[(a[:,0]>=1.75)&(a[:,0]<=8.25)]
p=[masses(state(b[0],False,b[1:3])) for b in a]
m=np.array([b[0] for b in p[0]])
G=(np.array([[b[1] for b in u] for u in p])*m[None,:,None]).sum(1)/m.sum()
weight=m.sum()*.00981
with open('results/grade.csv','w') as f:
 out=csv.writer(f,lineterminator='\n')
 out.writerow('axis,angle_deg,max_kPa,min_edge_m,mu_required'.split(','))
 for axis in [0,1]:
    for angle in [-8,-5,-3,-2,-1,-.5,0,.5,1,2,3,5,8]:
        b=np.deg2rad(angle)
        d=weight*(cos(b)-1)
        F=a[:,5:8].copy();F[:,2]+=d;F[:,axis]+=weight*sin(b)
        M=a[:,3:5]*a[:,7:8]+G[:,:2]*d
        M[:,axis]+=G[:,2]*weight*sin(b)
        gap=[1.55,.535]-abs(M/F[:,2:]-[0,.56])
        pressure=max(F[:,2]/(4*gap.prod(1))) if gap.min()>0 else None
        out.writerow(['XY'[axis],angle,pressure,gap.min(),max(np.linalg.norm(F[:,:2],axis=1)/F[:,2])])
# Constant lateral trim before the trial. Shift only the existing 6120 kg mass.
with open('results/trim.csv','w') as f:
 out=csv.writer(f,lineterminator='\n')
 out.writerow('angle_deg,shift_m,pressure_kPa,required_hold_kN'.split(','))
 for angle in [-3,-2,-1.5,-1,-.5,0,.5,1,1.5,2,3]:
    b=np.deg2rad(angle);d=weight*(cos(b)-1)
    Vz=a[:,7]+d
    M=a[:,3:5]*a[:,7:8]+G[:,:2]*d
    M[:,1]+=G[:,2]*weight*sin(b)
    gapX=1.55-abs(M[:,0]/Vz)
    shifts=np.arange(-450,451)*.001
    gapY=.535-abs((M[:,1,None]+6.12*9.81*cos(b)*shifts)/Vz[:,None]-.56)
    peak=(Vz[:,None]/(4*gapX[:,None]*np.maximum(gapY,1e-8))).max(0)
    j=np.argmin(peak)
    accY=np.gradient(np.gradient(a[:,2],dt),dt)
    out.writerow([angle,shifts[j],peak[j],6.12*max(abs(accY-9.81*sin(b)))])
