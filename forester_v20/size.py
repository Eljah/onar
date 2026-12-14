from load import *
import csv
a,b,phase=2.28,.53,np.radians(26)
bore,rod=.220,.130
A1=pi*bore**2/4;A2=A1-pi*rod**2/4
def calc(d,phase=phase,b=b):
 key,t,B,K,A,n,q,T,G=d
 u=(B-K)/2.5;v=(A-K)/2.5
 P=K+a*u
 R=K+b*(v*cos(phase)-np.cross(n,v)*sin(phase))
 l=np.linalg.norm(R-P,axis=1)
 assert np.max(abs(l-np.sqrt(a*a+b*b+2*a*b*np.cos(q+phase))))<1e-9
 h=a*b*np.sin(q+phase)/l
 vel=np.gradient(l,.05)
 F=-1.25*T/h
 H=np.where(F>=0,A1,A2);L=A1+A2-H
 press=(abs(F)*.001/.90+.8*L)/H
 flow=abs(vel)*np.where(vel>=0,A1,A2)*60000
 out=abs(vel)*np.where(vel<0,A1,A2)*60000
 # Reaction of knee on lower limb with factor applied to both load terms
 J=1.25*G+F[:,None]*(R-P)/l[:,None]
 return np.c_[t,np.degrees(q),T,l,h,F,press,vel,flow,out,F*vel,np.linalg.norm(J,axis=1),np.linalg.norm(J-(J*n).sum(1)[:,None]*n,axis=1),abs((J*n).sum(1)),P,R]
if __name__=='__main__':
 D=list(data())
 with open('results/variants.csv','w') as f:
    w=csv.writer(f,lineterminator='\n');w.writerow('radius_mm,angle_deg,Lmin,Lmax,min_arm,peak_MPa,max_force,max_flow'.split(','))
    for bb in [.48,.5,.53,.55]:
        for phi in [16,20,23,26,29,32]:
            z=np.vstack([calc(d,np.radians(phi),bb) for d in D])
            w.writerow([bb*1000,phi,z[:,3].min(),z[:,3].max(),z[:,4].min(),z[:,6].max(),max(abs(z[:,5])),max(z[:,8])])
 for d in D:
    key=d[0];z=calc(d)
    np.savetxt('results/'+key+'.csv',z,header='s,bend_deg,torque_kNm,length_m,arm_m,force_kN,p_MPa,speed_ms,in_lpm,out_lpm,power_kW,joint_kN,radial_kN,axial_kN,Px,Py,Pz,Rx,Ry,Rz',delimiter=',',comments='',fmt='%.7f')
    print(key,z[:,3:14].min(0).round(3),z[:,3:14].max(0).round(3))
    if key.endswith('0'):right=z;continue
    Q=right[:,8]+z[:,8]
    # common pressure feed, conservative supply also during braking
    pr=np.maximum(right[:,6],z[:,6])+1.5
    torque=pr*Q/60*1000/(1800*pi/30*.9*.94)
    print('pump',max(Q),max(pr),max(torque),max(pr*Q/60))
    np.savetxt('results/'+key[:-1]+'_pump.csv',np.c_[z[:,0],Q,pr,torque,pr*Q/60],delimiter=',',header='s,flow_lpm,MPa,Nm,kW',comments='',fmt='%.5f')
