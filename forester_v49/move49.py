from pose49 import *
from load49 import *
import warnings
warnings.filterwarnings('ignore',message='Unrecognized options')
def effort(s,k=9,mu=.51):
 Q,v,c,g=s
 return solve49(Q,v,c,'lift',mu,k,0)
if __name__=='__main__':
 for z in [-3.09,-2.91]:
    vstart[2,2:,2]=z
    for h in [70,72,74,76,78,80]:
        for y in [1.17,1.07,.97,.87]:
            s=pose49(h,y);Q,v,c,g=s
            if not g or Q.world(P)[1]<0:continue
            print(z,h,y,np.round([effort(s,7,m)[0] for m in [.51,.6,.7]],3))
