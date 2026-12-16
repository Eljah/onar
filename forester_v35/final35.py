from bridge import *
m['mass']=A,B,C,M
m['final']=True
for grid in (41,81):
 q=np.array([test(m,i,grid,45) for i in range(len(m['a']))])
 print(grid,np.isfinite(q[:,7]).sum(),q[np.isnan(q[:,7]),0][::8])
 save('screen'+str(grid),q,'chest,pelvis,cx,cz,baseX,minZ,maxZ,xe,ze,xk,zk,elbow,knee,body,baseZ,shoulderMoment,hipMoment')
rows=[]
for arm,leg in [(False,False),(True,False),(False,True),(True,True)]:
 m.update(arm=arm,leg=leg)
 q=np.array([test(m,i,41,45) for i in range(len(m['a']))])
 rows.append([arm,leg,np.isfinite(q[:,7]).sum()])
print(rows)
save('filters',rows,'arm,leg,ok')
rows=[]
for part in range(4):
 m['parts']=[part]
 q=np.array([test(m,i,41,45) for i in range(len(m['a']))])
 rows.append([part,np.isfinite(q[:,7]).sum()])
save('parts',rows,'only_part,ok')
print(rows)
