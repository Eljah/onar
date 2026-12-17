from rock45 import *
Q,u,c,g=route(180)
rows=[]
for cap in [49.851,60,61,65,70]:
 for feetMin in [10,30]:
    res=solve45(Q,u,c,'rail',.25,6,feetMin,point=pivot,elbow=cap)
    rows.append([cap,feetMin,*res,*solve45.ratios[:4]*[68.937,cap,68.937,cap]])
save('original',rows,'cap,minFoot,use,E1,E2,W1,W2,F1,F2,frame,mu,shear,shoulder1,elbow1,shoulder2,elbow2')
Q,u,c,g=rock(switch)
rows=[]
for num,pt in enumerate([rail,pad]):
 for feetMin in [0,5,10,20,30]:
    for free in [6,7]:
        res=solve45(Q,u,c,'rail',.25,free,feetMin,point=pt,pair=True)
        rows.append([num,feetMin,free,*res,*solve45.ratios[:4]*[68.937,49.851,68.937,49.851]])
save('next',rows,'pad,minFoot,free,use,E1,E2,W1,W2,F1,F2,frame,mu,shear,shoulder1,elbow1,shoulder2,elbow2')
