from delay47 import *
limit=36.
P=change(limit);base=roll(limit,R,a)[0]
def shifted(b):
 n,m,x,y,z,w,b,l=b
 if n=='seat':z+=P[2]-seat[2]
 if n=='lower':x+=.21
 if n in ('pad1_0','pad-1_0'):x+=.02
 return n,m,x,y,z,w,b,l
boxes[:]=list(map(shifted,boxes));extra[:]=list(map(shifted,extra))
centre[:]+=np.array([2*25*(.21+.02),0,350*(P[2]-seat[2])])/sum(basekg)
# Conservative box for extension below the old runners. Added only in link/foot checks.
extension=[("runnerExt",0,-1.88,0,.275,.34,1.12,.27)]
boxes.extend(extension)
def frames():
 try:
    vstart[2,:2,2]=D[:2,2]-.22
    yield 5,21,roll(21,R,a)
    for h,nextH,d in [(21,25,.46),(25,29,.72),(29,33,.98),(33,36,1.4)]:
        for i in [0,1]:
            start=vstart[2,i,2]
            for t in np.linspace(0,1,17):
                vstart[2,i,1]=.48+.06*np.sin(np.pi*t)
                vstart[2,i,2]=start*(1-t)+(D[i,2]-d)*t
                yield 7+i,h,roll(h,R,a)
        for b in np.linspace(h,nextH,21):yield 5,b,roll(b,R,a)
    for h in np.linspace(limit,40.5,31):yield 6,h,turn(h,0,-1.347,1.347,P,base)
 finally:vstart[2]=D
if __name__=='__main__':
 for i,(p,h,(Q,v,c,g)) in enumerate(frames()):
    if i%55 not in [0,1,18,35] and i<221:continue
    pt=P if p==6 else geom(h,R,a)[0]
    print(i,p,h,g,round(solve45(Q,v,c,'rail',.25,max(p,6),2 if p>6 else 30,point=pt,pair=True)[0],3),round(feet(Q,v),3),clearance46(Q,['seat']),round(Q.world(P)[1],3))
