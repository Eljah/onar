import csv, math
import numpy as np
from math import sin,cos,pi,sqrt
from scipy.interpolate import PchipInterpolator
X,Y,Z=np.eye(3)
def point(x,z,y=0):return np.array([x,y,z])
def unit(u):return u/np.linalg.norm(u)
def hinge(p,q,L,R,y,branch):
    a,b=sqrt(L*L-(p[1]-y)**2),sqrt(R*R-(q[1]-y)**2)
    d=(q-p)*[1,0,1];l=np.linalg.norm(d);u=d/l
    assert abs(a-b)<l<=a+b,(a,b,l,p,q)
    x=(l*l+a*a-b*b)/(2*l)
    return p+Y*(y-p[1])+x*u+branch*sqrt(max(a*a-x*x,0))*np.array([-u[2],0,u[0]])
def smooth(t):
    t=max(0,min(1,t));return t*t*(3-2*t)
# contact at t=0..12, unloading follows the shift of the centre of mass
curve=PchipInterpolator([0,2,5,8,10,12,14,16,19,22,24],
[[-3.75,1.835,-90],[-3.75,1.96,-88],[-3.32,2.04,-62],[-2.20,2.03,-31],[-1.37,1.99,-12],[-.55,2.10,9],[-.29,2.51,20],[-.12,3.14,21],[.02,4.18,13],[0,4.94,0],[0,4.94,0]])
def pose(t):
    x,h,a=curve(t);a*=pi/180
    H=point(x,h);U=point(sin(a),cos(a));F=point(cos(a),-sin(a))
    S=H+2.8*U+1.04*Y;A=point(0,.5,.56)
    K=hinge(H+.43*Y,A,2.5,2.5,.50,1)
    v=smooth((t-12)/7)
    W=point(S[0]-.52-.36*smooth((t-6)/6)+2.77*v,.86+max(0,S[2]-4.12-.86)+.82*v,1.29-.045*v)
    E=hinge(S,W,2.1,2.25,1.17,-1)
    return H,U,F,S,E,W,K,A
def calc(t,rescue=False):
    H,U,F,S,E,W,K,A=pose(t);B=H+.43*Y;T=A+.44*(K-A)
    masses=[(4400,H),(1200,H+2*U),(3000,H+3.03*U-.97*F),(400,H+2.1*U+.1*F),(300,H+4.1*U),(700,H-.2*F+.6*U),(6120,H-1.18*F+.79*U)]
    arm=[(220,S),(540.2,(S+E)/2),(120,E),(406.8,(E+W)/2),(600,W)]
    leg=[(900,(K+B)/2),(600,(K+A)/2),(250,T),(560,point(0,.2))]
    masses+=arm*2+leg*2
    m=sum(j for j,p in masses)
    assert abs(m-24514)<1e-5
    C=sum(j*p for j,p in masses)/m
    def grav(parts,o):return sum(.00981*j*(p[0]-o[0]) for j,p in parts)
    weight=m*.00981/2
    # LP in a single variable: reaction per hand. Use the minimum peak utilization.
    f=np.linspace(0,weight*(1-smooth((t-10.5)/1.5)),1001) if t<=12.00001 else np.zeros(1)
    foot=weight-f
    mx=weight*C[0]-f*W[0]
    cop=mx/np.maximum(foot,1e-8)
    D=1.55-abs(cop)
    press=foot/(2*1.04*np.maximum(D,1.e-8))
    sh=abs(f*(W[0]-S[0])-grav(arm,S))
    el=abs(f*(W[0]-E[0])-grav(arm[3:],E))
    hip=mx-foot*B[0]-grav(leg,B)
    knee=mx-foot*K[0]-grav(leg[1:],K)
    ankle=abs(mx)
    beta=math.acos(np.clip(unit(K-B)@unit(A-K),-1,1))
    lever=.5*abs(math.sin(beta+math.radians(-8 if rescue else 35)))
    rod=abs(knee)/max(lever,1e-6)
    # virtual work with positive flexion opposite sagittal hip angle
    gftH=1.25*abs(hip-knee)/(2.05*.94)
    gftK=1.25*abs(knee)/(2*.94)
    ratios=np.stack([f/(90 if rescue else 60),sh/200,el/120,abs(hip)/300,abs(knee)/300,ankle/150,press/(150 if rescue else 80),gftH/220,gftK/220])
    ratios[:,D<0]=1e6
    j=np.argmin(ratios.max(0))
    def peak(y):return round(float(y[j]),4)
    return [round(t,4),*np.round([H[0],H[2],math.degrees(math.atan2(U[0],U[2])),C[0],C[2],W[0],W[2],math.degrees(beta),lever],5),*map(peak,[f,foot,cop,press,sh,el,abs(hip),abs(knee),ankle,gftH,gftK,rod,ratios.max(0)])]
if __name__=='__main__':
 for rescue in [False,True]:
  with open('results/rescue.csv' if rescue else 'results/rise.csv','w') as out:
    w=csv.writer(out,lineterminator='\n')
    w.writerow('t Hx Hz pitch COMx COMz Wx Wz knee_deg lever_m hand_kN foot_kN COPx kPa shoulder elbow hip knee ankle GFT_H GFT_K rod_kN utilization'.split())
    for t in np.linspace(0,24,481):w.writerow(calc(t,rescue))
