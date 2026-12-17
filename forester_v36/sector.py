from compare import *
def sector(P,angle,margin=9,hub=.17):
 x,y,z=P.T
 a=np.arctan2(z,x)-np.radians(angle-30.5)
 half=np.radians(30.5+margin)
 delta=np.maximum(0,abs((a+np.pi)%(2*np.pi)-np.pi)-half)
 r=np.hypot(x,z)
 d=np.hypot(r*np.sin(delta),np.maximum(r*np.cos(delta)-.53,0))
 d=np.where(delta>np.pi/2,r,d)
 return np.hypot(np.minimum(d,np.maximum(0,r-hub)),np.maximum(abs(abs(y)-1.04)-.06,0))
def update(angle,margin=9,hub=.17):
 def gap(m,P,j):
    G=original(m,P,j)
    G[-1]=sector(P,angle,margin,hub)
    return G
 work.gap=gap
if __name__=='__main__':
 path=route(.25)[0][::-10];m=model(path,.53,1.04,.43);rows=[]
 for theta in [61,0,30,40,45,50,55,58]:
    update(theta)
    q=evaluate(m,41);ok=np.isfinite(q[:,7]);print(theta,sum(ok),flush=True)
    rows.append([theta,sum(ok)])
    if theta==61:save('sector61',q,'chest,pelvis,cx,cz,baseX,minZ,maxZ,xe,ze,xk,zk,elbow,knee,body,baseZ,shoulderMoment,hipMoment')
 save('sector',rows,'theta,balanced')
