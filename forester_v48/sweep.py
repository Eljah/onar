from plan import *
def high(h,y,z=0):
 B=copy(base);B.o=base.o+[0,y,z]
 return turn(h,0,-1.347,1.347,P,B)
if __name__=='__main__':
 for h,d in [(40.5,1.4),(41,1.52),(42.5,1.65),(44,1.8),(46,2),(48,2.25),(50,2.6)]:
    state48(h,d,.85)
    print(h,d,pose(h)[3],np.round([fit(pose(h),8,mu)[0] for mu in [.5,.55,.6,.65]],3))
 for d in [3.6,3.8,4,4.25]:
    state48(70,d,.85)
    for y in [0,.2,.4,.6]:
        s=high(70,y)
        print(d,y,s[3],round(norm(s[1][0,0]-s[1][2,0]),2),np.round([fit(s,9,mu)[0] for mu in [.25,.55,.65]],3))
