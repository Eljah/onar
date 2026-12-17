from base37 import *
# Ground stiffness in kPa/m, force in kN, moment in kNm
def run(r,kind,ksoil,width=.60,L=.78,radius=.14,torque=8,grip=.35):
 E,K,F,z,xe,xk,ze,zk,e,k=[r[t] for t in "E K F z xe xk ze zk e k".split()]
 moving=abs(r['travel'])>1e-7;sgn=moving*np.sign(r['travel'])
 if kind==2:
    depth=F/(width*L*ksoil)
    loss=.04+depth/(2*L)
    lever=.12;good=depth<=.10
 else:
    depth=(1.5*F/(width*ksoil*np.sqrt(2*radius)))**(2/3)
    loss=.015+.75*np.sqrt(depth/(2*radius))
    lever=radius;good=depth<=radius*.25
 drag=F*loss*moving
 motor=np.minimum.reduce([drag,F*grip,np.full_like(F,torque/lever)]) if kind else 0*F
 T=(drag-motor)*sgn
 Te=T*(z-zk)/(ze-zk);Tk=T-Te
 def moment(v,x,dz,N,H,R):
    return np.hypot(np.hypot(N,H)*dz,(x-v[0])*N+(v[3]+R)*H)
 Me=moment(e,xe,ze-2.8,E,Te,.14)
 Mk=moment(k,xk,zk,K,Tk,.32)
 use=np.maximum.reduce([abs(Te)/(grip*E),abs(Tk)/(grip*K),Me/68.937,Mk/356.07])
 se=E/(.24*.38*ksoil);sk=K/(.42*.46*ksoil)
 worst=np.maximum.reduce([se,sk,depth])
 ok=good&(worst<=.05)&(use<=1)
 return locals()
def roots(r):
 # Necessary static equilibrium on rigid step, using corner reaction and drive torque.
 F=r['F'];E=r['E'];K=r['K']
 v=np.abs(r['travel'])>1e-7
 fraction=(r['z']-r['zk'])/(r['ze']-r['zk'])
 # reaction ceiling considering yaw and both directions of pull
 def pull(H):
    def demand(tag,N,L,R,f):
        q=r[tag];x=r['x'+tag]-q[0];dz=r['z'+tag]-L
        return np.hypot(np.hypot(N,H*f)*dz,abs(x)*N+(q[3]+R)*H*abs(f))
    return (demand('e',E,2.8,.14,fraction)<=68.937)&(demand('k',K,0,.32,1-fraction)<=356.07)
 low=0*F;hi=np.minimum(.35*E/abs(fraction),.35*K/np.maximum(abs(1-fraction),1e-12))
 for _ in range(35):
    mid=(low+hi)/2;yes=pull(mid);low=np.where(yes,mid,low);hi=np.where(yes,hi,mid)
 rows=[]
 for kind in range(3):
    for mm in [0,1,2,5,10,20,30,40,50,75,100]:
        h=mm*.001;R=.14
        # track: ideal ramp of horizontal run .22 m, fixed internal loss
        if kind==2:
            need=F*(.04+h/.22);available=low+np.minimum(.35*F,8/.12)
        else:
            a=np.sqrt(2*R*h-h*h);b=R-h
            need=F*(a+.015*R);available=low*b
            if kind:
                # friction cone at corner, normal =(F*b+H*a)/R
                available+=np.minimum(8,.35*(F*b+low*a))
        rows.append([kind,mm,np.mean((available>=need)[v]),min((available-need)[v])])
 save('roots',rows,'case,mm,passingFraction,minReserve_kNm_roller_or_kN_track')
if __name__=='__main__':
 from trial import weighted
 r=weighted(300);rows=[]
 for kind in range(3):
    for stiff in [5000,10000,15000,20000,30000,50000,100000,200000,500000,1000000]:
        q=run(r,kind,stiff);ok=q['ok']
        rows.append([kind,stiff,*[max(q[p]) for p in ['depth','se','sk','loss','drag','motor','use']],max(q['motor'])*q['lever'],abs(r['travel'])@q['motor'],ok.sum(),len(ok)])
 save('ground',rows,'case,k,depth,elbowDepth,kneeDepth,resistance,drag,motorForce,use,torque,work_kJ,ok,total')
 roots(r)
 print(np.array(rows)[:,[0,1,2,3,4,5,8,9,11]].round(4))
 print(np.loadtxt('roots.csv',delimiter=',',skiprows=1).round(3))
