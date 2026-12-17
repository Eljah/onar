from elbow import *
from copy import copy
from scipy.optimize import linprog
start=np.loadtxt(root/'forester_v42/points.csv',delimiter=',',skiprows=1)[-1].reshape(3,4,3)
start[:,:,2]-=start[0,2,2]
xk=1.347;xw=1.008
fixed=arm(P,.14,xk,xw)
beta0=np.degrees(np.arctan2(fixed[1,2]-2.8,1.555))
def lift(beta,deg):
 b,t=np.radians([beta,deg]);c,s=np.cos(t),np.sin(t)
 Q=copy(P);Q.T=np.array([[0,c,-s],[1.,0,0],[0,s,c]])
 S=fixed[1]+[1.35-xk,np.cos(b)*np.sqrt(1.85**2-(1.35-xk)**2),-np.sin(b)*np.sqrt(1.85**2-(1.35-xk)**2)]
 Q.o=S+.35*Q.T[0]-2.8*Q.T[2]-[1.35,0,0]
 Q.local=lambda v:(v-Q.o)@Q.T.T
 Q.Js=Q.world(np.array([[-.35,-1.35,2.8],[-.35,1.35,2.8],[0,-.43,0],[0,.43,0]]))
 return Q,np.array([S,*fixed[1:]])
def leg(Q,x,z,h,y=.5):
 d=np.array([x,y,z]);k,g,cap=joints(Q,3,d[None],np.array([h]))
 H=Q.Js[3];hip=np.degrees(np.arctan2(-(k[0]-H)@Q.T[0],-(k[0]-H)@Q.T[2]))
 return np.array([H,k[0],d]),g[0] and -168.66<=hip<=20.55 and k[0,1]-y>=2.5*np.cos(np.radians(51)),cap[0]
w=np.array([[270,450],[733.5,750],[803.5,1530]])*G
def half(Q,A,L,cap,mu=.6,scale=False):
 # reaction components (vertical, longitudinal) at elbow, palm and sole + sagittal sole moment
 I=np.eye(8);N,T,F,U,R,V,M,t=I
 e,d,l=A[1,2],A[2,2],L[2,2]
 cg=Q.world(centre)[2]*sum(basekg)*G/2+(w*np.c_[A[:,2],L[:,2]]).sum()
 eq=[N+F+R,T+U+V,e*N+d*F+l*R+M];rhs=[W/2,0,cg]
 rows=[];bs=[]
 def limit(m,c,b):
    for k in [1,-1]:rows.append(k*m-b*t);bs.append(k*c)
 for n,u in [(N,T),(F,U),(R,V)]:rows.extend([u-mu*n,-u-mu*n]);bs.extend([0,0])
 rows.extend([M-1.55*R,-M-1.55*R]);bs.extend([0,0])
 for j,chain in enumerate([A,L]):
    for i,b in enumerate(([68.937,49.851],[356.07,cap])[j]):
        x,y,z=chain[i]
        wt=(chain[i+1:,2]-z)@w[i+1:,j]
        m=((e-z)*N+y*T if i==0 else 0)+(d-z)*F+y*U if not j else (l-z)*R+y*V+M
        limit(m,wt,b)
 limit(M+.5*V,0,111.666)
 res=linprog(t,rows,bs,eq,rhs,bounds=[(0,None),(None,None)]*3+[(None,None),(0,None)])
 return res.x if res.success else np.full(8,np.nan)
if __name__=='__main__':
 for beta,angle in [(beta0,0),(28,1),(23,2),(18,3),(10,5),(0,6),(-10,5)]:
    Q,A=lift(beta,angle)
    print(beta,Q.o.round(2),armgap(Q,A[None]).round(3))
    for z in [-3.69,-2.5,-1.8,-1.4,-1.1,-.9]:
        L,g,c=leg(Q,.9,z,3.15);print(z,g,half(Q,A,L,c).round(2) if g else '')
