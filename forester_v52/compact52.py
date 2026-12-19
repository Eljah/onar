from audit52 import *
import os
import join52 as j
def compact():
 j.tilt=57.
 j.height=seatheight(j.tilt);j.targetZ=-1.48
 j.start=j.down(1)
 def fold(t):
    Q,L,v,d,c,g=j.start
    h0=d+j.tilt-angle;h=h0+(118-angle-h0)*t
    Q=torso(h,0);Q.o=L.o.copy();v=v.copy()
    v[0,:2]=Q.world(A.local(V[0,:2]))
    for i in [0,1]:v=arm(v,i,160+10*t,180+10*t,1.347-.007*t,1.008-.008*t)
    return Q,L,v,h+angle-j.tilt,c,g
 def rise(t):
    return swivel(lean(1,j.height+t*(y0-j.height),j.targetZ+t*(z0-j.targetZ),118-angle+.92*t),j.tilt+(angle-j.tilt)*t)
 import audit52 as a
 a.start=j.start;a.bend=fold;a.up=rise
 Path('compact').mkdir(exist_ok=True);os.chdir('compact')
 a.audit()
 exec(open('../verify52.py').read(),{'__name__':'verify_compact'})
if __name__=='__main__':compact()
