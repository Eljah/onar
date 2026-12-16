from gait import *
def cycle(v=1.52,load=0,**kw):
 return solve(.98,v,5.03,.13,.06,load,**kw)
def storage(a,limit=15,count=(2,2),recovery=0):
    p=a['p'];q=a['Q'];dt=a['dt'];meta=[];series=[];s=slice(6*a['N'],16*a['N'])
    net=np.zeros(len(q))
    for high,(maxQ,pl,ph,p0,vol) in enumerate([(1660,limit+1.5,19,13.5,47.5),(530,30.5,34.5,26,33.9)]):
        mask=(p>limit)==high
        demand=(q*mask).sum((1,2))
        potential=np.maximum(0,-a['power']).sum((1,2))*recovery if not high else demand*0
        # An optional idealised energy converter supplying the lower-pressure line
        total=vol*count[high];vg0=total*((p0+.101)/(ph+.101))**(1/1.4)
        use=total*((p0+.101)/(pl+.101))**(1/1.4)-vg0
        gap=0.;log=[]
        for f,rec in zip(demand,potential):
            pr=(ph+.101)*(vg0/(vg0+gap))**1.4-.101
            feed=max(0,f+gap*60/dt)
            ret=min(rec*60/pr,feed)
            pump=min(maxQ,feed-ret)
            gap=max(0,gap+(f-ret-pump)*dt/60)
            log.append([f,pump,gap,pr,pump*pr/60/.94/.9,ret])
        z=np.array(log);net+=z[:,4]
        meta.extend([demand[s].mean(),max(demand),use,max(z[:,2]),min(z[:,3]),max(abs(z[:,0]-z[:,1]-z[:,5]))/60/count[high],z[-1,2]])
        series.append(z)
    return np.c_[*series,net],np.array(meta+[net[s].mean(),net.max()])
if __name__=='__main__':
 for v,w in [(1.52,0),(-1.52,110)]:
    a=cycle(v,w)
    print(report(a))
    for cut in [13,14,15,16]:print(cut,storage(a,cut)[1].round(2))
