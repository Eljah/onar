from next import *
def test_motion(sec,dt=.025):
 t=np.linspace(0,sec,round(sec/dt)+1);u=t/sec
 rows=[cycle(j) for j in t]
 angles,U,wz,phase,span=[np.array([r[n] for r in rows]) for n in 'a U wz phase span'.split()]
 H,d,F,Q,k,z,sx,sz,ex,ez,wx,si,co,cyl,lever=[np.array([r[n] for r in rows]) for n in 'H d F Q k z sx sz ex ez wx si co cyl lever'.split()]
 def pt(x,y):return np.stack(np.broadcast_arrays(x-d,y),1)
 B=pt(0,H);K=pt(k,z);A=pt(d,.5);S=pt(sx,sz);E=pt(ex,ez);J=pt(wx,wz)
 mass=[m for m,x,h in core];pos=[pt(x*si-h*co,H+x*co+h*si) for m,x,h in core]
 n=len(pos)
 for l in [0,1]:
    pos.extend([(B+K)/2,(K+A)/2,A,pt(d+1.67,.19) if l==0 else A+.44*(K-A),(S+E)/2,E,(E+J)/2,J])
    mass.extend([900,600,980,250,540,260,407,600])
 X=np.stack(pos,axis=1)
 forces=(np.diff(np.pad(X,((1,1),(0,0),(0,0)),mode='edge'),axis=0,n=2)/dt**2+[0,9.81])*np.array(mass)[None,:,None]*.001
 def moment(O,sl):
    x,h=(X[:,sl]-O[:,None]).transpose(2,0,1);fx,fz=forces[:,sl].transpose(2,0,1)
    return (x*fz-h*fx).sum(1)
 Vx,Vz=forces.sum(1).T/2-[Q,F]
 seatX=ax*si-az*co-d
 moment0=moment(B*0,slice(None))/2
 U=np.where(phase==2,moment0/seatX,U)
 Vz-=U
 P=moment0+span*F-seatX*U
 mu=np.maximum(abs(Q/np.maximum(F,1e-9)),abs(Vx/Vz))
 Ts=F*(-span-S[:,0])+Q*sz-moment(S,slice(n+4,n+8))
 Te=F*(-span-E[:,0])+Q*ez-moment(E,slice(n+6,n+8))
 tau=[]
 for j in [n,n+8]:
    def leg(O,sl):return -P+O[:,0]*Vz-O[:,1]*Vx+moment(O,sl)
    Th=leg(B,slice(j,j+4));Tk=leg(K,slice(j+1,j+4));Ta=leg(A,slice(j+2,j+3+(j==n)))
    bore=pi*.24**2/4;rod=bore-pi*.13**2/4;aa=np.where(Tk>=0,bore,rod)
    pk=(abs(Tk)*.001*1.25/.90/lever+.8*(bore+rod-aa))/aa
    tau.append(np.c_[abs(Th),pk,abs(Ta)])
 hip,pk,ankle=np.maximum(*tau).T
 out=np.c_[t,angles,Vx,Vz,P/Vz,mu,Ts,Te,.48*Q,hip,pk,ankle,F,Q,phase,2*U,H,d,H+ax*co+az*si-radius,wz-.48]
 return out
if __name__=='__main__':
 for dt in [.05,.025,.0125]:
    o=test_motion(170,dt)
    print(dt,abs(o[:,4:12]).max(0),o[:,3].min(),o[:,15].max(),o[:,18:].min(0),o[:,15].min(),flush=True)
    if dt==.025:
        np.savetxt('cycle.csv',o[::4],fmt='%.6f',delimiter=',',header='time,angle,fx,fz,COP,mu,Ts,Te,Tw,Th,pk,Ta,F,Q,phase,seat,H,d,seat_gap,wrist_gap',comments='')
        for i in range(5):
            z=o[o[:,14]==i];print(i,abs(z[:,4:12]).max(0).round(3),z[:,12].max(),z[:,15].max())
    assert min(o[:,3])>0 and min(o[:,15])>=-1e-6 and o[:,18:].min()>-1e-6
    assert (abs(o[:,4:12]).max(0)<[1.55,.35,68.937,49.851,np.inf,356.07,33,111.666]).all()
with open('gaps.csv','w') as f:
 w=csv.writer(f);w.writerow('time thigh shin upper forearm foot knee_cyl hip ankle'.split())
 for j in np.linspace(0,170,1701):
    r=cycle(j);g=gap(r)
    w.writerow([j,*g,r['cyl'],r['hip'],r['ankle']])
    assert min(g)>0 and min(r['limits'][:1]+r['limits'][4:10])>=-1e-6
