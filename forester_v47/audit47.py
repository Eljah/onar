from path47 import *
def validation():
 seq=list(frames());s=[f[2] for f in seq];v=np.array([q[1] for q in s])
 gaps=check(s,240)
 old=np.loadtxt(root/'forester_v46/points.csv',delimiter=',',skiprows=1)[-1].reshape(3,4,3)
 print(np.max(abs(v[0]-old)),flush=True)
 assert np.max(abs(v[0]-old))<1e-6 and all(q[3] for q in s)
 assert max(np.max(abs(v[i]-v[i-1])) for i in [1,18,35,56,73,90,111,128,145,166,183,200,221])<1e-7
 assert np.max(abs(v[:,2,2:]-v[0,2,2:]))<1e-9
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
    pt,Z=(P,base.world(P)[2]) if phase==6 else geom(angle,R,a)
    assert abs(Q.world(pt)[2]-Z)<1e-7
    arc=np.array([geom(t,R,a)[0] for t in np.linspace(a,36,311)])
    assert Q.world(arc)[:,1].min()>-1e-8
    floor=clearance46(Q,["seat"])[0]
    assert Q.world(P)[1]>=-1e-8
    free=phase if phase>=7 else 6
    def test(mu,m):return solve45(Q,u,c,'rail',mu,free,m,point=pt,pair=True)
    f=test(.25,2 if phase>=7 else 30)
    rows.append([phase,angle,min(u[1,:2,1])-.14,floor,*gaps[i,2:],cr[i],foot[i],*f,*solve45.ratios])
    if i in (0,18,73,128,183,220,221,251):
        for m in [2,5,30]:comp.append([i,angle,m,*[test(mu,m)[0] for mu in [.1,.25,.4]]])
 rows=np.array(rows)
 print(rows.min(0),rows.max(0),np.argmin(rows,0),flush=True)
 save('path',rows,'phase,pitch,elbowGap,floor,wall,edge,wristGap,bodyGap,linksGap,footGap,use,E1,E2,W1,W2,F1,F2,frame,mu,shear,shoulder1,elbow1,shoulder2,elbow2,hip1,knee1,ankle1,hip2,knee2,ankle2')
 save('points',v.reshape(len(v),-1),','.join(f'{i}{j}{k}' for i in ('base','mid','end') for j in range(4) for k in 'xyz'))
 save('sensitivity',comp,'index,pitch,minFoot,mu010,mu025,mu040')
 assert np.isfinite(rows).all() and rows[:,10].max()<1 and rows[:,2:4].min()>-1e-7 and rows[:,4:10].min()>0
if __name__=='__main__':validation()
