import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'forester_v51'))
from test51 import *
from scipy.optimize import differential_evolution,brentq
d0,Q0,v0=rotating(13)
F=v0[2,2];D=v0[2,1]
assert np.max(abs(v0-np.loadtxt(root/'forester_v51/points.csv',delimiter=',',skiprows=1)[-1].reshape(3,4,3)))<1e-6
def cylinder(dist):
 return np.sqrt(2.08**2+.53**2+2*2.08*.53*np.cos(np.arccos(dist**2/12.5-1)+np.radians(13)))
rmin=brentq(lambda d:cylinder(d)-1.61,.5,3)
def front():
 S=v0[0,0]
 toe=F[2]-1.55
 for x,z in [(-1.02,toe),(-1.02,toe-.48),(0,toe-np.sqrt(.48**2-.44**2))]:
    print(x,z,norm(S-[x,.48,z]))
 print('closest Z',S[2]-np.sqrt(3.8**2-(S[1]-.48)**2-(S[0]+1.02)**2),rmin)
if __name__=='__main__':front()
