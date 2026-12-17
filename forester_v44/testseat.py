from probe44 import *
from scipy.optimize import brentq
def edge(r,b):
 def y(h):return state(r,h,b,1.35)[0].world(np.array([-2.045,-.56,.39]))[1]
 return brentq(y,-4,11)
if __name__=='__main__':
 pairs=[(r,b) for r in [2,3,4,5,6,6.5] for b in np.arange(19,33,.5)]
 s=[state(r,edge(r,b),b,1.35) for r,b in pairs]
 g=check(s,180)
 for r in [2,3,4,5,6,6.5]:
    i=max([i for i,pair in enumerate(pairs) if pair[0]==r],key=lambda i:min(g[i,4:]))
    print(pairs[i],edge(*pairs[i]),g[i].round(4))
