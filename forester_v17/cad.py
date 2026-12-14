import cadquery as cq
from model import *
off=np.loadtxt('results/offset.csv',delimiter=',')
for label,t in [('carry',35.),('tilt',54.),('laid',63.)]:
 asm=cq.Assembly(name='ONAR17')
 def cv(a):return cq.Vector(*map(float,a*1000))
 def part(n,body,c):asm.add(body,name=n,color=cq.Color(*c))
 def rod(n,a,b,r,c):
    part(n,cq.Solid.makeCylinder(1000*r,1000*np.linalg.norm(a-b),cv(a),cv(unit(b-a))),c)
 def rect(n,a,b,w,h,c):
    v=unit(b-a)
    shape=cq.Workplane(cq.Plane(cv((a+b)/2),cv(v),cv(np.cross(v,Y)))).box(1000*np.linalg.norm(b-a),1000*w,1000*h).val()
    part(n,shape,c)
 dark=(.06,.17,.22);gray=(.47,.60,.65);blue=(.1,.56,.56);gold=(1,.58,.08)
 H,D,N,arms,T,U,F,roll,g,rel,frac,saw=pose(t,off[int(t*20)])
 for name,d,z,x,w,h,c in [('pelvis',0,0,1.1,1.45,1,gray),('trunk',-.2,1.9,1.4,1.55,3,blue),('head',0,4.175,1.15,1.1,1.55,blue)]:
    o=H+D*z+N*d
    rect(name,o-N*x/2,o+N*x/2,w,h,c)
 for i,(B,K,A,S,E,P,Q,W,C,_,s,beta) in enumerate(arms):
    pre=['R','L'][i]
    rect(pre+'foot',A-.3*Z-1.55*X,A-.3*Z+1.55*X,1.07,.4,dark)
    rod(pre+'thigh',B,K,.24,gray);rod(pre+'shin',K,A,.22,dark)
    if i:
        for j,(a,b,y,w,h,c) in enumerate([(S,E,.94,.18,.36,dark),(E,P,1.37,.2,.48,blue),(P,Q,1.15,.2,.48,gold),(Q,W,.93,.18,.28,gray)]):
            a=a.copy();b=b.copy();a[1]=b[1]=y+H[1]
            rect(pre+str(j),a,b,w,h,c)
        for j,(o,w) in enumerate([(E,.59),(P,.42),(Q,.42)]):rod('shaft'+str(j),o-Y*w/2,o+Y*w/2,.16,dark)
    else:rod('rightUpper',S,E,.18,dark);rod('rightLower',E,W,.15,gray)
    hub=C-.28*F+(2*i-1)*.22*Y
    rod(pre+'adapter',W,hub,.09,gray)
    for j in [-1,1]:
        o=C+j*(rad(s)+.046)*Y
        rod(pre+'claw'+str(j),hub,o-.12*F,.05,gold)
        rod(pre+'wheel'+str(j),o-.12*U,o+.12*U,.046,dark)
        rod(pre+'feed'+str(j),o-.17*U-.048*F,o-.17*U+.048*F,.046,blue)
 rod('saw',saw-.023*Z,saw+.023*Z,.32,gray)
 rod('stump',V(2.06,0,0),V(2.06,0,.19),.09,(.48,.27,.1))
 part('stem',cq.Solid.makeCone(90,30,length*1000,cv(T),cv(U)),(.68,.4,.15))
 fn='results/'+label+'.step';asm.export(fn);print(label,len(cq.importers.importStep(fn).solids().vals()))
