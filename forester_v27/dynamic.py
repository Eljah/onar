from audit import *
def test_motion(sec,dt=.025):
 t=np.linspace(0,sec,round(sec/dt)+1);u=t/sec
 angles=70*u**3*(10-15*u+6*u**2)
 knots=np.loadtxt('track.csv',skiprows=1,delimiter=',')[::10]
 vals=CubicSpline(knots[:,0],knots[:,1:5])(angles)
 rows=[state(a,v,5.15) for a,v in zip(angles,vals)]
 H,d,F,Q,k,z,sx,sz,ex,ez,wx,si,co,cyl,lever=[np.array([r[n] for r in rows]) for n in 'H d F Q k z sx sz ex ez wx si co cyl lever'.split()]
 def pt(x,y):return np.stack(np.broadcast_arrays(x-d,y),1)
 B=pt(0,H);K=pt(k,z);A=pt(d,.5);S=pt(sx,sz);E=pt(ex,ez);J=pt(wx,.48)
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
 P=moment(B*0,slice(None))/2+5.15*F
 mu=np.maximum(abs(Q/F),abs(Vx/Vz))
 Ts=F*(-5.15-S[:,0])+Q*sz-moment(S,slice(n+4,n+8))
 Te=F*(-5.15-E[:,0])+Q*ez-moment(E,slice(n+6,n+8))
 tau=[]
 for j in [n,n+8]:
    def leg(O,sl):return -P+O[:,0]*Vz-O[:,1]*Vx+moment(O,sl)
    Th=leg(B,slice(j,j+4));Tk=leg(K,slice(j+1,j+4));Ta=leg(A,slice(j+2,j+3+(j==n)))
    bore=pi*.24**2/4;rod=bore-pi*.13**2/4;aa=np.where(Tk>=0,bore,rod)
    pk=(abs(Tk)*.001*1.25/.90/lever+.8*(bore+rod-aa))/aa
    tau.append(np.c_[abs(Th),pk,abs(Ta)])
 hip,pk,ankle=np.maximum(*tau).T
 out=np.c_[t,angles,Vx,Vz,P/Vz,mu,Ts,Te,.48*Q,hip,pk,ankle,F,Q]
 return out
if __name__=='__main__':
 with open('speeds.csv','w') as f:
    w=csv.writer(f);w.writerow('seconds dt min_vertical max_COP max_mu shoulder elbow wrist hip knee_MPa ankle'.split())
    for sec in [15,30,60,90,120]:
        for dt in ([.05,.025,.0125,.00625,.003125] if sec==60 else [.05,.025,.0125]):
            out=test_motion(sec,dt)
            w.writerow([sec,dt,min(out[:,3]),*abs(out[:,4:12]).max(0)])
            if sec==60 and dt==.025:np.savetxt('motion.csv',out[::4],fmt='%.6f',delimiter=',',header='seconds,deg,foot_X,foot_Z,COP,mu,shoulder,elbow,wrist,hip,knee_MPa,ankle,hand_Z,hand_X',comments='')
