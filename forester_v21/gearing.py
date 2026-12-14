from math import *
import numpy as np
M=25.;pitch=pi*M;alpha=radians(20);R=250
def gear(q=0):
 pts=[];rb=R*cos(alpha)
 def h(r):
    a=acos(rb/r)
    return pi/40+tan(alpha)-alpha-tan(a)+a
 for j in range(20):
    c=2*pi*j/20+q
    def pt(r,b):pts.append((r*sin(c+b),r*cos(c+b)))
    pt(218.75,-h(rb))
    for r in np.linspace(rb,275,11):pt(r,-h(r))
    for r in np.linspace(275,rb,11):pt(r,h(r))
    pt(218.75,h(rb))
 return pts
def rack(sign,q):
 pts=[(-742,350)]
 for j in range(-9,9):
    c=(j+.5)*pitch
    for k,d in [(-1,-31.25),(-1,25),(1,25),(1,-31.25)]:
        pts.append((c+k*(pitch/4-d*tan(alpha)-.65),250-d))
 pts=[(-742,350),(-742,281.25)]+pts[1:]+[(742,281.25),(742,350)]
 return [(x+sign*250*q,sign*z) for x,z in pts]
