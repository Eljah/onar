from route44 import *
rows=[]
for i in range(181):
 Q,v,*_=route(i)
 L=Q.local(v);hip=np.degrees(np.arctan2(-(L[1]-L[0])[2:,0],-(L[1]-L[0])[2:,2]))
 assert min(hip)>=-168.66 and max(hip)<=20.55
 n,m,x,y,z,w,h,l=boxes[-1];assert n=='seat' and w==.28
 g=[Q.world(np.array([x,y,z]))[1]-np.array([width,h,l])@abs(Q.T[:,1])/2-.5 for width in [.28,.4]]
 rows.append([i,*g,*hip,v[1,1,1]-.14])
save('seat',rows,'index,vertical280,vertical400,hip1,hip2,elbowHeight')
print(rows[130],rows[-1],next(r for r in rows if r[2]<=0))
