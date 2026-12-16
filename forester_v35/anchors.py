from geometry import *
from scipy.optimize import differential_evolution
def dz(v,X):return np.sqrt(np.maximum(0,v[1]**2-(X-v[0])**2))
def solve(m):
 e,k=m['e'],m['k']
 bounds=[(max(v[4]),min(v[5])) for v in (e,k)]
 rows=[]
 for se,sk in [(1,-1),(1,1)]:
    def drift(p):
        return 2.8+se*dz(e,p[0])-sk*dz(k,p[1])
    opt=differential_evolution(lambda p:np.ptp(drift(p)),bounds,seed=42,tol=1e-9)
    print(se,sk,opt.x,opt.fun)
    rows.append([se,sk,*opt.x,opt.fun])
 save('anchors',rows,'elbow_sign,knee_sign,XE,XK,range')
 # Conservative interval enclosure for all possible lateral positions. Include sign flips at zero longitudinal reach.
 for v in (e,k):print('reach bottlenecks',np.argmax(v[4]),np.argmin(v[5]),len(m['a']))
if __name__=='__main__':solve(motion())
