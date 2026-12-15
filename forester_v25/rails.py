from power import *
def walk23(v=1.52,load=0,**kw):
 return solve(.98,v,5.03,.13,.06,load,**kw)
def lines(a,c1=6,c2=15,cap=390,tau=.06,counts=(3,3,2,2),keep=0,eff=.846):
 p=a['p'];q=a['Q'];dt=a['dt'];s=slice(6*a['N'],(a['steps']-2)*a['N'])
 mode=np.where(a['power'] < -keep,0,np.where(p<=c1,1,np.where(p<=c2,2,3)))
 D=np.stack([(q*(mode==j)).sum((1,2)) for j in range(4)],1)
 hi=np.array([2.6,c1+4,c2+4,34.5]);lo=np.array([1.9,c1+1.5,c2+1.5,30.5])
 V=np.array([47.5,47.5,47.5,33.9])*counts
 vg=V*((lo*.82+.101)/(hi+.101))**(1/1.4)
 use=V*((lo*.82+.101)/(lo+.101))**(1/1.4)-vg
 gap=np.zeros(4);pump=np.zeros(4)
 out=[];alpha=np.exp(-dt/tau)
 # centred forecast over one stride
 N=a['N'];cs=np.vstack([np.zeros(4),np.cumsum(np.pad(D,((N,N),(0,0))),axis=0)])
 pred=(cs[2*N:-1]-cs[:-2*N-1])/(2*N)
 for d,forecast in zip(D,pred):
    pr=(hi+.101)*(vg/(vg+gap))**1.4-.101
    cmd=np.clip(forecast+(gap-use*.19)*85,0,[1660,830,830,530])
    cmd*=min(1,cap*60*eff/max(1,cmd@hi))
    after=cmd+(pump-cmd)*alpha
    avg=cmd+(pump-after)*tau/dt
    loss=gap+(d-avg)*dt/60
    gap=np.maximum(0,loss)
    out.append([*pr,*gap,*avg,avg@pr/60/eff,*np.maximum(-loss,0)]);pump=after
 z=np.array(out)
 reserve=np.choose(mode,[z[:,i,None,None] for i in range(4)])-np.where(mode==0,1.9,p+1.5)
 val=[z[s,12].mean(),max(z[:,12]),reserve.min(),*z[:,:4].min(0),*(z[:,4:8].max(0)/use),*(abs(z[:,8:12]-D).max(0)/60/counts),z[s,13:].sum()]
 return np.array(val),np.c_[z,D]
if __name__=='__main__':
 for v,w in [(1.52,0),(-1.52,110)]:
    a=walk23(v,w)
    for c in [4,6,8,10]:
        print(v,c,lines(a,c)[0].round(2))
