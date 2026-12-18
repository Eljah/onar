from explore import *
def pose(h):
 return turn(h,0,-1.347,1.347,P,base)
def plan():
 state48(40.5,1.4,0)
 yield 6,40.5,pose(40.5)
 for i in [2,3]:
    for t in np.linspace(0,1,25):
        vstart[2,i,2]=D[i,2]-.85*t
        vstart[2,i,1]=.5+.05*np.sin(np.pi*t)**2
        yield i,40.5,pose(40.5)
 for h in np.linspace(40.5,41,5):yield 6,h,pose(h)
 for h,d,end in [(41,1.52,42.5),(42.5,1.65,44),(44,1.8,46),(46,2,48),(48,2.25,51),(51,2.6,55),(55,3,60),(60,3.4,65),(65,4,70)]:
    for i in [0,1]:
        start=vstart[2,i,2]
        for t in np.linspace(0,1,11):
            vstart[2,i,1]=.48+.06*np.sin(np.pi*t)
            vstart[2,i,2]=start*(1-t)+(D[i,2]-d)*t
            yield 7+i,h,pose(h)
    for b in np.linspace(h,end,13):yield 6,b,pose(b)
 for y in np.linspace(0,.38,39):
    B=copy(base);B.o=base.o+[0,y,0]
    yield 9,70,turn(70,0,-1.347,1.347,P,B)
def fit(s,p,mu=.60):
 Q,v,c,g=s
 return solve48(Q,v,c,'rail' if p!=9 else 'lift',mu,p,2 if p in [7,8] else 30,point=P,pair=True)
