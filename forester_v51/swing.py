import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'forester_v50'))
from check50 import *
def polar(u):
 return np.degrees(np.arctan2(u[1],u[2]))
a0,b0=map(polar,np.diff(V[:,0],axis=0))
def arm(q,i,alpha,beta,x=1.347,s=1.008):
 u=q.copy()
 for j,(l,t,d) in enumerate([(1.85,alpha,x),(1.95,beta,s)]):
    x1=d*(2*i-1);r=np.sqrt(l*l-(u[j,i,0]-x1)**2)
    u[j+1,i]=u[j,i]+[x1-u[j,i,0],r*np.sin(np.radians(t)),r*np.cos(np.radians(t))]
 return u
def swing(t):
 return arm(V,0,a0+(170-a0)*t,b0+(190-b0)*t,1.347-.007*t,1.008-.008*t)
if __name__=='__main__':
 print(a0,b0)
 for t in np.linspace(0,1,21):
    v=swing(t)
    f=effort((A,v,C,True),7,.51)
    print(round(t,2),v[2,0,1:].round(2),np.round(gaps(A,v,0)[:3],3),round(f[0],3),round(f[4],2),flush=True)
