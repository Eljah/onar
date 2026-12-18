from plan import *
def validation():
 seq=list(plan());s=[f[2] for f in seq];v=np.array([q[1] for q in s])
 gaps=check(s,240)
 old=np.loadtxt(root/'forester_v47/points.csv',delimiter=',',skiprows=1)[-1].reshape(3,4,3)
 print(np.max(abs(v[0]-old)),flush=True)
 assert np.max(abs(v[0]-old))<1e-6 and all(q[3] for q in s)
 for i,(p,h,(Q,u,c,g)) in enumerate(seq):
    if i and seq[i-1][0]!=p:assert np.max(abs(v[i]-v[i-1]))<1e-7
    if i:
        for j in range(4):
            if p!=(7+j if j<2 else j):assert norm(v[i,2,j]-v[i-1,2,j])<1e-7
    assert min(u[2,:,1]-[.48,.48,.5,.5])>=-1e-8
    assert min(u[1,2:,1]-u[2,2:,1])>=2.5*np.cos(np.radians(51))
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
    assert abs(Q.world(P)[2]-base.world(P)[2])<1e-7
    arc=np.array([geom(t,R,a)[0] for t in np.linspace(a,36,311)])
    assert Q.world(arc)[:,1].min()>-1e-8
    floor=clearance46(Q,["seat"])[0]
    assert Q.world(P)[1]>=-1e-8
    f=fit(s[i],phase,.25 if i<56 else .60)
    assert np.isfinite(f).all() and max(solve48.ratios)<1, (i,phase,angle,f)
    if phase in [2,3,7,8]:assert abs(f[phase+3 if phase<4 else phase-4])<1e-7
    if phase==9:assert abs(f[7])<1e-7
    rows.append([phase,angle,min(u[1,:2,1])-.14,floor,*gaps[i,2:],cr[i],foot[i],*f,*solve48.ratios,Q.world(P)[1]])
    if i in (0,1,26,55,56,67,102,137,172,207,242,277,312,347,370,371,409):
        comp.append([i,angle,phase,*[fit(s[i],phase,mu)[0] for mu in [.25,.45,.55,.60]]])
 rows=np.array(rows)
 print(rows.min(0),rows.max(0),np.argmin(rows,0),flush=True)
 save('path',rows,'phase,pitch,elbowGap,floor,wall,edge,wristGap,bodyGap,linksGap,footGap,use,E1,E2,W1,W2,F1,F2,frame,mu,shear,shoulder1,elbow1,shoulder2,elbow2,hip1,knee1,ankle1,hip2,knee2,ankle2,seatGap')
 save('points',v.reshape(len(v),-1),','.join(f'{i}{j}{k}' for i in ('base','mid','end') for j in range(4) for k in 'xyz'))
 save('sensitivity',comp,'index,pitch,phase,mu025,mu045,mu055,mu060')
 assert np.isfinite(rows).all() and rows[:,10].max()<1 and rows[:,2:4].min()>-1e-7 and rows[:,4:10].min()>0
if __name__=='__main__':validation()
