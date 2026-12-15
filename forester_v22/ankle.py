import cadquery as cq
from gearing import *
import csv,itertools
def make(label,ang,lean):
 asm=cq.Assembly(name='ONAR22')
 dark=(.1,.24,.3);steel=(.50,.65,.68);gold=(1,.56,.08);teal=(.06,.55,.54)
 solids={}
 def add(n,x,color,rot=True):
    if rot:x=x.rotate((0,0,0),(1,0,0),lean)
    x=x.translate((0,0,500));assert x.isValid()
    solids[n]=x;asm.add(x,name=n,color=cq.Color(*color))
 def cyl(p,d,r,h):return cq.Solid.makeCylinder(r,h,cq.Vector(*p),cq.Vector(*d))
 def box(p,size):return cq.Workplane('XY').box(*size).val().translate(p)
 def plate(poly,w,y=312):return cq.Workplane('XZ',origin=(0,y+w/2,0)).polyline(poly).close().extrude(w).val()
 def pin(r):return cyl((0,-220,0),(0,1,0),r,650)
 def turn(x):return x.rotate((0,0,0),(0,1,0),ang)
 add('Sole',box((0,0,-491),(3100,1070,18)),dark,False)
 for pos in [-1340,-860,-340,340,860,1340]:
    beam=box((pos,0,-433),(114,940,98)).cut(box((pos,0,-433),(94,950,78)))
    if abs(pos)==860:
        for side in [-1,1]:add("Beam"+str(pos)+str(side),beam.intersect(box((pos,side*315,-433),(116,310,104))),teal,False)
        continue
    add('Beam'+str(pos),beam,teal,False)
 for s in [-1,1]:
    add('Rib'+str(s),box((0,480*s,-392),(3030,18,180)),teal,False)
    add('Bearing'+str(s),box((860*s,0,-185),(110,320,594)).cut(box((860*s,0,-300),(120,238,280))).cut(cyl((750*s,0,0),(s,0,0),85,240)),steel,False)
    add('Trunnion'+str(s),cyl((620*s,0,0),(s,0,0),85,510 if s<0 else 320).cut(cyl((619*s,0,0),(s,0,0),60,514)),gold)
    add('CradleEnd'+str(s),box((580*s,20,0),(80,270,255)).cut(box((580*s,20,0),(50,210,195))),dark)
    # split clevis around output shaft
    add('Ear'+str(s),turn(plate([(-115,0),(115,0),(115,335),(-115,335)],40,151*s).fuse(cyl((0,151*s-20,0),(0,1,0),115,40)).cut(pin(80))),steel)
 add('Shin',turn(box((0,0,600),(265,345,530)).cut(box((0,0,600),(237,317,534)))),teal)
 add('CrossShaft',cyl((0,-210,0),(0,1,0),80,595).cut(pin(50)),steel)
 add('Carrier',box((0,-244,0),(1080,64,244)).cut(cyl((0,-290,0),(0,1,0),85,100)),dark)
 q=radians(ang-19)
 add('Gear',plate([(x*.64,z*.64) for x,z in gear(q)],110).cut(pin(80)),gold)
 for s in [-1,1]:
    pts=[(x*.64,z*.64) for x,z in rack(s,0) if abs(x)<375]
    pts=[(-322,224*s),(-322,180*s)]+pts+[(322,180*s),(322,224*s)]
    add('Rack'+str(s),plate([(x+s*160*q,z) for x,z in pts],100),teal)
    for j in [-1,1]:
        def ram(r,start,l):return cyl((j*start,312,183*s),(j,0,0),r,l)
        add('Tube'+str(s)+str(j),ram(88,180,360).cut(ram(70,179,343)),dark)
        add('Head'+str(s)+str(j),ram(69.9,322+s*j*q*160,58),gold)
 # roll actuator in heel, axis X, crank initially vertical
 add('Bell',box((-1170,0,120),(80,96,290)),teal)
 P=np.array([-1170,450,240]);R=np.array([-1170,-240*sin(radians(lean)),240*cos(radians(lean))])
 v=(R-P)/np.linalg.norm(R-P)
 add('RollBarrel',cyl(tuple(P),tuple(v),65,281).cut(cyl(tuple(P+v*20),tuple(v),50,262)),gold,False)
 add('RollRod',cyl(tuple(P+v*72),tuple(v),30,np.linalg.norm(R-P)-128),steel,False)
 asm.export('results/'+label+'.step')
 assert len(cq.importers.importStep('results/'+label+'.step').solids().vals())==len(solids)
 print(label,len(solids),sum(x.Volume()*7.85e-6 for x in solids.values()),flush=True)
 with open('results/'+label+'_clash.csv','w') as f:
    w=csv.writer(f,lineterminator='\n');w.writerow(['a','b','mm3'])
    for (i,x),(j,y) in itertools.combinations(solids.items(),2):
        a=x.BoundingBox();b=y.BoundingBox()
        if any(getattr(a,k+'max')<=getattr(b,k+'min')+.001 or getattr(b,k+'max')<=getattr(a,k+'min')+.001 for k in 'xyz'):continue
        vol=x.intersect(y).Volume()
        if vol>1:w.writerow([i,j,round(vol,1)])
 with open('results/'+label+'_mass.csv','w') as f:
    w=csv.writer(f,lineterminator='\n');w.writerow(['part','kg','density'])
    for i,x in solids.items():rho=2700 if i.startswith(('Beam','Rib','Bearing','Carrier','CradleEnd','Sole')) else 7850;w.writerow([i,x.Volume()*rho*1e-9,rho])
if __name__=='__main__':
 for args in [('stride',35,5),('edge',51,-14),('heel',-14,0)]:make(*args)
