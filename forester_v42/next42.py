import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'forester_v41'))
from split import *
p=data.copy();p[1:,:4]=np.loadtxt(root/'forester_v41/goal.csv',delimiter=',')
p[1,3]+=2*np.pi
def contact(P):
 return min([P.world(np.array(v)) for v in [(-1.87,1.042,3.95),(-2.045,.56,4.97)]],key=lambda v:v[1])
if __name__=='__main__':
 for a in [45,50,52,54,55,57,59,60,62,64,66,68,69,70,75,80,85,90]:
    x,g,q=test(a,p);P=q['P'];B=contact(P);print(a,P.axis.round(2),B.round(2),np.array(g)*1,q['D'][0,0].round(2),[round(test(a,p,i)[0][0]) if np.isfinite(test(a,p,i)[0][0]) else '-' for i in (2,3)])
