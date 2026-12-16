# Millimetres, torso frame, initial relative angle zero. Envelope model only.
import cadquery as cq
import math
from cadquery import Vector as V
from cycle import ax,az
parts=[]
def cyl(r,l,p,d=(0,0,1)):
 parts.append(cq.Solid.makeCylinder(r,l,V(*p),V(*d)))
def block(x,y,z,l,w,h):
 parts.append(cq.Workplane().box(l,w,h).translate((x,y,z)).val())
for s in [-1,1]:
 y=1040*s
 cyl(220,56,(500,y,1500))
 cyl(153,1344,(500,y,1556))
 cyl(62.5,1320,(500,y,180))
 block(542.5,y,-290,85,120,940)
 cyl(500,120,(0,y-60,0),(0,1,0))
# Seat envelope plus centre beam. No bearings, teeth, pipes or piston internals.
parts.append(cq.Workplane().box(400,1600,80).translate((0,0,-100)).rotate((0,0,0),(0,1,0),20).translate((ax*1000,0,az*1000)).val())
p=V(ax*1000,0,az*1000+20)
cyl(75,p.Length,(0,0,0),p.normalized().toTuple())
cyl(120,1600,(ax*1000,-800,az*1000),(0,1,0))
c=cq.Compound.makeCompound(parts)
cq.exporters.export(c,'ONAR32-envelope.step')
q=cq.importers.importStep('ONAR32-envelope.step')
assert q.solids().size()==len(parts) and all(s.isValid() for s in q.solids().vals())
print('STEP',len(parts))
