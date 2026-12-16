from pack import boxes,saddles,ax,az
from itertools import combinations
import numpy as np, csv
core=boxes+saddles+[("head",0,0,0,4.175,1.21,1.16,1.55)]
import cadquery as cq
asm=cq.Assembly(name='ONAR28')
for a,b in combinations(core,2):
 if a[0]=="seat" and b[0].startswith("saddle"):continue
 assert np.any(abs(np.array(a[2:5])-b[2:5])>=(np.array(a[5:])+b[5:])/2-1e-7),(a,b)
for b in core:
 n=b[0];shape=cq.Workplane('XY')
 col=(.14,.56,.55)
 if n=='seat':
    shape=cq.Workplane('XZ').circle(140).extrude(800,both=True);col=(.93,.54,.10)
 elif n.startswith('vessel'):
    shape=shape.circle(117).extrude(1000*b[7]).translate((0,0,-500*b[7]));col=(1,.68,.13)
 else:
    shape=shape.box(*(1000*np.array(b[5:])))
    if n.startswith("saddle"):
        shape=shape.cut(cq.Workplane("XZ").circle(140).extrude(100,both=True).translate((0,0,1000*(az-b[4]))))
    if n.startswith('pad'):col=(.88,.27,.14)
    if n.startswith(('runner','cross')):col=(.1,.20,.25)
    if n.startswith(('engine_cooling','ASA')):col=(.38,.51,.61)
 asm.add(shape.translate(tuple(1000*np.array(b[2:5]))),name=n,color=cq.Color(*col))
asm.export('ONAR28.step')
assert len(cq.importers.importStep('ONAR28.step').solids().vals())==len(core)
with open('parts.csv','w') as f:
 w=csv.writer(f);w.writerow('name kg x y z dx dy dz'.split());w.writerows(core)
