from bridge import *
def swivel(s,p):
 Q,L,v,d,c,g=s
 L=pose49(p,*Q.o[1:])[0]
 return Q,L,v,d+angle-p,c,g
def seatheight(p):
 return -(np.cos(np.radians(p))*P[0]+np.sin(np.radians(p))*P[2])
if __name__=='__main__':
 for p in [65,60,55,50,45,40,35]:
    y=seatheight(p);z=loc(y)
    for h in [114,117,118.92]:
        s=swivel(lean(1,y,z,h-angle),p)
        print(p,round(y,2),round(z,2),h,s[5],np.round([*gaps52(s)[2:4],run(s,seat=False)[0]],3),flush=True)
