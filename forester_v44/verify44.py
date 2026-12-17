from route44 import *
def validate(seatWidth=.28):
 ts=np.minimum(1,np.arange(181)/130);s=[route(i) for i in range(181)];v=np.array([u[1] for u in s])
 gaps=check(s,300)
 assert np.max(abs(v[0]-v0))<1e-7 and all(q[3] for q in s)
 assert np.max(abs(norm(np.diff(v,axis=1))-[[1.85,1.85,2.5,2.5],[1.95,1.95,2.5,2.5]]))<1e-7
 assert all(max(abs((u[1,:2]-u[0,:2])@Q.T[1]))<1.85/np.sqrt(2) for Q,u,*_ in s)
 assert np.max(abs(v[:,2]-v0[2]))<1e-7 and np.max(abs(v[:,1,0]-v0[1,0]))<1e-7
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
            dims=np.array([seatWidth if name=="seat" else w,h,l])@abs(Q.T)/2
            foot[idx]=min(foot[idx],norm(np.maximum(0,abs(Q.world(np.array([x,y,z]))-f[idx])-dims-[.37,.25,1.55])))
 print(gaps.min(0),foot.min(),foot.argmin());assert gaps[:,:2].min()>-1e-7 and min(gaps[:,2:].min(),cr.min(),foot.min())>0
 rows=[];sensitivity=[]
 for i,(Q,u,c,g) in enumerate(s):
    data=fit(Q,u,c,mu=.25,free=5,minfoot=30)
    assert data[0]<1 and abs(data[2])<1e-8 and min(data[5:7])>29.999
    rows.append([6.5*ts[i],min(6.5*ts[i]/3,1)*2.3+max(0,i-130)*(pitchEnd-2.3)/50,*gaps[i],cr[i],foot[i],*data])
    if i%10==0:
        sensitivity.append([i,6.5*ts[i],*[fit(Q,u,c,mu=m,free=5,minfoot=30)[0] for m in [0,.1,.15,.2,.25,.4]],fit(Q,u,c,mu=.25,free=6)[0],fit(Q,u,c,mu=.25,free=1)[0]])
 save('path',rows,'roll,pitch,elbowGap,floor,wall,limbWall,wristGap,bodyGap,linkGap,footGap,use,elbow1,elbow2,wrist1,wrist2,foot1,foot2,rail,mu,shear')
 save('friction',sensitivity,'index,roll,mu0,mu010,mu015,mu020,mu025,mu040,bothElbowsFree025,arm2Free025')
 save('points',v.reshape(len(v),-1),','.join(f'{i}{j}{k}' for i in ('base','mid','end') for j in range(4) for k in 'xyz'))
 print(np.min(rows,0),np.max(rows,0),np.max(sensitivity,0))
if __name__=='__main__':validate()
