import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'forester_v42'))
from stage import *
P=pose42(90,0);P.o[2]=0;P.Js[:,2]+=.02048803
J=P.Js[[1,3]]
def options(j,x,z,step=1):
 h=np.radians(np.arange(0,360,step))
 d=np.tile([x,.48 if j==0 else .50,z],(len(h),1))
 k,g,cap=joints(P,j*2+1,d,h)
 v=np.stack([np.tile(J[j],(len(h),1)),k,d],axis=1)[:,:,None,:]
 m=P.local(v)
 for b in [0,1]:g&=both(m,m,0,b,80)>(.19 if j else .01)
 g&=k[:,0]>(.33 if j else .15)
 if not j:g&=clearance(P.local(d),P.local(d))>.49
 return np.c_[d,k,h,cap][g]
