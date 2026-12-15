from power import *
with open('results/grade.csv','w') as f:
 wri=csv.writer(f);wri.writerow('v grade shift_mm body_mm foot_mm mu roll_deg roll_kNm reserve_MPa reach_m'.split())
 for v,w in [(1.52,0),(-1.52,110)]:
    for grade in [0,1,-1,2,-2,3,-3,4,-4,5,-5]:
        a=cycle(v,w,grade=grade)
        y=a['H'][:,1]
        l=min(-1.095,y.min()-1.245);h=max(1.095,y.max()+1.245)
        shift=-(l+h)/2;z,b=storage(a);p=a['p']
        wri.writerow([v,grade,round(shift*1000,2),round(255-max(abs(y+shift))*1000,2),round(405-abs(shift)*1000,2),round(a['mu'].max(),3),np.rad2deg(abs(a['q'][:,:,1]).max()),abs(a['T'][:,:,4]).max(),(np.where(p>15,z[:,9,None,None],z[:,3,None,None])-p).min()-1.5,5-norm(a['d']).max()])
