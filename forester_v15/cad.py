from model import *
import cadquery as cq
for t,label in [(11.3,'cut'),(26,'top')]:
 h,p,tr,saw,g=pose(t)
 asm=cq.Assembly(name='ONAR15')
 def cv(a):return cq.Vector(*map(float,a*1000))
 def put(name,part,color):asm.add(part,name=name,color=cq.Color(*color))
 def link(n,u,v,r,c):put(n,cq.Solid.makeCylinder(r*1000,float(np.linalg.norm(v-u)*1000),cv(u),cv(unit(v-u))),c)
 def box(n,o,d,c):put(n,cq.Solid.makeBox(*[float(x*1000) for x in d],cv(o-np.array(d)/2)),c)
 dark=(.07,.17,.22);teal=(.07,.5,.48);amber=(1,.58,.11);steel=(.53,.64,.7)
 box('torso',h+1.9*Z-.2*X,[1.4,1.55,3],teal);box('pelvis',h,[1.1,1.45,1],dark)
 box('head',h+4.175*Z,[1.15,1.1,1.55],teal)
 link('pine',tr+.19*Z,tr+15*Z,.09,(.47,.28,.12))
 for s,name,(B,K,A,S,E,W,C,ext) in zip([-1,1],['right','left'],p):
    box(name+'foot',A-.3*Z,[3.1,1.07,.4],dark)
    for n,u,v,r in [('thigh',B,K,.24),('shin',K,A,.21),('upper',S,E,.185),('lower',E,E+unit(W-E)*R,.18),('wrist',W,C+.28*s*Y,.105)]:
        link(name+n,u,v,r,steel)
    if s==1:
        for i in range(1,4):
            end=E+unit(W-E)*(R+ext*i/3)
            link('slide'+str(i),end-1.8*unit(W-E),end,.17-.02*i,dark)
    for i,o in enumerate([B,K,A,S,E,W]):link(name+str(i),o-.21*Y,o+.21*Y,.24,amber)
    for i in (-1,1):
        last=C+.28*s*Y
        for j in range(6):
            a=(j+1)*2.73/6;end=C+.28*(i*X*sin(a)+s*Y*cos(a))
            link(name+'jaw'+str(i)+'_'+str(j),last,end,.055,amber);last=end
 link('disc',saw-.0225*Z,saw+.0225*Z,.32,steel)
 link('rail',V(.30,-1,.51),V(saw[0],-1,.51),.071,teal)
 if saw[1]>-.99:link('feed',V(saw[0],-1,.51),V(saw[0],saw[1],.51),.056,steel)
 link('spindle',V(saw[0],saw[1],.51),saw,.055,dark)
 fn='results/'+label+'.step'
 asm.export(fn)
 print(fn,len(cq.importers.importStep(fn).solids().vals()))
