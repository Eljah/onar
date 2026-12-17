from pathlib import Path
import sys
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'forester_v39'))
from find import *
from scipy.optimize import brentq
from scipy.optimize import linprog
params=np.loadtxt(root/'forester_v39/chosen.csv',delimiter=',',skiprows=1)
hand0=np.loadtxt(root/'forester_v39/path.csv',delimiter=',',skiprows=1)[-1,8]
base=pose(12.)
def elbow(phi):
 return joints(base,1,params[1:2,:3],np.array([phi]))[0][0]
phi=brentq(lambda a:elbow(a)[1]-.14,4.3,4.5)
p=np.tile(params[None,:,:4],(121,1,1))
p[:,1,3]=np.linspace(params[1,3],phi,len(p))
q=solve(base,p,params[None,2:,4],np.full(len(p),hand0))
J=q['J'];K=q['K'][-1];D=q['D'][-1];cg=q['cg'][-1]
A=np.array([[1]*5+[0,0],*[list(v)+[i,i] for i,v in enumerate(np.array([J[1],K[1],*D[1:]])[:,[0,2]].T)]])
b=W*np.r_[1,cg[[0,2]]]
def opt(fixed,off=None,n=128):
 I=np.eye(7);rows=[];rhs=[]
 a=np.arange(n)*2*np.pi/n
 dirs=np.c_[np.cos(a),np.sin(a)]
 def limit(M,wt,cap):
    rows.extend(dirs@M);rhs.extend(cap*np.cos(np.pi/n)+dirs@wt)
 for j in [1,2,3]:
    f=I[j+1];m=I[j+3] if j>1 else np.zeros(7)
    if j>1:
        rows.extend([m-1.55*f,-m-1.55*f]);rhs.extend([0,0])
    for L,cap in [(J,68.937 if j==1 else 356.07),(K,q['limits'][-1,j])]:
        u=(K[j]-L[j])[[0,2]];v=(D[j]-L[j])[[0,2]]
        M=np.outer(v,f)+np.outer([0,1],m)
        if j==1:M+=np.outer(u,I[1])
        limit(M,u*q['w1'][j]+v*q['w2'][j],cap)
 eq=list(A);val=list(b)
 if fixed:
    for i in (3,4):eq.append(I[i+2]-params[i-1,4]*I[i]);val.append(0)
 bounds=[(0,None)]*5+[(-111.666,111.666)]*2
 if off!=None:bounds[off]=(0,0)
 r=linprog(I[0],rows,rhs,eq,val,bounds=bounds)
 if r.success:
    assert max(abs(A@r.x-b))<1e-6
    return r.x
 return np.full(7,np.nan)
if __name__=='__main__':
 import csv
 assert q['ok'][:-1].all() and q['usage'].max()<1 and min(q['K'][:,1,1])>=.14-1e-9
 k=base.local(q['K'][:,1])
 gap1=min(sample(np.tile(base.local(J[1]),(len(p),1)),k,.14,160).min(),sample(k,np.tile(base.local(D[1]),(len(p),1)),.14,160).min())
 assert gap1>0 and cross(q).min()>0
 print(phi,hand0, gap1,cross(q).min(),cg, K[1])
 with open('modes.csv','w') as f:
    out=csv.writer(f);out.writerow('fixed,contact,shoulder,elbow,hand,footA,footB,Ma,Mb'.split(','))
    for fixed in (True,False):
        for off,name in [(1,'hand'),(2,'elbow'),(None,'both')]:
            x=opt(fixed,off);print(fixed,name,x);out.writerow([fixed,name,*x])
 F=q['F'][:,1:]
 path=np.c_[q['B'],np.zeros(len(p)),F,F[:,1:]*params[2:,4]]
 assert max(abs(A@path[-1]-b))<1e-6
 blend=np.linspace(path[-1],x,101)[1:]
 assert np.max(abs(blend@A.T-b))<1e-6
 np.savetxt('transfer.csv',np.c_[np.r_[p[:,1,3],np.full(100,phi)],np.r_[q['K'][:,1,1]-.14,np.zeros(100)],np.vstack([path,blend])],delimiter=',',header='phi,gap,shoulder,elbow,hand,footA,footB,Ma,Mb',comments='')
