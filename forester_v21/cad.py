import knee, cadquery as cq
from gearing import *
import csv
from itertools import combinations
def make(key,mode,ix):
 a=np.loadtxt('results/'+mode+'_hip.csv',delimiter=',',skiprows=1)[ix]
 beta=np.loadtxt('results/'+mode+'.csv',delimiter=',',skiprows=1)[ix,1]
 q=radians(a[3]+74);ang=a[3]
 print(key,ang,beta,flush=True)
 solids={};asm=cq.Assembly(name='ONAR21')
 dark=(.1,.24,.30);steel=(.5,.65,.68);gold=(1,.56,.08);teal=(.06,.55,.54)
 def add(n,s,c):
    assert s.isValid(),n
    asm.add(s,name=n,color=cq.Color(*c));solids[n]=s
 def cyl(r,p,v,l):return cq.Solid.makeCylinder(r,l,cq.Vector(*p),cq.Vector(*v))
 def shaft(r):return cyl(r,(0,-220,0),(0,1,0),690)
 def plate(pts,w,center=365):
    return cq.Workplane('XZ',origin=(0,center+w/2,0)).polyline(pts).close().extrude(w).val()
 def rot(s):return s.rotate((0,0,0),(0,1,0),ang)
 for name,s in knee.build(beta,None).items():
    add('K_'+name,rot(s.translate((0,0,-2500))),teal if 'Shin' in name else gold if name in ('Tube','RodPin') else steel)
 for h in [-181,181]:
    add('Lug'+str(h),rot(plate([(-180,-300),(180,-300),(180,0),(-180,0)],42,h).fuse(cyl(180,(0,h-21,0),(0,1,0),42)).cut(shaft(110))),dark)
 add('Shaft',cyl(110,(0,-210,0),(0,1,0),665),steel)
 add('Pinion',plate(gear(q),150).cut(shaft(110)),gold)
 for sign in [-1,1]:
    add('Rack'+str(sign),plate(rack(sign,q),136),teal)
    for j in [-1,1]:
        n=str(sign)+'_'+str(j);v=(j,0,0)
        def c(r,x,l):return cyl(r,(j*x,365,sign*286),v,l)
        add('Barrel'+n,c(120,250,1070).cut(c(95,249,1036)),dark)
        add('Head'+n,c(94.9,742+sign*j*q*250,75),gold)
 asm.export('results/'+key+'.step')
 print(len(cq.importers.importStep('results/'+key+'.step').solids().vals()),flush=True)
 with open('results/'+key+'_mass.csv','w') as f:
    w=csv.writer(f,lineterminator='\n');w.writerow(['part','steel_kg'])
    for n,z in solids.items():w.writerow([n,round(z.Volume()*7.85e-6,3)])
 with open('results/'+key+'_clash.csv','w') as f:
    w=csv.writer(f,lineterminator='\n');w.writerow(['first','second','mm3'])
    for (i,x),(j,y) in combinations(solids.items(),2):
        a=x.BoundingBox();b=y.BoundingBox()
        if any(getattr(a,k+'max')<=getattr(b,k+'min')+.001 or getattr(b,k+'max')<=getattr(a,k+'min')+.001 for k in 'xyz'):continue
        vol=x.intersect(y).Volume()
        if vol>1:w.writerow([i,j,round(vol,1)])
if __name__=='__main__':
 def peak(mode,col):return abs(np.loadtxt('results/'+mode+'_hip.csv',delimiter=',',skiprows=1)[:,col]).argmax()
 make('carry','balance1',peak('balance1',6))
 make('brace','rise1',0)
 make('stepPose','step0',np.loadtxt('results/step0_hip.csv',delimiter=',',skiprows=1)[:,3].argmax())
