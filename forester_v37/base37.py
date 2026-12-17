import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'forester_v36'))
from trace import *
def setup(step=2):
 m=model(route(.25)[0][::-step],.53,1.04,.43)
 update(0)
 r=follow(m)
 a=m['a'];r['phase']=np.where(r['start'],0,np.where(r['end'],2,1))
 r['travel']=np.r_[np.diff(m['x']-m['y']),0]
 return r
if __name__=='__main__':
 r=setup()
 for i in range(3):
    valid=r['phase']==i
    for key in ('F','E','K','xb','z','xe','xk','travel'):
        y=r[key][valid];print(key, y.min(),y.max(),sum(abs(y)) if key=='travel' else '')
