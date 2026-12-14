import cadquery as cq
from fold import *
for label,t in [('packed',14.5),('unfolding',20.5),('extended',26)]:
 asm=cq.Assembly(name='ONAR16')
 def cv(a):return cq.Vector(*map(float,a*1000))
 def part(n,body,c):asm.add(body,name=n,color=cq.Color(*c))
 def rod(n,a,b,r,c):
    part(n,cq.Solid.makeCylinder(1000*r,1000*np.linalg.norm(a-b),cv(a),cv(unit(b-a))),c)
 def rect(n,a,b,w,h,c):
    v=unit(b-a)
    shape=cq.Workplane(cq.Plane(cv((a+b)/2),cv(v),cv(np.cross(v,Y)))).box(1000*np.linalg.norm(b-a),1000*w,1000*h).val()
    part(n,shape,c)
 dark=(.06,.17,.22);gray=(.47,.60,.65);blue=(.1,.56,.56);gold=(1,.58,.08)
 (S,E,P,Q,W,C),angles=shape(t)
 for k,a,b,y,w,h,c in [('upper',S,E,.94,.18,.36,dark),('base',E,P,1.37,.20,.48,blue),('middle',P,Q,1.15,.20,.48,gold),('end',Q,W,.93,.18,.28,gray)]:
    a,b=beam(a,b,y);d=unit(b-a);z=np.cross(d,Y)
    if k not in ('base','middle'):
        rect(k,a,b,w,h,c);continue
    for i in [-1,1]:
        rect(k+'lip'+str(i),a+z*i*.235,b+z*i*.235,.2,.01,c)
        rect(k+'wall'+str(i),a+Y*i*.095,b+Y*i*.095,.010,.46,c)
        p0=a+d*.35+z*i*.14
        rod(k+'cylinder'+str(i),p0,p0+d*.742,.085,gray)
        rod(k+'piston'+str(i),p0+d*.742,p0+d*1.18,.0315,dark)
        rect(k+'rack'+str(i),p0+d*1.18+z*i*.024,p0+d*1.98+z*i*.024,.11,.048,gray)
    rod(k+'pitch_circle',b-.077*Y,b+.077*Y,.14,dark)
 for j,(o,w) in enumerate([(S,.31),(E,.59),(P,.42),(Q,.42),(W,.24)]):
    rod('shaft'+str(j),o-Y*w/2,o+Y*w/2,.073,gold)
 rod('adapter',W,C+.28*Y,.079,dark)
 for s in [-1,1]:
    v=C+.28*Y
    for k in range(6):
        theta=(k+1)*2.73/6;u=C+.28*(s*X*sin(theta)+Y*cos(theta))
        rod('jaw'+str(s)+'_'+str(k),v,u,.052,gold);v=u
 fn='results/'+label+'.step'
 asm.export(fn)
 print(label,len(cq.importers.importStep(fn).solids().vals()))
