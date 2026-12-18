from trial import *
def check50():
 seq=[trial(y,keys) for y in np.unique(np.r_[np.linspace(y0,5.05,161),keys[:,0]])]
 rows=np.array([s[0] for s in seq]);v=np.array([s[-1] for s in seq])
 assert np.max(abs(norm(np.diff(v,axis=1))-[[1.85,1.85,2.5,2.5],[1.95,1.95,2.5,2.5]]))<1e-7
 assert np.max(abs(v[:,2,2:]-V[2,2:]))<1e-8
 upper=np.array([Q.local(u) for _,Q,L,u in seq])
 lower=np.array([L.local(u) for _,Q,L,u in seq])
 rel=rows[:,2]-rows[:,3]
 def gap(p,r):
    y=p.shape[:2]
    a=np.minimum(clearance(p,r),sector(r.reshape(-1,3),np.repeat(rel,y[1])))
    return a.reshape(y).min(1)
 def seg(p,i,b):
    return p[:,b:b+1,i]+(p[:,b+1:b+2,i]-p[:,b:b+1,i])*np.linspace(0,1,241)[None,:,None]
 link=np.min([gap(seg(upper,i,b),seg(lower,i,b))-(.14 if i<2 else .32)-norm(v[:,b,i]-v[:,b+1,i])/480 for i in [0,2] for b in (0,1)],0)
 wrist=gap(upper[:,2,:2],lower[:,2,:2])-.48
 between=cross(dict(J=v[:,0],K=v[:,1],D=v[:,2]))
 edge=np.min(1.5-abs(v[:,:,:,0])-[[.14,.14,.32,.32],[.14,.14,.32,.32],[.48,.48,.37,.37]],(1,2))
 floor=[];foot=[];grab=[]
 for row,Q,L,u in seq:
    distances0=[];distances1=[]
    for name,m,x,y,z,w,h,l in boxes+extra:
        T=L if name=='seat' else Q
        O=T.world(np.array([x,y,z]));half=np.array([w,h,l])@abs(T.T)/2
        distances0.append(O[1]-half[1])
        for f in u[2,2:]:distances1.append(norm(np.maximum(0,abs(O-f+[0,.25,0])-half-[.37,.25,1.55])))
    floor.append(min(min(distances0),u[2,0,1]-.48))
    foot.append(min(distances1))
    grab.append(min(norm((u[b,i]+np.linspace(0,1,201)[:,None]*(u[b+1,i]-u[b,i]))-u[2,0]).min()-.48-.32-.00625 for b in [0,1] for i in [2,3]))
 a=np.c_[rows,link,wrist,between,edge,floor,foot,grab]
 print(a.min(0),a.max(0),a.argmin(0),flush=True)
 save('rise',a,'yHip,zHip,torso,pelvis,hipAngle,kneeHeight,cylinder,cgZ,waistTorque,shoulder,elbow,hip,knee,ankle,bodyGap,wristGap,linksGap,edge,floor,footGap,wristLeg')
 save('points',v.reshape(len(v),-1),','.join(f'{i}{j}{k}' for i in ('base','mid','end') for j in range(4) for k in 'xyz'))
 assert min(a[:,14:].flat)>0 and max(a[:,9:14].flat)<1
 assert np.all((rows[:,4]>=-168.66)&(rows[:,4]<=20.55)&(rows[:,5]>=2.5*np.cos(np.radians(51)))&(rows[:,6]>=1.61)&(rows[:,6]<=2.518)&(abs(rows[:,7]+2.91)<1.55))
if __name__=='__main__':check50()
