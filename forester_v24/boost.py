from roll import *
import pack
pack.boxes[9:13]=[(b[0],b[1],b[2],b[3]-.135,*b[4:]) for b in pack.boxes[9:13]]
pack.boxes.append(('vessel9',114,-2.555,.54,1.4965,.234,.234,1.933))
with open('results/boost.csv','w') as f:
 w=csv.writer(f);w.writerow('v grade angle eta mass margin_MPa fraction lps mean peak hip_kNm'.split())
 for d in [1,-1]:
    for g in [0,-3,3]:
        for v in [1.45,1.52]:
            angle=11 if d==1 else 8.5
            a=walk23(v*d,110 if d<0 else 0,pitch=angle,N=200,grade=g,ballast=1614,steps=30)
            for eff in [.846,.78]:
                m,z=lines(a,counts=(3,3,2,2),eff=eff);w.writerow([v*d,g,angle,eff,sum(a['m']),m[2],max(m[7:11]),max(m[11:15]),*m[:2],abs(a['T'][:,:,0]).max()])
