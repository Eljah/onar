import cadquery as cq
from trials import *
step=np.loadtxt("results/step.csv",delimiter=",",skiprows=1)
off=np.loadtxt('results/offset.csv',delimiter=',')
for label,t in [('brace',0.),('over',5.),('grip',17.5)]:
 asm=cq.Assembly(name='ONAR19')
 def cv(a):return cq.Vector(*map(float,a*1000))
 def part(n,body,c):asm.add(body,name=n,color=cq.Color(*c))
 def rod(n,a,b,r,c):
    part(n,cq.Solid.makeCylinder(1000*r,1000*np.linalg.norm(a-b),cv(a),cv(unit(b-a))),c)
 def rect(n,a,b,w,h,c):
    v=unit(b-a)
    shape=cq.Workplane(cq.Plane(cv((a+b)/2),cv(v),cv(np.cross(v,Y)))).box(1000*np.linalg.norm(b-a),1000*w,1000*h).val()
    part(n,shape,c)
 dark=(.06,.17,.22);gray=(.47,.60,.65);blue=(.1,.56,.56);gold=(1,.58,.08)
 H,D,N,arms,T,U,F,roll,g,rel,frac,saw=pose(t,off[int(t*20)]) if label=="grip" else state(t,label=="brace",step[int(t*20),1:3])
 for name,d,z,x,w,h,c in [('pelvis',0,0,1.1,1.45,1,gray),('trunk',-.2,1.9,1.4,1.55,3,blue),('head',0,4.175,1.15,1.1,1.55,blue)]:
    o=H+D*z+N*d
    rect(name,o-N*x/2,o+N*x/2,w,h,c)
 for i,(B,K,A,S,E,P,Q,W,C,_,s,beta) in enumerate(arms):
    pre=['R','L'][i]
    rect(pre+'foot',A-.3*Z-1.55*X,A-.3*Z+1.55*X,1.07,.4,dark)
    rod(pre+'thigh',B,K,.24,gray);rod(pre+'shin',K,A,.22,dark)
    rod(pre+'Upper',S,E,.18,dark);rod(pre+'Lower',E,W,.15,gray)
    if label=="brace":
        rect(pre+"Pad",W-.43*Z-.3*X,W-.43*Z+.3*X,.6,.10,gold)
        rod(pre+"Strut",W,W-.38*Z,.115,dark)
    hub=C-.28*F+(2*i-1)*.22*Y
    rod(pre+'adapter',W,hub,.09,gray)
    for j in [-1,1]:
        o=C+j*(rad(s)+.046)*Y
        rod(pre+'claw'+str(j),hub,o-.12*F,.05,gold)
        rod(pre+'wheel'+str(j),o-.12*U,o+.12*U,.046,dark)
        rod(pre+'feed'+str(j),o-.17*U-.048*F,o-.17*U+.048*F,.046,blue)
 o,v=bar(t,arms[0][2])
 for sign in [-1,1]:rect('guard'+str(sign),o-.325*Y+sign*.066*Z-.13*X,o-.325*Y+sign*.066*Z+.13*X,.85,.05,blue)
 rod('pivot',o-.03*Z,o+.26*Z,.085,gold)
 part('bar',cq.Workplane(cq.Plane(cv(saw),cv(v),cv(Z))).box(650,110,16).val(),gray)
 rod('nose',o+.65*v-.008*Z,o+.65*v+.008*Z,.055,gold)
 if label=='over':rod('stump',V(0,-.56,0),V(0,-.56,.40),.15,(.48,.27,.1))
 if label=='grip':part('stem',cq.Solid.makeCone(90,5,14810,cv(T),cv(U)),(.68,.4,.15))
 fn='results/'+label+'.step';asm.export(fn);print(label,len(cq.importers.importStep(fn).solids().vals()))
