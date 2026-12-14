"""CAD adapter only. Java supplies pin lengths and mechanism geometry. Units mm."""
import cadquery as cq, math, csv
from pathlib import Path
out=Path('cad');out.mkdir(exist_ok=True)
assy=cq.Assembly(name='ONAR_v05_drive_study')
def add(item,key,clr):
    assy.add(item,name=key,color=cq.Color(clr))
def link(a,b,r):
    u=cq.Vector(*a);v=cq.Vector(*b)-u
    return cq.Solid.makeCylinder(r,v.Length,u,v.normalized())
def node(p,r):
    return link((p[0],p[1],p[2]-r),(p[0],p[1],p[2]+r),r)
rows=list(csv.DictReader(open('results/pass4_actuators.csv')))
for i,row in enumerate(rows):
    name=row['axis'];a,b=[1000*float(row[k]) for k in ('a_m','b_m')]
    flange=float(row['flange_mm']);rod=float(row['rod_mm']);D=float(row['bore_mm'])
    for state in ['min','max']:
        length=1000*float(row['pin_'+state+'_m'])
        ang=math.acos((a*a+b*b-length**2)/(2*a*b))
        y=(7-i)*1600;x=0 if state=='min' else 3650
        o=(x,y,0);p=(x+a,y,0);t=(x+b*math.cos(ang),y+b*math.sin(ang),0)
        pref=name+'_'+state+'_'
        add(link(o,p,35),pref+'frame','#3b5059')
        add(link(o,t,54),pref+'lever','#dc8237')
        add(node(o,95),pref+'pivot','#21333b')
        u=(cq.Vector(*t)-cq.Vector(*p)).normalized()
        start=cq.Vector(*p)+u*(D*.55)
        end=cq.Vector(*p)+u*(float(row['pin_min_m'])*1000-rod*1.6)
        add(link(start.toTuple(),end.toTuple(),flange/2),pref+'max_envelope','#0c7874')
        add(link(end.toTuple(),t,rod/2),pref+'rod','#b2c8ce')
        for idx,pt in enumerate((p,t)):add(node(pt,rod*.8),pref+'pin'+str(idx),'#28373d')
assy.save(str(out/'linkages.step'))
pack=cq.Assembly(name='engine_check')
for x,dims,name,color in [(0,(950,1420,1100),'old_box','#637581'),(1800,(926,1333,2018),'WP10H_catalog','#037e77'),(3600,(860,1600,1200),'WP12_catalog','#d18735')]:
    w,d,h=dims
    pack.add(cq.Workplane('XY').box(w,d,h,centered=(True,True,False)).translate((x,0,0)),name=name,color=cq.Color(color))
pack.save(str(out/'engine.step'))
for p in out.glob('*.step'):
    body=cq.importers.importStep(str(p)).val()
    print(p,len(body.Solids()),body.isValid())
    assert body.isValid() and len(body.Solids())==(112 if p.stem=='linkages' else 3)
