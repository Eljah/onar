from run32 import *
# Kinematic stitch in free space only. No actuator assumed for the roll.
from roll32 import p,x,y
def join():
 r=cycle(.05)
 t=np.linspace(0,60,1201)
 b=np.pi/2*(1-smooth31(t/60));n=np.array([np.cos(b),-np.sin(b)])
 lateral=np.array([np.sin(b),np.cos(b)])
 h=-(p@n).min(0)
 from scipy.integrate import cumulative_trapezoid
 shift=cumulative_trapezoid(h,b,initial=0)
 shift-=shift[-1]
 cg=h+np.array([x,y])@n
 f=shift+(p@lateral).min(0);g=shift+(p@lateral).max(0)
 assert abs(h[-1]-r['H'][0])<1e-8 and abs(shift[-1])<1e-8
 assert abs(cg[-1]-np.average(r['X'][0,:,1],weights=r['mass']))<1e-8
 print('sweep',g.max()-f.min(),'clearance deficit',max(g-f)-3)
 # 0=unpowered geometric roll, 1=prescribed inverse dynamics
 pre=np.c_[t,np.zeros_like(t),np.degrees(b),shift,h,np.zeros_like(t),cg]
 z=np.average(r['X'][:,:,1],weights=r['mass'],axis=1)
 post=np.c_[r['t']+244,r['t']*0+1,r['t']*0,r['t']*0,r['H'],r['a'],z]
 table('joined','sec segment roll_deg lateral pelvis_z pitch_deg COM_z'.split(),np.vstack([pre[::10],post[10::10]]))
 # Residual yaw couple while one foot is lifted; seat friction couple not modelled.
 yawerr=r['yaw']-.56*(r['X1']-r['X2'])
 print('yaw residual kNm',max(abs(yawerr)))
 for v in [0,90,100,160,184,224,234,268,276,348]:
    i=int(v/.05);print(v,np.round(r['y'][i,[1,2,4,5,7,8]],3))
 print('min wrist z',min(r['J'][:,1]),'fit',check(r,1.04,1.5))
if __name__=='__main__':join()
