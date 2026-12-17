from stage import *
def basic():
 v=p.copy()
 for t in np.linspace(0,1,101):
    v[2,:4]=p[2,:4]*(1-t)+np.array([-.85,.5,-3.69,3.05])*t
    v[2,1]+=.055*np.sin(np.pi*t)
    yield 40,v.copy(),2
 for a in np.arange(400,551)/10:
    v[1,3]=np.interp(a,[40,45,55],[p[1,3],6.05,6.05]);yield a,v.copy(),0
 old=v[1,:4].copy()
 for t in np.linspace(0,1,101):
    v[1,:4]=old*(1-t)+np.array([.9,.48,6.25,6.15])*t
    v[1,1]+=.055*np.sin(np.pi*t)
    yield 55,v.copy(),1
 for a in np.arange(550,901)/10:
    v[1,3]=np.interp(a,[55,70,90],[6.15,6.06,5.88])
    yield a,v.copy(),0
def frames():
 for a,v,j in basic():
    if a==68.1:
        h=v.copy();h[1,3]=np.interp(switch,[55,70,90],[6.15,6.06,5.88])
        for rail in (False,True):yield switch,h,0,1,0,rail
    yield a,v,j,1,0,False
 for pitch in np.linspace(1,0,101)[1:]:yield 90,v,4,pitch,0,False
 for t in np.linspace(0,1,101)[1:]:yield 90,v,5,0,t,False
def run():
 rows=[];pts=[];local=[];low=[];widths=[]
 for a,v,j,pitch,t,rail in frames():
    x,g,q=calc(a,v,j if j in (1,2) else None,pitch,t,rail)
    u=np.stack([q['J'],q['K'][0],q['D'][0]])
    pts.append(u);local.append(q['P'].local(u))
    P=q['P'];low.append(P.low(u));c,s=P.L[:2,0];xx=P.axis[0]
    widths.append(min(1.5-xx+.1*c-1.04*s-.22,1.5-xx+.07*c-1.1*s,1.5+xx-2.076*c-.8*s,1.5+xx-1.13*c-1.1*s))
    rows.append([a,j,*x,*g,pitch,q["B42"][1],u[2,0,1]-.48])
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
 for j in (2,1,0,4,5):
    z=out[out[:,1]==j];print(j,len(z),np.isnan(z[:,2]).sum(),np.nanmin(z[:,7:],0).round(4),np.argmin(z[:,7:],0))
 save('audit',out,'roll,phase,body,shoulder,hand,footA,footB,armOK,legAOK,legBOK,pitch,contactHeight,upperWristGap,bodyGap,crossGap,edgeGap,footGap,pelvisGap')
 save("points",v.reshape(len(v),-1),",".join(f"{t}{j}{s}" for t in ("base","mid","end") for j in range(4) for s in "xyz"))
if __name__=='__main__':run()
