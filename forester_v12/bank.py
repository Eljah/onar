"""Quasistatic upper envelope within a restricted contact policy. kN, m."""
from rise import *
from scipy.optimize import linprog
def data(s):return np.genfromtxt('results/'+s+'.csv',delimiter=',',names=True)
witness=[]
def run(r):
 t=r['t'];H,U,D,S,E,W,K,A=pose(t);B=H+.43*Y
 m,p=masspoints(t);w=m*9.81/1000
 V=sum(w)/2;Q=w@p[:,0]/2;Zg=w@p[:,2]
 def moment(o,i,j):return (p[i:j,0]-o[0])@w[i:j]
 b=(1-smooth((t+4)/4))*(V)
 R=r['hand'];F=V-b-R
 if t<-10:b=V;F=0
 if F<0:b=V-R;F=0
 cx=-5.49 if not b else Q/(V)
 cop=(Q-b*cx-W[0]*R)/F if F>1.e-7 else 0
 assert abs(cop)<1.55 and abs(cx+5.49)<1.35,(t,cop,cx)
 # Variables are signed differences from half the nominal pair load,
 # followed by five local transverse moments, then tan(bank).
 I=np.eye(8);dr,df=I[:2];ineq=[];rhs=[]
 def bound(y,k,v):ineq.append(y);rhs.append(v-k)
 def both(y,k,v):bound(y,k,v);bound(-y,-k,v)
 def patch(force,change,width,length,i):
    cap=80*width*length
    bound(-change,-force,0);bound(change,force,cap)
    for j in range(12):
        slope=width/2*(1-(2*j+1)/12)
        intercept=width/2*cap*j*(j+1)/144
        bound(I[i]-slope*change,-slope*force,intercept)
        bound(-I[i]-slope*change,-slope*force,intercept)
 patch(2*b,0*dr,1.54,2*(1.35-abs(cx+5.49)),2)
 for j,s in enumerate([1,-1]):
    patch(R,s*dr,.58,1.8,3+j);patch(F,s*df,1.07,2*(1.55-abs(cop)),5+j)
    for o,i,lim in [(S,8,200),(E,11,120)]:
        a=W[0]-o[0];both(a*s*dr,a*R-moment(o,i,15),lim)
    bound(s*dr,R,100)
    lever=.5*np.linalg.norm(np.cross(unit(K-B),unit(A-K)))
    leg=[]
    for o,i,lim in [(B,22,300),(K,23,min(300,lever*1250/1.25,220*2*.94/1.25)),(A,25,150)]:
        a=cop-o[0];y=a*s*df;k=a*F-moment(o,i,26)
        both(y,k,lim);leg.append((y,k))
    both(leg[0][0]-leg[1][0],leg[0][1]-leg[1][1],220*2.05*.94/1.25)
 eq=2*W[1]*dr+2*A[1]*df+sum(I[2:7])-Zg*I[7]
 def limit(fixed):
    res=linprog(-I[-1],np.array(ineq),rhs,[eq],[0],bounds=([(0,0)]*2 if fixed else [(None,None)]*2)+[(None,None)]*5+[(0,.45)],method='highs')
    if not fixed:
        assert res.success and res.x[-1]>=np.tan(pi/60)
        # Interpolate with the symmetric solution at zero grade.
        x=res.x*np.tan(pi/60)/res.x[-1]
        assert max(np.array(ineq)@x-rhs)<1.e-6 and abs(eq@x)<1e-6
        witness.append([t+16,2*b,R+x[0],R-x[0],F+x[1],F-x[1],*x[2:7],*(abs((cop-K[0])*(F+j*x[1])-moment(K,23,26)) for j in [1,-1])])
    return np.degrees(np.arctan(-res.fun)) if res.success else -1
 return t,t+16,limit(True),limit(False),Zg/(2*V),cop
rows=np.array([run(r) for r in [*data('preload')[:-1],*data('rise')]])
np.savetxt('results/bank.csv',rows,delimiter=',',header='t,elapsed,equal_deg,redistributed_deg,com_z,cop',comments='',fmt='%.7f')
for a in [rows,rows[rows[:,0]>=0],rows[rows[:,0]>=18]]:
 for j in [2,3]:print(a[a[:,j].argmin()])

np.savetxt('results/bank3.csv',witness,delimiter=',',header='elapsed,back,track_down,track_up,foot_down,foot_up,back_roll,hand_roll_down,hand_roll_up,foot_roll_down,foot_roll_up,knee_down,knee_up',comments='',fmt='%.6f')
