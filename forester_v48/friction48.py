from plan import *
seq=list(plan())
def use(i,mu):
 p,h,s=seq[i]
 fit(s,p,mu)
 return max(solve48.ratios)
m=.51
rows=[[i,h,p,m,use(i,m)] for i,(p,h,s) in enumerate(seq)]
save('friction',rows,'index,pitch,phase,mu,peak')
print(max(rows,key=lambda r:r[-1]),flush=True)
for i in [67,371]:
 print(i,brentq(lambda mu:use(i,mu)-1,.45,.55,xtol=.00001),flush=True)
