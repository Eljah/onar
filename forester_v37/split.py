from trial import *
def pair(r,stiff,mm,b=.30,g=.35,runout=.22,shoe=.42*.46,elbow=.24*.38,where=2):
 E,K,F,z,xe,xk,ze,zk,e,k=[r[t] for t in "E K F z xe xk ze zk e k".split()]
 # Symmetric pair flanking shoulder. Pads and runners have separate axes.
 lo=np.where(r['start'],2.35,np.where(r['end'],.39,-.30))
 hi=np.where(r['start'],3.25,np.where(r['end'],4.97,3.95))
 N=F*np.array([(hi-z)/(hi-lo),(z-lo)/(hi-lo)])
 assert N.min()>=0 and max(abs(N[0]*lo+N[1]*hi-F*z))<1e-6
 depth=N/(b*.78*stiff)
 move=abs(r['travel'])>1e-7
 obstacle=np.array([where!=1,where!=0])[:,None]
 D=N*(.04+depth/1.56+obstacle*mm*.001/runout)*move
 drive=np.minimum(np.minimum(N*g,4/.12),D)
 residual=D-drive
 Te=((lo-zk)*residual[0]+(hi-zk)*residual[1])/(ze-zk)
 Tk=residual.sum(0)-Te
 def moment(v,x,dz,H,P,R):
    return np.hypot(dz*np.hypot(H,P),abs(x-v[0])*P+(v[3]+R)*abs(H))
 Me=moment(e,xe,ze-2.8,Te,E,.14);Mk=moment(k,xk,zk,Tk,K,.32)
 use=np.maximum.reduce([abs(Te)/(g*E),abs(Tk)/(g*K),Me/68.937,Mk/356.07])
 se=E/(elbow*stiff);sk=K/(shoe*stiff)
 good=(np.maximum.reduce([se,sk,depth.max(0)])<=.05)&(use<=1)
 return locals()
def scan():
 r=weighted(300);rows=[]
 for stiff in [10000,15000,20000,30000,50000]:
    for b in [.30,.40,.50]:
        for grip in [.2,.35,.5]:
            for mm in [0,10,20,30,40,50,60,70,80,100]:
                q=pair(r,stiff,mm,b,grip)
                rows.append([stiff,b,grip,mm,q['N'].max(),q['depth'].max(),max(q['se']),max(q['sk']),q['drive'].max()*.12,max(q['use']),q['good'].sum(),abs(r['travel'])@q['drive'].sum(0)])
 save('split',rows,'k,width,grip,step_mm,peakTrackLoad,sinkTrack,sinkElbow,sinkKnee,peakMotor_kNm,use,ok,work_kJ')
 for mm in (0,30,40):
    q=pair(r,20000,mm,.4)
    save('trace'+str(mm),np.c_[r['a'],r['m']['b'],r['xb'],r['z'],r['xk'],r['xe'],r['E'],r['K'],q['N'].T,q['depth'].T,q['sk'],q['se'],q['drive'].T*.12,q['Me'],q['Mk'],q['use']][::5],'chest,pelvis,bodyX,z,kneeX,elbowX,E,K,N1,N2,sink1,sink2,sinkK,sinkE,M1,M2,shoulder,hip,use')
if __name__=='__main__':scan()
