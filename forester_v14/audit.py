from cycle import *
out=[]
for i in (0,1):
 B,K,A,S,E,M=J[:,i].transpose(1,0,2)
 def ang(d):return np.unwrap(np.arctan2(d[:,0],-d[:,2]))
 for axis,ang0,ratio,idx in [('hip',ang(K-B),2.05,7),('knee',ang(A-K),2,8)]:
    axisangle=ang0-ang(-np.array([x[1] for x in a]))
    speed=np.gradient(axisangle,dt)*ratio*97.7
    torque=1.25*abs(side_load[:,i,0]-side_load[:,i,1] if idx==7 else side_load[:,i,1])*1000/(ratio*.94*.84*97.7)+abs(np.gradient(speed,dt))*.5
    for j in range(n):out.append((times[j],i,axis,speed[j]*30/pi,torque[j],abs(torque[j]*speed[j])/1000))
    print(i,axis, max(abs(speed))*30/pi,torque.max(),np.sqrt(np.mean(torque**2)),max(abs(speed*torque))/1000)
with open('results/motor.csv','w') as f:
 wr=csv.writer(f,lineterminator='\n');wr.writerow('t side axis rpm Nm_upper kW_upper'.split());wr.writerows(out)
com=(m@p.transpose(1,0,2).reshape(len(m),-1)).reshape(-1,3)/sum(m)
print('com',com[[0,240,720,880,-1]])
en=(com[720,2]-com[880,2])*m.sum()*9.81/1000
print('energy',en)
print('slip',max(np.linalg.norm(V[:,:2],axis=1)/V[:,2]))
for j in [340,360,880]:print('pose',j,J[j,0,-1],cop[j],V[j])
from animate import model
with open('results/clear.csv','w') as f:
 wr=csv.writer(f,lineterminator='\n');wr.writerow(['t','min_z','edge_m','tree_gap_x','left','right'])
 for j in range(281):
    tri,_=model(j/5,True);y=tri[:,:,1]
    wr.writerow([j/5,tri[:,:,2].min(),1.5-abs(y).max(),4.13-tri[:,:,0].max(),y.min(),y.max()])
z=np.loadtxt('results/clear.csv',skiprows=1,delimiter=',');print(z.min(0),z.max(0))
