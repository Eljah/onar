from find import *
def knees(p,j):
 J=p.Js[j]
 x=np.linspace(-1.18,1.18,237)
 z=J[2]-np.sqrt(np.maximum(0,2.5**2-(x-J[0])**2-(J[1]-.32)**2))
 K=np.c_[x,x*0+.32,z];A=np.broadcast_to(J,K.shape)
 local=p.local(K)-p.local(J)
 hip=np.degrees(np.arctan2(-local[:,0],-local[:,2]))
 good=(abs(norm(K-J)-2.5)<1e-6)&(abs(local[:,1])<2.5*.707107)&(hip<=20.55)&(hip>=-168.66)&(sample(p.local(A),p.local(K),.32,60)>=0)
 return K[good],356.07/norm((K[good]-J)[:,[0,2]])
def sweep(params,foot,hand):
 rows=[]
 for deg in [0,4,8,12]:
    p=pose(deg);q=solve(p,params,foot,hand)
    arms=[opts(p,j) for j in [0,1]]
    opt=[(a[:,:3],a[:,3]) for a in arms]
    legs=[opts(p,j) for j in [2,3]]
    feet=[(v[:,:3],v[:,3]) for v in legs]
    knee=[knees(p,j) for j in [2,3]]
    cg=q['cg'][0]
    # Hypothetical release. Preserve CG. Allow reaction anywhere on old soles and ignore leg actuator capacities in first case.
    zmax=max(q['D'][0,2:,2])+1.55
    need=W*(cg[2]-zmax)
    possible=sum(max(np.r_[0,f*(u[:,2]-zmax)]) for u,f in opt)
    row=[deg,zmax,need,possible,*[support(opt+v,cg[0],cg[2])/W for v in [feet,knee,[feet[0],knee[1]],[knee[0],feet[1]]]]]
    rows.append(row);print(np.round(row,3),flush=True)
 save('release',rows,'angle,maxSoleZ,need_kNm,arms_kNm,feet,knees,footKnee,kneeFoot')
if __name__=='__main__':sweep(*search())
