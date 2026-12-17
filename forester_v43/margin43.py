from force43 import *
from scipy.optimize import brentq
def obstacle(b):
 Q,v,*_=make(b)
 d=Q.local(v[2,1])
 return [norm(np.maximum(0,abs(d-[x,y,z])-np.array([w,h,l])/2))-.48 for name,m,x,y,z,w,h,l in boxes if name in ['engine_cooling','vessel1_1']]
if __name__=='__main__':
 rows=[]
 for b in [beta0,30,27,25]:
    Q,v,c,g=make(b)
    for mu in [.25,.5,.8]:
        row=[b,Q.o[1]-2.045,mu,*[fit(v,c,mu=mu,free=j)[0] for j in range(4)]]
        print(row,flush=True);rows.append(row)
 save('release',rows,'angle,lift,mu,withoutArm1,withoutArm2,withoutFoot1,withoutFoot2')
 stop=brentq(lambda b:obstacle(b)[0],21,25)
 save('limit',[[b,make(b)[0].o[1]-2.045,*obstacle(b)] for b in [*np.linspace(beta0,20,81),stop]],'angle,lift,coolerGap,tankGap')
 print(stop,make(stop)[0].o)
