from verify import *
m=work(.05,offset=-.35,lean=.1,twist=.42)
T=m['tree'];U=m['U'];t=m['t']
def wood(p):
    u=np.clip(((p-T)*U).sum(1),0,length)
    return norm(p-T-u[:,None]*U)-rad(u)
for j,(S,E,W,C) in enumerate(m['arms']):
 B,K,A=m['legs'][j]
 for a,b,rad0 in [(S,E,.14),(E,W,.14),(B,K,.32),(K,A,.32)]:
    g=np.minimum.reduce([wood(a+f*(b-a)) for f in np.linspace(0,1,101)])-rad0
    print(j,g.min(),t[g.argmin()])
print('CG',length)
for x in [14,23,48,55,60,63]:
 k=round(x/.05);print(x,T[k],[(a[3][k]-T[k])@U[k] for a in m['arms']])
