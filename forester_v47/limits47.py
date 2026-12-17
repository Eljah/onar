from path47 import *
def knee(h,d):
 vstart[2,2:,2]=D[2:,2]-d
 Q,v,c,g=turn(h,0,-1.347,1.347,P,base)
 r=norm(v[0,2]-v[2,2])
 return np.sqrt(2.08**2+.53**2+2*2.08*.53*np.cos(np.arccos(r*r/12.5-1)+np.radians(13)))
def hand(h):
 Q,v,c,g=turn(h,0,-1.347,1.347,P,base)
 L=np.sqrt(1.85**2-(1.347-v[0,1,0])**2)+np.sqrt(1.95**2-(1.347-v[2,1,0])**2)
 return L-norm((v[0,1]-v[2,1])[1:])
vstart[2,:2,2]=D[:2,2]-1.4
print(brentq(lambda h:knee(h,0)-1.61,40,43),brentq(hand,40,43))
save('limits',[[h,hand(h),*[knee(h,d) for d in [0,.05,.1,-.05]]] for h in np.linspace(40,45,51)],'pitch,armReserve,knee,kneeOut50,kneeOut100,kneeIn50')
