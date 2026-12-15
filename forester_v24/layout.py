from check import *
import cadquery as cq
asm=cq.Assembly(name='ONAR24')
palette=[(.15,.4,.55),(.16,.65,.56),(.28,.31,.37),(.63,.69,.74),(.98,.62,.11)]
for i,(name,m,x,y,z,l,b,h) in enumerate(boxes):
 sh=cq.Workplane('XY')
 if not name.startswith("vessel"):sh=sh.box(l*1000,b*1000,h*1000)
 else:sh=sh.circle(l*500).extrude(h*1000).translate((0,0,-500*h))
 asm.add(sh.translate((1000*x,1000*y,1000*z)),name=name,color=cq.Color(*palette[min(i,4)]))
asm.export('results/pack.step')
assert len(cq.importers.importStep('results/pack.step').solids().vals())==len(boxes)
for i,j in combinations(boxes,2):
 assert np.any(abs(np.array(i[2:5])-j[2:5])>=(np.array(i[5:])+j[5:])/2)
with open('results/layout.csv','w') as f:
 w=csv.writer(f);w.writerow('name kg x y z length width height'.split());w.writerows(boxes)
