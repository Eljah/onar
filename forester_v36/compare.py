from pathlib import Path
import sys
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'forester_v35'))
from balance35 import *
import work
original=work.gap
def drive(R,Y):
 def gap(m,P,j):
    G=original(m,P,j)
    x,y,z=P.T
    G[-1]=np.hypot(np.maximum(np.hypot(x,z)-R,0),np.maximum(abs(abs(y)-Y)-.06,0))
    return G
 return gap
def model(path,R,Y,B):
 m=geom(path)
 m['k']=m['limb'](m['u'],-.60,B,.32,2.5)
 A,D,C,M=mass()
 m.update(final=True,mass=(A-240.4,D,C+2.5,M))
 work.gap=drive(R,Y)
 return m
def evaluate(m,n):
 return np.array([test(m,i,n,45) for i in range(len(m['a']))])
options=[('stock',.53,1.04,.43),('inside',.53,.06,.43),('small',.25,1.04,.43),('slide',.53,1.04,.33)]
if __name__=='__main__':
 path=route(.25)[0][::-10];rows=[]
 for tag,R,Y,B in options+[('radius',r,1.04,.43) for r in [.24,.26,.27,.28,.29]]+[('hip',.53,1.04,b) for b in [.35,.37,.39,.41]]:
    m=model(path,R,Y,B)
    for n in ([41,81] if tag not in ('radius','hip') else [41]):
        a=evaluate(m,n);ok=np.isfinite(a[:,7]);print(tag,R,B,n,sum(ok),flush=True)
        rows.append([R,Y,B,n,sum(ok),np.nanmax(a[:,15]),np.nanmax(a[:,16])])
        if n==81:save(tag,a,'chest,pelvis,cx,cz,baseX,minZ,maxZ,xe,ze,xk,zk,elbow,knee,body,baseZ,shoulderMoment,hipMoment')
 save('results',rows,'radius,diskY,hipY,grid,ok,maxShoulder,maxHip')
