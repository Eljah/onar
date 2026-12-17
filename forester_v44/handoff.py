from route44 import *
Q,v,c,_=route(180)
rows=[]
for f in [10,30]:
 for mu in [.1,.25,.4,.6,.8,1]:
    for free in [5,6]:
        r=fit(Q,v,c,mode='rail',free=free,mu=mu,minfoot=f,railLoad=30)
        rows.append([f,mu,free,*r])
save('handoff',rows,'minFoot,mu,free,use,E1,E2,W1,W2,F1,F2,rail,friction,shear')
print(np.array(rows)[[2,3,14,15]])
