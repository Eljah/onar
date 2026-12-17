from rock45 import *
def measure(Q,u,c,point,pair,feet=30,mu=.25,cap=49.851):
 f=solve45(Q,u,c,'rail',mu,6,feet,point=point,pair=pair,elbow=cap)
 return [*f,*(solve45.ratios[:4]*np.array([68.937,cap]*2))]
def compare():
 Q,v,c,_=route(180)
 for lim in [49.851,65,70]:print('old',lim,measure(Q,v,c,pivot,False,cap=lim))
 setup();rows=[]
 for zz in np.linspace(.39,.99,61):
    h=entry(zz,0,27.5)[0];Q,u,c,g=initial(h,27.5)
    rows.append([zz,h,*measure(Q,u,c,point(zz),True)])
 save('profile',rows,'edge,pitch,use,E1,E2,W1,W2,F1,F2,frame,mu,shear,shoulder1,elbow1,shoulder2,elbow2')
 print('first feasible',next(r[:3] for r in rows if r[2]<=1))
 Q,u,c,g=rock(switch)
 for pt in [rail,pad]:
    for m in [0,10,30]:print(pt[2],m,np.round(measure(Q,u,c,pt,True,m),3))
if __name__=='__main__':compare()
