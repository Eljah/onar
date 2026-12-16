from run32 import *
from scipy.integrate import cumulative_trapezoid
# Entire machine locked in the first pose. Ground normal n=(cos b,-sin b).
r=cycle(.2)
def rect(x,y,w,h):return [(x+i*w/2,y+j*h/2) for i,j in product([-1,1],repeat=2)]
p=[]
for name,m,x,y,z,w,h,d in boxes:p.extend(rect(x,y,w,h))
p+=rect(0,0,1.21,1.16)
H=r['H'][0]
def disk(x,y,radius):
 phi=np.linspace(0,2*pi,361)
 p.extend(zip(x+radius*np.cos(phi),y+radius*np.sin(phi)))
for j,s in enumerate([1,-1]):
 K,A,_=r['legs'][j];E,J=r['arms'][j]
 for pt,y,rad in [(r['B'],.43,.32),(K,.495,.32),(A,.56,.32),(r['S'],1.35,.14),(E,1.35,.14),(J,1.35,.14)]:disk(pt[0,1]-H,s*y,rad)
 p+=rect(.25-H,s*.56,.5,.74)+rect(.24-H,s*1.35,.48,.22)
 p+=rect(.50,s*1.04,.44,.44)+rect(0,s*1.04,1.06,.12)
p+=rect(.19-H,.5314,.20,.85)
p=np.array(p)
from scipy.spatial import ConvexHull
p=p[ConvexHull(p).vertices]
x=np.average(r['X'][0,:,1]-H,weights=r['mass']);y=np.average(r['lat'],weights=r['mass'])
for sign in [1,-1]:
 b=np.linspace(0,np.pi/2,1801);n=np.array([np.cos(b),-sign*np.sin(b)]);l=np.array([np.sin(b),sign*np.cos(b)])
 h=-(p@n).min(0);shift=cumulative_trapezoid(h,b,initial=0)
 lo=(p@l).min(0);hi=(p@l).max(0)
 z=h+np.array([x,y])@n
 energy=(z-z[-1])*sum(r['mass'])*G
 tau=np.gradient(energy,b)
 print(sign,'static width',hi[0]-lo[0],'max width',max(hi-lo),'no slip',max(hi+shift)-min(lo+shift),'translation',shift[-1],'barrier',max(energy),'torque',max(abs(tau)), 'axis',h[0])
 table('roll'+str(sign),'angle_deg axis_z shift left right width com_z dE_kJ dE_drad'.split(),np.c_[np.degrees(b),h,shift,lo+shift,hi+shift,hi-lo,z,energy,tau][::10])
