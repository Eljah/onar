from fold import *
from scipy.integrate import cumulative_trapezoid
def widths(points):
 phi=np.deg2rad(np.arange(0,180.001,.1))
 lateral=points@np.array([np.sin(phi),np.cos(phi)])
 height=-(points@np.array([np.cos(phi),-np.sin(phi)])).min(0)
 shift=cumulative_trapezoid(height,phi,initial=0)
 lo=lateral.min(0);hi=lateral.max(0)
 return np.c_[np.degrees(phi),lo,hi,hi-lo,height,shift,lo+shift,hi+shift]
def tucked(q):
 a=run(dx=.26,scale=6,details=True)
 m=a['m'];rel=a['x'][-1]-a['H'][-1]
 K,A,sole,saw=geom(q)
 for i in [0,1]:
    j=8+9*i;S=rel[j+4]
    rel[j+5:j+9]=[S+.925*Z,S+1.85*Z,S+2.825*Z,S+3.8*Z]
    rel[j:j+4,0:3:2]=[K/2,(K+A)/2,sole.mean(0),saw.mean(0) if i==0 else A+.44*(K-A)]
 return m,np.average(rel,axis=0,weights=m)
if __name__=='__main__':
 with open('results/fold.csv','w') as f:
    wr=csv.writer(f);wr.writerow('limit hip knee ankle width'.split())
    for limit in [51,60,65,70,72,74,76,78,80]:
        a=differential_evolution(cost,[(-60,20.55),(5,129),(-14,limit)],seed=2,tol=1e-7,maxiter=80)
        wr.writerow([limit,*a.x,a.fun])
 q=[4,16,80]
 for name,P in [('core',base),('old',parts([-5,30,-14])),('tucked',parts(q))]:
    z=widths(P);print(name,z[:,3].max(),z[900,7]-z[:901,6].min(),z[:901,7].max()-z[:901,6].min(),z[:,7].max()-z[:,6].min(),z[900,5],z[900,3])
    np.savetxt('results/'+name+'.csv',z[::5],delimiter=',',fmt='%.6f',header='deg,lo,hi,width,height,shift,rolling_lo,rolling_hi',comments='')
 m,cg=tucked(q);print('cg',cg)
 # Side view, vertical reactions only. X offsets ignored in two-contact test
 K=geom(q)[0];W=m.sum()*.00981
 with open('results/elbow.csv','w') as f:
    wr=csv.writer(f);wr.writerow('elbow_z knee_z mass_cg_z knee_kN elbow_kN shoulder_kNm_needed elbow_share_limit'.split())
    for direction in [1,-1]:
        ze=2.8+1.85*direction
        Fe=W*(cg[2]-K[1])/(ze-K[1])
        # forearm collinear with upper arm, reverse position for negative case
        if direction<0:
            cg_z=cg[2]-2*(540*.925+260*1.85+407*2.825+600*3.8)/m.sum()
            Fe=W*(cg_z-K[1])/(ze-K[1])
        else:cg_z=cg[2]
        correction=.00981*(540*.925+260*1.85+407*2.825+600*3.8)
        T=Fe*1.85-correction
        avail=(34.5-1.5-.8)*.88*pi*.11**2*250*.32/1.25
        wr.writerow([ze,K[1],cg_z,W-Fe,Fe,T,(avail+correction)/1.85])
        print(Fe,T,avail)
