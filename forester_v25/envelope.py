from frame import *
import cadquery as cq
asm=cq.Assembly(name='ONAR25')
for i,b in enumerate(boxes):
    name=b[0];o=cq.Workplane("XY");dims=np.array(b[5:])*1000
    if name.startswith('vessel'):o=o.circle(dims[0]/2).extrude(dims[2]).translate((0,0,-dims[2]/2))
    else:o=o.box(*dims)
    if i>=18:
        r=members[i-18];d=dims-2*r[8]*1000;d[r[7]]=dims[r[7]]+2
        o=o.cut(cq.Workplane("XY").box(*d));assert abs(o.val().Volume()*7.85e-6-b[1])<.001
    rgb=(.08,.22,.29) if i>=18 else ((.95,.6,.16) if name.startswith("vessel") else (.1,.59,.52) if i<4 else (.42,.56,.68))
    asm.add(o.translate(tuple(np.array(b[2:5])*1000)),name=name,color=cq.Color(*rgb))
for i,j in combinations(boxes,2):
 assert np.any(abs(np.array(i[2:5])-j[2:5])>=(np.array(i[5:])+j[5:])/2-1e-7),(i,j)
asm.export('results/ONAR25.step')
assert len(cq.importers.importStep('results/ONAR25.step').solids().vals())==len(boxes)
with open('results/parts.csv','w') as f:
 w=csv.writer(f);w.writerow('name mass_kg x y z dx dy dz'.split());w.writerows(boxes)
q=np.vstack([corners(b) for b in boxes+[('head',0,0,0,4.175,1.21,1.16,1.55)]])
angles=np.radians(np.arange(0,180.01,.25))
width=np.ptp(q@(Y[:,None]*np.cos(angles)+X[:,None]*np.sin(angles)),axis=0)
print('core',width.max(),width[360],np.degrees(angles[width>3][0]))
