from arms import *
def analyze(sec,dx=.26,hand=22,step=.025):
 a=run(handN=hand,dx=dx,dt=step,scale=sec/12,details=True)
 m=a['m'];x=a['x'];t=a['t']*sec/12;D=a['D'];dt=t[1];v=lambda x:np.gradient(x,dt)
 U=(x[:,:,2]@m)*.00981
 q=[];p=[]
 for j,(th,tk,ta,beta,arm,S,E,W,B,K,A,ph,pk,pa) in enumerate(a['axes']):
    s,e=angles(a['p'],j)
    hip=np.unwrap(angle(B-K)-angle(D)); ankle=angle(K-A)
    L=np.sqrt(2.08**2+.53**2+2*2.08*.53*np.cos(beta+np.deg2rad(26)))
    dL=v(L);area=pi/4*(.24**2-(dL<0)*.13**2)
    # 2 opposed racks, r=160/140 mm, cylinders 110/100 mm
    vs,ve=[pi*d*d/4*2*r*1000 for d,r in [(.110,.16),(.10,.14)]]
    q.extend([abs(v(hip))*15.708/.95,abs(dL)*area*1000/.96,abs(v(ankle))*4.926/.95,abs(v(s))*vs/.95,abs(v(e))*ve/.95])
    ts,te=a['rows'][j][:,6:8].T
    p.extend([ph,pk,pa,.8+ts*1.25/(vs*.88),.8+te*1.25/(ve*.88)])
 q=np.array(q).T;p=np.array(p).T
 total=q.sum(1);shaft=total*34.5/.846
 bus=shaft/.96/.90+10
 trace=np.c_[t,U,total*60,p.max(1),shaft,bus,q*60]
 return [sec,dx,hand,step,m.sum(),U[-1]-U[0],max(total)*60,max(shaft),max(bus),np.trapezoid(bus,t)/3600,p.max(),*p[:,:5].max(0),a['press'].max(),max(abs(a['cx']))],trace
if __name__=='__main__':
 with open('results/energy.csv','w') as f:
    w=csv.writer(f);w.writerow('seconds dx hand_kN base_dt kg potential_kJ lpm shaft_kW bus_kW kWh max_MPa hip knee ankle shoulder0 elbow0 ground_kPa abs_COP_m'.split())
    for sec in [12,24,36,48,60,66,72,80]:
        for dx in [.24,.26,.28]:
            for hand in [16,22,28]:
                r0,z=analyze(sec,dx,hand,.05);w.writerow(r0)
                if dx==.26 and hand==22:
                    u,z=analyze(sec,dx,hand,.025);w.writerow(u)
                    if sec==72:np.savetxt("results/trace.csv",z,delimiter=",",header="seconds,U_kJ,lpm,shaft_MPa_required,shaft_kW,bus_kW,hip0,knee0,ankle0,shoulder0,elbow0,hip1,knee1,ankle1,shoulder1,elbow1",comments="",fmt="%.5f")
