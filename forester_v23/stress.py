from audit import calc
import csv
with open('results/sweep.csv') as f:head=f.readline()
with open('results/stress.csv','w') as f:
 f.write(head)
 for v in [1.2,1.3,1.35,1.4,1.45,1.50,1.52]:
    for d,w in [(1,0),(-1,110)]:
        for g in (0,-3,3):
            csv.writer(f).writerow(calc(v*d,w,'combined',dict(tau=.15,eff=.78,keep=.5,cap=370),grade=g,ballast=2500,steps=50))
