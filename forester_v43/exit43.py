from steps43 import *
Q,v,c,g,j,t=list(steps())[-1]
rows=[]
for mu in [0,.1,.25,.4,.5,.8]:
 rows.append([mu,*[fit(v,c,mu=mu,free=k)[0] for k in [-1,0,1,4,5,6]]])
save('exit',rows,'mu,all,freeArm1,freeArm2,freeElbow1,freeElbow2,bothElbows')
from scipy.optimize import brentq
def elbow43(h):
 return joints(Q,1,v[2,1:2],np.array([h]))[0][0]
h0=brentq(lambda h:elbow43(h)[1]-.14,3.27,3.29)
assert norm(elbow43(h0)-v[1,1])<1e-7
h1=brentq(lambda h:elbow43(h)[0]-1.36,h0,3.31)
save('swivel',[[h,*elbow43(h),elbow43(h)[1]-.14] for h in np.linspace(h0,h1,51)],'phi,x,y,z,gap')
