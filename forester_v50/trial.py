from rise50 import *
def trial(y,keys):
 z,h,b,phi,psi=[np.interp(y,keys[:,0],p) for p in keys.T[1:]]
 L=pose49(b,y,z)[0]
 Q,v,c,g=stand(y,z,h,phi,psi)
 K=v[1,2];u=K-v[0,2]
 hip=np.degrees(np.arctan2(-u@L.T[0],-u@L.T[2]))
 beta=np.arccos(norm(v[0,2]-v[2,2])**2/12.5-1)+np.radians(13)
 cyl=np.sqrt(2.08**2+.53**2+2*2.08*.53*np.cos(beta))
 C[:]=c
 cg,_=mass(Q,v)
 cg+=350*G*(L.world(seatLocal)-A.world(seatLocal))/W
 torque=(cg[2]-z)*W-350*G*(L.world(seatLocal)[2]-z)-wt[:,2:].flatten()@(v[:,2:,2]-z).flatten()
 ar=[]
 for j in [0,2]:
    for i,lim in enumerate(([356.07,c[0],111.666] if j==2 else [68.937,49.851])):
        vec=(np.array([v[2,j,0],0,cg[2]])-v[i,j])*(W/2 if j==2 else 0)-((v[i+1:,j]-v[i,j])*wt[i+1:,j,None]).sum(0)
        ar.append(norm(vec[[0,2]])/lim)
 return np.array([y,z,h,b,hip,K[1]-.5,cyl,cg[2],torque,*ar]),Q,L,v
keys=np.array([[y0,z0,118.92,74.92,10,-10],[2,-1.87,118.92,74.92,10,-10],[2.6,-2.2,118,75,10,-10],[3.5,-2.65,110,78,10,-10],[4.2,-2.95,102,83,10,-10],[5.05,-3.26,90,90,-30,-15]])
if __name__=='__main__':
 for y in np.linspace(y0,5.05,16):
    a,Q,L,v=trial(y,keys)
    print(a.round(2))
