from curve import *
R=3.2;angle=4.
def one(h,R=R,a=angle,m=5,first=7):
 Q,v,c,g=roll(h,R,a)
 return solve45(Q,v,c,'rail',.25,first,m,point=geom(h,R,a)[0],pair=True)
if __name__=='__main__':
 for r,a in [(7.5,3),(3.2,4),(2,6)]:
    for h in [6,8,9,10,12,14,16,18]:
        Q,v,c,g=roll(h,r,a)
        print(r,h, np.round([clearance46(Q)[0],effort(h,r,a,5)[0],one(h,r,a,5)[0],one(h,r,a,0)[0]],3))
