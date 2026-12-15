from power import *
# First-order pump response to flow command including proportional refill
def test(a,tau,hi):
 limit,pl,ph,p0,V=[(1660,16.5,19,13.5,95),(530,30.5,34.5,26,67.8)][hi]
 mask=(a['p']>15)==hi
 demand=(a['Q']*mask).sum((1,2))
 need=np.where(mask,a['p']+1.5,0).max((1,2))
 dt=a['dt'];start=V*((p0+.101)/(ph+.101))**(1/1.4)
 gap=pump=0;peak=0;reserve=100;minimum=ph
 for q,p in zip(demand,need):
    pr=(ph+.101)*(start/(start+gap))**1.4-.101
    reserve=min(reserve,pr-p);minimum=min(minimum,pr)
    cmd=min(limit,q+gap*60/.04)
    after=cmd+(pump-cmd)*np.exp(-dt/tau)
    avg=cmd+(pump-after)*tau/dt
    peak=max(peak,abs(q-pump)/120,abs(q-after)/120)
    gap=max(0,gap+(q-avg)*dt/60);pump=after
 return [minimum,reserve,peak]
with open('results/response.csv','w') as f:
 w=csv.writer(f);w.writerow('v tau_s low_min low_margin low_lps high_min high_margin high_lps'.split())
 for v,load in [(1.52,0),(-1.52,110)]:
    a=cycle(v,load,N=200)
    for tau in [.01,.03,.05,.10,.15,.20]:
        w.writerow([v,tau,*test(a,tau,0),*test(a,tau,1)])
