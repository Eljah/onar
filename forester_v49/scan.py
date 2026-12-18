from pose49 import *
for z in [-3,-2.9,-2.8,-2.7,-2.6,-2.5]:
 for x in [.91,1.12]:
    vstart[2,2:,0]=[-x,x];vstart[2,2:,2]=z
    s=pose49();Q,v,c,g=s
    print(z,x,g,round(feet(Q,v),3),np.round([use(s,k,.51)[0] for k in [2,7]],3),flush=True)
