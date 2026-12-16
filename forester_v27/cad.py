from pack import boxes
from itertools import combinations
import numpy as np, csv
core=boxes+[("head",0,0,0,4.175,1.21,1.16,1.55)]
import cadquery as cq
asm=cq.Assembly(name='ONAR27')
for a,b in combinations(core,2):
 assert np.any(abs(np.array(a[2:5])-b[2:5])>=(np.array(a[5:])+b[5:])/2-1e-7),(a,b)
for b in core:
 n=b[0];shape=cq.Workplane('XY')
 col=(.14,.56,.55)
 if n.startswith('vessel'):
    shape=shape.circle(117).extrude(1000*b[7]).translate((0,0,-500*b[7]));col=(1,.68,.13)
 else:
    shape=shape.box(*(1000*np.array(b[5:])))
    if n.startswith('pad'):col=(.88,.27,.14)
    if n.startswith(('runner','cross')):col=(.1,.20,.25)
    if n.startswith(('engine_cooling','ASA')):col=(.38,.51,.61)
 asm.add(shape.translate(tuple(1000*np.array(b[2:5]))),name=n,color=cq.Color(*col))
asm.export('ONAR27.step')
assert len(cq.importers.importStep('ONAR27.step').solids().vals())==len(core)
with open('parts.csv','w') as f:
 w=csv.writer(f);w.writerow('name kg x y z dx dy dz'.split());w.writerows(core)
