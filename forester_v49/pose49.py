from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'forester_v48'))
from plan import *
old=np.loadtxt(root/'forester_v48/points.csv',delimiter=',',skiprows=1)[-1].reshape(3,4,3)
vstart[2]=old[2]
Y,Z=old[0,2,1:]
def pose49(h=70,y=Y,z=Z,r=0):
 B=copy(base);B.o=np.array([0.,y,z])
 return turn(h,r,-1.347,1.347,np.zeros(3),B)
def use(s,k=9,mu=.51):
 Q,v,c,g=s
 return solve48(Q,v,c,'lift',mu,k,0)
if __name__=='__main__':
 for h in range(70,111,5):
    s=pose49(h);Q,v,c,g=s
    print(h,g,round(norm(v[0,0]-v[2,0]),3),np.round([use(s,k)[0] for k in [9,2,7]],3),check([s],80)[0,4:].round(3),round(Q.world(P)[1],3))
 print(use(pose49(),2),solve48.ratios)
