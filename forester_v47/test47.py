from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'forester_v46'))
from audit46 import *
D=vstart[2].copy()
def probe(h,d,e=None,m=2):
 vstart[2,:2,2]=D[:2,2]-[d,d if e==None else e]
 Q,v,c,g=roll(h,R,a)
 def f(k,mm):return solve45(Q,v,c,'rail',.25,k,mm,point=geom(h,R,a)[0],pair=True)[0]
 print(h,d,g, np.round([f(6,30),f(7,m),f(8,m),feet(Q,v),*check([(Q,v,c,g)],80)[0,4:]],3),clearance46(Q))
if __name__=='__main__':
 for d in [.22,.32,.42,.52,.62,.72,.82]:
    probe(21,d,.22)
 for h in range(21,39,2):probe(h,.22+(h-21)*.065)
 print([b for b in boxes if b[2]<-1.2 and b[4]<1.4])
