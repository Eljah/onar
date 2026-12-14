import cadquery as cq
from math import *
import csv
from itertools import combinations
import numpy as np
def build(angle,label):
 asm=cq.Assembly(name='ONAR20')
 dark=(.10,.22,.29);teal=(.06,.56,.54);gold=(1,.61,.12);steel=(.65,.73,.81);red=(.82,.29,.12)
 Y=np.array([0.,1.,0.]);Z=np.array([0.,0.,1.]);K=Z*0
 def vec(a):return cq.Vector(*map(float,a))
 def bar(A,B,w,h):
    v=B-A
    return cq.Workplane(cq.Plane(vec((A+B)/2),vec(v),vec(np.cross(v,Y)))).box(np.linalg.norm(v),w,h).val()
 def cyl(A,B,r):return cq.Solid.makeCylinder(r,float(np.linalg.norm(B-A)),vec(A),vec(B-A))
 def hole(p,r):return cyl(p-500*Y,p+500*Y,r)
 def washer(p,r,i,w):return cyl(p-Y*w/2,p+Y*w/2,r).cut(hole(p,i))
 solids={}
 def add(name,part,c):
    assert part.isValid(),name
    asm.add(part,name=name,color=cq.Color(*c));solids[name]=part
 def leg(t):return np.array([-sin(radians(t)),0.,-cos(radians(t))])
 v=leg(angle);P=2080*Z;R=530*leg(angle+26);J=890*v
 L=np.linalg.norm(R-P);u=(R-P)/L;e=L-1580
 assert 0<e<970
 for s in [-1,1]:
    n='pos' if s>0 else 'neg'
    y=181*s*Y
    # cheeks, 42 mm plate, window in middle
    plate=bar(K+y,P+120*Z+y,42,360).fuse(cyl(y-21*Y,y+21*Y,180)).cut(hole(K,60))
    plate=plate.cut(bar(370*Z+y,1760*Z+y,60,205))
    add(n+'Thigh',plate,dark)
    y=249*s*Y
    lower=bar(y,J+y,76,310).fuse(cyl(y-38*Y,y+38*Y,155)).cut(hole(K,90))
    lower=lower.cut(bar(256*v+y,730*v+y,90,170))
    add(n+'Shin',lower,teal)
    add(n+'KneePin',cyl(151*s*Y,302*s*Y,60),gold)
    add(n+'JointGE120',washer(y,90,60,70),steel)
    for id,p,b in [('Base',P,P+172*Z),('Rod',R,J+95*v)]:
        y=90*s*Y
        add(n+id+'Fork',bar(p+y,b+y,40,320 if id=='Rod' else 260).fuse(cyl(p+y-20*Y,p+y+20*Y,160 if id=='Rod' else 130)).cut(hole(p,60)).cut(bar(J,J+200*v,422,700)),dark if id=='Base' else teal)
 # bridges behind the eye and along the shin
 add('TopBridge',bar(P+172*Z,P+212*Z,320,260),dark)
 add('CalfBridge',bar(J,J+55*v,422,270),teal)
 add('LowerBox',bar(J+55*v,2430*v,310,310).cut(bar(J+54*v,2431*v,286,286)),teal)
 for id,p,d in [('Base',P,u),('Rod',R,-u)]:
    add(id+'Pin',cyl(p-120*Y,p+120*Y,60),gold)
    add(id+'GE120',washer(p,90,60,70),steel)
    eye=washer(p,138,90,80)
    add(id+'Eye',eye,red)
 add('Tube',cyl(P+145*u,P+1275*u,135).cut(cyl(P+175*u,P+1225*u,110)).cut(cyl(P+1224*u,P+1276*u,65)),gold)
 add('Cap',cyl(P+105*u,P+145*u,65).cut(cyl(P-Y*42,P+Y*42,138)),gold)
 add('Piston',cyl(P+(185+e)*u,P+(245+e)*u,109.9),dark)
 add('Rod',cyl(P+(245+e)*u,R-105*u,65).cut(cyl(R-Y*42,R+Y*42,138)),steel)
 if label is None:return solids
 with open('results/'+label+'_parts.csv','w') as f:
    w=csv.writer(f,lineterminator='\n');w.writerow(['part','steel_equiv_kg'])
    for n,z in solids.items():w.writerow([n,round(z.Volume()*7.85e-6,3)])
 print(label,L,sum(z.Volume()*7.85e-6 for z in solids.values()),flush=True)
 fn='results/'+label+'.step';asm.export(fn)
 print('read',len(cq.importers.importStep(fn).solids().vals()),flush=True)
 with open('results/'+label+'_clash.csv','w') as f:
    w=csv.writer(f,lineterminator='\n');w.writerow(['first','second','mm3'])
    for (i,x),(j,y) in combinations(solids.items(),2):
        a=x.BoundingBox();b=y.BoundingBox()
        if any(getattr(a,k+'max')<=getattr(b,k+'min')+.001 or getattr(b,k+'max')<=getattr(a,k+'min')+.001 for k in 'xyz'):continue
        vol=x.intersect(y).Volume()
        if vol>1:w.writerow([i,j,round(vol,1)])
if __name__=='__main__':
 for angle,label in [(12.28,'extended'),(47.63,'loaded'),(130.08,'folded')]:build(angle,label)
