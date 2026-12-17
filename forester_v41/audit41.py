from split import *
goal=np.loadtxt('goal.csv',delimiter=',');goal[0,3]+=2*np.pi
def frames():
 p=data.copy()
 for a in np.arange(0,10,.1):yield a,p.copy(),None
 old=p[1,:4].copy()
 for t in np.linspace(0,1,101):
    p[1,:4]=old*(1-t)+goal[0]*t;p[1,1]+=.055*np.sin(np.pi*t)
    yield 10,p.copy(),1
 for a in np.r_[np.arange(100,159)/10,a0]:yield a,p.copy(),None
 for j in (3,2):
    old=p[j,:4].copy()
    for t in np.linspace(0,1,101):
        p[j,:4]=old*(1-t)+goal[j-1]*t;p[j,1]+=.055*np.sin(np.pi*t)
        if j==3:p[2,3]=data[2,3]-.13*np.sin(t*np.pi/2)
        yield a0,p.copy(),j
 for a in np.r_[a0,np.arange(159,621)/10]:yield a,p.copy(),0
def run():
 rows=[];pts=[];local=[];low=[];widths=[]
 for a,p,j in frames():
    x,g,q=test(a,p,j if j else None,bool(j))
    if j is None or j==1:x=lp(q["P"],q["J"],q["K"][0],q["D"][0],q,free=j)
    u=np.stack([q['J'],q['K'][0],q['D'][0]])
    pts.append(u);local.append(q['P'].local(u))
    P=q['P'];low.append(P.low(u));c,s=P.L[:2,0];xx=P.axis[0]
    widths.append(min(1.5-xx+.1*c-1.04*s-.22,1.5-xx+.07*c-1.1*s,1.5+xx-2.076*c-.8*s,1.5+xx-1.13*c-1.1*s))
    rows.append([a,-1 if j is None else j,*x,*g])
 v=np.array(pts);l=np.array(local)
 body=np.full(len(v),10.)
 for i in range(4):
    for b in (0,1):body=np.minimum(body,both(l,np.array(low),i,b))
 cr=cross(dict(J=v[:,0],K=v[:,1],D=v[:,2]))
 edge=(1.5-abs(v[:,:,:,0])-np.array([.14,.14,.32,.32])).min((1,2))
 edge=np.minimum(edge,(1.5-abs(v[:,2,:,0])-[.48,.48,.37,.37]).min(1))
 feet=np.full(len(v),10.)
 for j in (2,3):
    foot=v[:,2,j]-[0,.25,0]
    for i in range(4):
        if i==j:continue
        for b in [0,1]:
            for t in np.linspace(0,1,101):
                pt=v[:,b,i]*(1-t)+v[:,b+1,i]*t
                feet=np.minimum(feet,norm(np.maximum(0,abs(pt-foot)-[.37,.25,1.55]))-(.14 if i<2 else .32)-.0125)
 for i in (0,1):
    body=np.minimum(body,clearance(l[:,2,i],np.array(low)[:,2,i])-.48)
    for k in range(4):
        if k==i:continue
        for b in (0,1):
            r=v[:,b+1,k]-v[:,b,k];w=v[:,2,i]-v[:,b,k]
            cr=np.minimum(cr,norm(w-r*np.clip((w*r).sum(1)/(r*r).sum(1),0,1)[:,None])-.48-(.14 if k<2 else .32))
 out=np.c_[rows,body,cr,edge,feet,widths]
 for j in (-1,3,2,1,0):
    z=out[out[:,1]==j];print(j,len(z),np.isnan(z[:,2]).sum(),np.nanmin(z[:,7:],0).round(4),np.argmin(z[:,7:],0))
 save('audit',out,'roll,phase,body,shoulder,hand,footA,footB,armOK,legAOK,legBOK,bodyGap,crossGap,edgeGap,footGap,pelvisGap')
 save("points",v.reshape(len(v),-1),",".join(f"{t}{j}{s}" for t in ("base","mid","end") for j in range(4) for s in "xyz"))
if __name__=='__main__':run()
