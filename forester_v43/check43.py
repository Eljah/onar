from force43 import *
def path():
 Q,v,c,g=make(beta0)
 for t in np.linspace(0,1,121):
    a=arm(Q,start[1,1,1]*(1-t)+.14*t,start[1,1,0]*(1-t)+xk*t,.9*(1-t)+xw*t,.48+.025*np.sin(np.pi*t))
    u=v.copy();u[:,1]=a;u[:,0]=a*[-1,1,1]
    yield Q,u,c,g,0,t
 for b in np.linspace(beta0,25,101):
    Q,v,c,g=make(b)
    yield Q,v,c,g,1,b
def validate():
 rows=[];pts=[];local=[];fr=[]
 for Q,v,c,g,j,t in path():
    assert g and np.max(abs(norm(np.diff(v,axis=0)) - [[1.85,1.85,2.5,2.5],[1.95,1.95,2.5,2.5]]))<1e-7
    assert np.max(abs((v[1,:2]-v[0,:2])@Q.T[1]))<1.85/np.sqrt(2)
    pts.append(v);local.append(Q.local(v))
    f=fit(v,c,'prep' if not j else 'lift',.25)
    if j:
        fr.append([t,*[fit(v,c,mu=mu)[0] for mu in (0,.1,.4)]])
    rows.append([j,t,Q.o[1]-2.045,Q.o[2],*f])
 v=np.array(pts);l=np.array(local)
 assert np.max(abs(v[0]-start))<1e-7
 def gap(i,b):
    u=l[:,:,i:i+1]
    return both(u,u,0,b,240)-(0 if i<2 else .18)
 body=np.min([gap(i,b) for i in range(4) for b in (0,1)],axis=0)
 wrist=clearance(l[:,2,:2],l[:,2,:2]).reshape(-1,2).min(1)-.48
 edge=(1.5-abs(v[:,:,:,0])-np.array([[.14,.14,.32,.32],[.14,.14,.32,.32],[.48,.48,.37,.37]])).min((1,2))
 cr=cross(dict(J=v[:,0],K=v[:,1],D=v[:,2]))
 feet=np.full(len(v),10.)
 for i in [2,3]:
    foot=v[:,2,i]-[0,.25,0]
    for k in range(4):
        if i==k:continue
        for b in (0,1):
            for t in np.linspace(0,1,101):
                q=v[:,b,k]*(1-t)+v[:,b+1,k]*t
                feet=np.minimum(feet,norm(np.maximum(0,abs(q-foot)-[.37,.25,1.55]))-(.14 if k<2 else .32)-.0125)
 out=np.c_[rows,body,wrist,edge,cr,feet]
 print(out.min(0),out.max(0),np.argmin(out,0),flush=True)
 save('motion',out,'phase,progress,lift,shift,use,E1,E2,W1,W2,F1,F2,rail,muUsed,elbowShear,bodyGap,wristGap,edgeGap,linksGap,footGap')
 save('friction',fr,'beta,mu0,mu010,mu040')
 save('points',v.reshape(len(v),-1),','.join(f'{i}{j}{s}' for i in ('base','mid','end') for j in range(4) for s in 'xyz'))
 assert np.isfinite(out).all() and out[:,4].max()<1 and out[:,14:].min()>0
if __name__=='__main__':validate()
