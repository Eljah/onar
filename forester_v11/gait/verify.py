from layout import *
import os
plans=list(csv.DictReader(open("results/plans.csv")))
raw=np.loadtxt("results/poses.csv",delimiter=",",skiprows=1)
baseline={}
with open('results/contacts.csv','w') as ch:
    checks=csv.writer(ch,lineterminator='\n');checks.writerow("id carry A B frames worst projection_mm new volume_cm3".split())
    for p in plans:
        i=int(p['id'])
        b,g,l,t=np.radians([float(p[x]) for x in ['cross','grade','body','tree']])
        axis=np.array([np.sin(g),np.sin(t)*np.cos(g),np.cos(t)*np.cos(g)])
        for k in (0,1):
            if (i,k)==(17,1):continue
            rows=raw[(raw[:,0]==i)&(raw[:,1]==k),1:]
            items,P=parts(rows,k,l,axis)
            if os.getenv("CACHE") and i<34 and i in (1,6,7,9,13,16,21,22,23,24,25,30,31,32,33):
                hits=[[k,h['A'],h['B'],int(h['frames']),int(h['worst']),float(h['projection_mm'])] for h in csv.DictReader(open('first/contacts.csv')) if int(h['id'])==i and int(h['carry'])==k]
            else:hits=study(rows,k,l,axis)
            if i==1:baseline[k]={(h[1],h[2]) for h in hits}
            for h in hits:
                _,a,c,_,j,_=h
                new=(a,c) not in baseline[k]
                vol=round(shape(items[a],j).intersect(shape(items[c],j)).Volume()/1000,5) if new else ''
                checks.writerow([i,*h,int(new),vol])
            ch.flush()
