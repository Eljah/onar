from tilt49 import *
def reach(h,d,r=0):
 def f(y):
    Q,v,c,g=tilt(h,y,Z,r)
    j=0
    return norm((v[2,j]-v[0,j])[1:])-np.sqrt(1.85**2-(v[0,j,0]+1.347)**2)-np.sqrt(1.95**2-(v[2,j,0]+1.347)**2)+.005
 return brentq(f,.3,2)
if __name__=='__main__':
 vstart[2,2:,2]=-2.91
 for i in range(9):
    d=.08*i;h=70+.82*i
    vstart[2,:2,2]=old[2,:2,2]-d
    y=reach(h,d)
    for r in [0,-1.14]:
        vstart[2,0,2]=old[2,0,2]-d-(.08 if r else 0)
        a1=reach(h,d,r)
        s=tilt(h,a1,Z,r)
        print(i,h,r,round(a1,3),s[3],np.round([*check([s],60)[0,3:],effort(s,8)[0] if s[3] else -1],3),flush=True)
