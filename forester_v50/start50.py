from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'forester_v49'))
from path49 import *
origin=np.loadtxt(root/'forester_v49/points.csv',delimiter=',',skiprows=1)[-1].reshape(3,4,3)
vstart[2]=origin[2]
angle=74.92
y0,z0=origin[0,2,1:]
A,V,C,ok=pose49(angle,y0,z0)
if __name__=='__main__':
 print(ok,V,centre,C,basekg[-8:],X[-6:],Z if not np.isscalar(Z) else 'z')
 print(boxes)
 print(effort((A,V,C,ok),10))
