from trials import *
for name in ['rise','step','work']:
 rise=name=='rise'
 a=np.loadtxt('results/'+(name if name!='work' else 'offset')+'.csv',delimiter=',',skiprows=int(name!='work'))
 data=[]
 for j,row in enumerate(a):
    t=j*.05
    p=pose(t,row) if name=='work' else state(t,rise,row[1:3])
    H,D,N,arms=p[:4]
    pts=np.array([arm[:9] for arm in arms])
    def chain(i,inds):
        g=np.linspace(0,1,35)[:,None]
        return np.vstack([pts[i,h]*(1-g)+pts[i,k]*g for h,k in zip(inds,inds[1:])])
    legs=[chain(i,[0,1,2]) for i in range(2)]
    links=[chain(i,[3,4,7]) for i in range(2)]
    def gap(x,y):return np.linalg.norm(x[:,None]-y,axis=2).min()
    leg=gap(*legs)-.48
    al=min(gap(b,c) for b,c in zip(legs,links))-.44
    sw=np.linalg.norm(pts[:,3]-pts[:,7],axis=1)
    bend=np.degrees(np.arccos((sw**2-1.85**2-1.95**2)/(2*1.85*1.95))).max()
    margin=2*.66*cos(np.deg2rad(bend/2))-.36
    data.append([t,leg,al,bend,margin,5-max(np.linalg.norm(pts[:,0]-pts[:,2],axis=1)),np.linalg.norm(pts[0,8]-pts[1,8])])
 z=np.array(data);print(name,z.min(0),z.max(0))
 np.savetxt('results/'+name+'_gaps.csv',z,delimiter=',',header='t,legs,arm_leg,bend_deg,tubes,leg_reserve,jaws_distance',comments='',fmt='%.6f')
