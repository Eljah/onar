from hip import *
import csv
def save(name,x,h):np.savetxt('results/'+name+'.csv',x,header=h,comments='',delimiter=',',fmt='%.6f')
def run():
 with open('results/summary.csv','w') as f:
    out=csv.writer(f,lineterminator='\n')
    out.writerow('mode,axis,min_deg,max_deg,max_kNm,max_abs_rad_s,stroke_mm,peak_MPa,peak_lpm'.split(','))
    for d in data():
        key,t,B,K,A,n,flex,M,G,D=d
        q,T,axes=angles(d,'ZXY')
        dq=np.gradient(q,dt,axis=0)
        # yaw and roll use direct cylinders with tangential mid-position and rotating crank
        bore=np.array([.09,.18]);rod=np.array([.05,.1])
        radius=np.array([.24,.38]);base=np.array([.58,.82])
        theta=q[:,:2]
        L=np.hypot(base+radius*np.sin(theta),radius*(np.cos(theta)-1))
        h=radius*(base*np.cos(theta)+radius*np.sin(theta))/L
        v=dq[:,:2]*h
        force=-T[:,:2]*1.25/h
        full=pi*bore**2/4;ann=full-pi*rod**2/4
        active=np.where(force>=0,full,ann)
        p=(abs(force)*.001/.9+.8*(full+ann-active))/active
        Q=np.where(v>0,full,ann)*abs(v)*60000
        r=.25;area=pi*.190**2/4
        rack=(q[:,2]+np.radians(74))*r
        ft=abs(T[:,2])*1.25/(2*r)
        pa=ft*.001/.88/area+.8
        qa=2*area*r*abs(dq[:,2])*60000/.95
        p=np.c_[p,pa];Q=np.c_[Q,qa];L=np.c_[L,rack]
        for j,axis in enumerate(['yaw','roll','pitch']):
            out.writerow([key,axis,*np.round([min(np.degrees(q[:,j])),max(np.degrees(q[:,j])),max(abs(T[:,j])),max(abs(dq[:,j])),1000*np.ptp(L[:,j]),max(p[:,j]),max(Q[:,j])],4)])
        knee=np.loadtxt('results/'+key+'.csv',delimiter=',',skiprows=1)
        save(key+'_hip',np.c_[t,np.degrees(q),T,dq,L,p,Q,ft,np.linalg.norm(G,axis=1),np.linalg.norm(M,axis=1),knee[:,3],knee[:,6]],'t,yaw,roll,pitch,Tyaw,Troll,Tpitch,wyaw,wroll,wpitch,Lyaw,Lroll,rack,pyaw,proll,ppitch,Qyaw,Qroll,Qpitch,Ftooth,hip_kN,hip_kNm,knee_length,knee_MPa')
        if key[-1]=='0':first=(Q,p,knee);continue
        q1,p1,k1=first
        flow=(Q+q1).sum(1)+knee[:,8]+k1[:,8]
        supply=1.5+np.maximum.reduce([p.max(1),p1.max(1),knee[:,6],k1[:,6]])
        save(key[:-1]+'_legs',np.c_[t,flow,supply,flow*supply/60,(Q+q1).sum(1),knee[:,8]+k1[:,8]],'t,Q_total,common_MPa,common_kW,Q_hips,Q_knees')
        print(key,flow.max(),max(flow*supply/60),max(supply))
if __name__=='__main__':run()
