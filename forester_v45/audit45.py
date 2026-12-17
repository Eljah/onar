from rock45 import *
old=v0.copy()
def frames():
 Q=route(0)[0];v=old.copy()
 for j in (2,3):
    for t in np.linspace(0,1,41):
        v[2,j,2]=old[2,j,2]*(1-t)-2.24*t;v[2,j,1]=.5+.045*np.sin(np.pi*t)
        caps=[]
        for i in [2,3]:
            k,g,c=joints(Q,i,v[2,i:i+1],np.array([np.pi]))
            assert g[0] and k[0,1]-v[2,i,1]>=2.5*np.cos(np.radians(51))
            v[1,i]=k[0];caps.append(c[0])
        yield j,0,(Q,v.copy(),caps,True)
 h0,A,B=bases()
 for t in np.linspace(0,1,61):
    yield 4,h0*t,initial(h0*t,25+2.5*t)
 for h in np.linspace(h0,switch,121):yield 5,h,rock(h)
def validation():
 seq=list(frames());s=[f[2] for f in seq];v=np.array([q[1] for q in s])
 gaps=check(s,240)
 assert np.max(abs(v[0]-old))<1e-7 and all(q[3] for q in s)
 assert max(np.max(abs(v[i]-v[i-1])) for i in [41,82,143])<1e-7
 assert np.max(abs(norm(np.diff(v,axis=1))-[[1.85,1.85,2.5,2.5],[1.95,1.95,2.5,2.5]]))<1e-7
 assert all(max(abs((u[1,:2]-u[0,:2])@Q.T[1]))<1.85/np.sqrt(2) for Q,u,*_ in s)
 cr=cross(dict(J=v[:,0],K=v[:,1],D=v[:,2]))
 foot=np.full(len(s),10.)
 for j in (2,3):
    f=v[:,2,j]-[0,.25,0]
    for i in range(4):
        if i==j:continue
        for b in [0,1]:
            for t in np.linspace(0,1,101):
                q=v[:,b,i]*(1-t)+v[:,b+1,i]*t
                foot=np.minimum(foot,norm(np.maximum(0,abs(q-f)-[.37,.25,1.55]))-(.14 if i<2 else .32)-.0125)
    for idx,(Q,*_) in enumerate(s):
        for name,m,x,y,z,w,h,l in boxes+extra:
            dims=np.array([.28 if name=="seat" else w,h,l])@abs(Q.T)/2
            foot[idx]=min(foot[idx],norm(np.maximum(0,abs(Q.world(np.array([x,y,z]))-f[idx])-dims-[.37,.25,1.55])))
 rows=[];comp=[]
 for i,(phase,angle,(Q,u,c,g)) in enumerate(seq):
    L=Q.local(u);hip=np.degrees(np.arctan2(-(L[1]-L[0])[2:,0],-(L[1]-L[0])[2:,2]))
    assert min(hip)>=-168.66 and max(hip)<=20.55
    # bottom profile retreats 85 mm at z=.39, full depth from .90
    floor=min(block(Q,z)[0],Q.world(rail)[1],Q.world(np.array([-2.045+.085,-.56,.39]))[1])
    f=solve45(Q,u,c,'rail' if phase==5 else 'lift',.25,6 if phase==5 else phase if phase<4 else -1,30 if phase>=4 else 0,point=rail,pair=True)
    rows.append([phase,angle,u[1,0,1]-.14,floor,*gaps[i,2:],cr[i],foot[i],*f,*solve45.ratios])
    if phase==5 and (i-143)%10==0:
        comp.append([angle,*[solve45(Q,u,c,'rail',mu,6,30,point=rail,pair=True)[0] for mu in [0,.1,.25,.4]]])
 rows=np.array(rows)
 print(rows.min(0),rows.max(0),np.argmin(rows,0),flush=True)
 save('path',rows,'phase,pitch,elbowGap,floor,wall,edge,wristGap,bodyGap,linksGap,footGap,use,E1,E2,W1,W2,F1,F2,frame,mu,shear,shoulder1,elbow1,shoulder2,elbow2,hip1,knee1,ankle1,hip2,knee2,ankle2')
 save('points',v.reshape(len(v),-1),','.join(f'{i}{j}{k}' for i in ('base','mid','end') for j in range(4) for k in 'xyz'))
 save('sensitivity',comp,'pitch,mu0,mu010,mu025,mu040')
 assert np.isfinite(rows).all() and rows[:,10].max()<1 and rows[:,2:4].min()>-1e-7 and rows[:,4:10].min()>0
if __name__=='__main__':validation()
