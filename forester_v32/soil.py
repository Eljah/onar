from cycle import *
from scipy.signal import lfilter
import csv
def settle(dt,levels,k,area=.16,extra=500,wide=True,palm=.066):
 # Residual indentation driven by the peak pressure, smoothed with two causal lags.
 sink=None
 for loop in range(18):
    r=cycle(dt,levels,sink,extra,area,wide)
    if not k:return r
    t=r['t']
    p=np.array([r['U']/area,r['Z1']/2.294,r['Z2']/2.294,r['F']/palm])*.001
    p[3,t<0]=0
    p[1,t<-59]=0;p[2,t<-29]=0
    target=np.maximum.accumulate(p,axis=1)/k
    b=np.exp(-dt/1.0)
    def delay(a):return lfilter([1-b],[1,-b],a,axis=1)
    nextsink=delay(delay(target))
    if np.max(abs(nextsink-r['sink']))<1e-7:return r
    sink=nextsink
 raise ValueError('No settlement convergence')
def summary(r):
 q=np.array(r['qs']);y=r['y'];t=r['t']
 swing=y[:,19];stroke=RACK*np.radians(swing.max()-swing.min())
 rel=np.radians(swing)
 # MA3 200/125, net pull, 0.8 MPa return and 90% assumed efficiency
 Ap=pi*.2**2/4;An=Ap-pi*.125**2/4
 p=(r['torque']*.001/(2*RACK*.9)+Ap*.8)/An
 flow=2*An*RACK*np.maximum(0,np.gradient(rel,r['dt']))*60000
 flags=[]
 def check(v,s):
    if not v:flags.append(s)
 check(max(r['use'])<=1,'load')
 check(q[:,:,0].max()**2+.13**2<=25,'leg')
 check(q[:,:,1].min()>=-168.66 and q[:,:,1].max()<=20.55,'hip')
 check(q[:,:,2].min()>=-14 and q[:,:,2].max()<=51,'ankle')
 check(q[:,:,3].min()>=1.61 and q[:,:,3].max()<=2.518,'cylinder')
 check(np.max(y[t<=92,20])<3.799,'reach')
 check(np.min(y[:,[4,5,7,8]])>=-1e-6,'contact')
 check(abs(r['yc']).max()<.8,'roll')
 check(max(abs(r['Q'])/np.maximum(.001,r['F']))<.35,'grip')
 check(max(p)<25,'pressure')
 check(stroke<.85,'stroke')
 check(np.max(r['sink'][0])<hypot(ax,az)+radius-H0,'depth')
 check(np.min(r['seat'][:,1]+r['sink'][0]-radius)>-1e-5,'seat')
 return [r['dt'],*r['levels'],r['area'],sum(r['mass']),*r['sink'].max(1),max(r['U']),max(r['torque']),max(p),max(flow),stroke,abs(r['yc']).max(),q[:,:,1].min(),q[:,:,2].min(),q[:,:,3].min(),max(y[t<=92,20]),max(r['use']),*r['loads'].max(0),'+'.join(flags) or 'OK']
head='dt left right area mass sink_seat sink_L sink_R sink_hand seat_kN hinge_kNm MPa Lmin stroke COP_y hip_min ankle_min cyl_min reach use shoulder elbow hip knee_MPa ankle COP mu status'.split()
if __name__=='__main__':
 for k in [0,30,15,10,5]:
    for ar in [.16,.64]:
        r=settle(.1,(0,0),k,ar)
        s=summary(r)
        print(k,ar,np.round(s[5:15],3),s[-1])
 for h in [-.2,-.1,.05,.1,.15,.2]:
    s=summary(settle(.1,(h,0),0));print(h,s[15:20],s[-1])
