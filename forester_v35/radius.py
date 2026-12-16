from balance35 import *
m=motion();A,B,C,M=mass();m['mass']=A-240.4,B,C+2.5,M
m['final']=True
rows=[]
for radius in [.53,.50,.45,.40,.35,.30,.25,.20]:
 m['radius']=radius
 q=np.array([test(m,i,41,45) for i in range(len(m['a']))])
 rows.append([radius,np.isfinite(q[:,7]).sum()])
print(rows)
save('radius',rows,'radius,ok')
