from trace import *
def run():
 m=model(route(.25)[0][::-2],.53,1.04,.43)
 r=follow(m)
 E,K,F,z,xe,xk,ze,zk,e,k=[r[t] for t in "E K F z xe xk ze zk e k".split()]
 slip=np.diff(m['x']-m['y'])
 sign=np.r_[np.sign(slip)*(abs(slip)>1e-7),0]
 def check(mu):
    # transverse forces oppose drag, cancel yaw about vertical
    T=mu*F*sign
    Te=T*(z-zk)/(ze-zk);Tk=T-Te
    def torque(v,x,dz,N,H,R):
        return np.sqrt((N**2+H**2)*dz**2+((x-v[0])*N+(v[3]+R)*H)**2)
    Me=torque(e,xe,ze-2.8,E,Te,.14)
    Mk=torque(k,xk,zk,K,Tk,.32)
    use=np.maximum.reduce([abs(Te)/(.35*E),abs(Tk)/(.35*K),Me/68.937,Mk/356.07])
    return [mu,max(abs(Te)),max(abs(Tk)),max(Me),max(Mk),max(abs(Te)/E),max(abs(Tk)/K),max(use),m['a'][use.argmax()]]
 lo=0;hi=.35
 for _ in range(35):
    mid=(lo+hi)/2
    if check(mid)[7]<=1:lo=mid
    else:hi=mid
 rows=[check(v) for v in [0,.01,.02,.03,.05,.1,.35,lo]]
 save('traction',rows,'mu,elbowForce,kneeForce,shoulder,hip,muE,muK,use,criticalChest')
 print(np.round(rows,4))
if __name__=='__main__':run()
