from cycle import *
with open('results/cross.csv','w') as f:
 wr=csv.writer(f,lineterminator='\n');wr.writerow('time side hip_roll ankle_roll gearbox motor_rpm motor_Nm motor_kW'.split())
 for i in [0,1]:
    B,K,A,S,E,M=J[:,i].transpose(1,0,2)
    q=np.unwrap(np.arctan2(A[:,1]-B[:,1],B[:,2]-A[:,2]))
    speed=np.gradient(q,dt)*2*97.7
    r=frac if i==0 else 1-frac
    F=np.array(rows)[:,12]
    Yc=np.array(rows)[:,15]-.56*(1-2*frac)+sides[i]*.56
    def roll(o,l):
        idx=8+9*i
        return ((Yc-o[:,1])*(V[:,2]-2*F)+o[:,2]*V[:,1])*r-np.cross(p[:,idx+l:idx+4]-o[:,None,:],w[:,idx+l:idx+4]).sum(1)[:,0]
    h=roll(B,0);ank=roll(A,3)
    gear=1.25*abs(h)/(.94*2)
    tau=gear*1000/(97.7*.84)+abs(np.gradient(speed,dt))*.5
    z=np.stack([times,np.full(n,i),h,ank,gear,speed*30/pi,tau,tau*abs(speed)/1000],1)
    print('cross',abs(z).max(0));wr.writerows(z.round(6))
combined=np.zeros(n)
for filename in ['motor','cross']:
 for row in list(csv.reader(open('results/'+filename+'.csv')))[1:]:
    combined[round(float(row[0])/dt)]+=float(row[-1])
print('sum',max(combined),np.trapezoid(combined,times)/3600)
