from run32 import *
rows=[]
for l,h in product([-.2,-.1,0,.05,.1,.15,.2],repeat=2):
 r=settle(.2,(l,h),5,.64,palm=.132)
 rows.append(summary(r))
table('pads',head,rows)
print(Counter(row[-1] for row in rows))
for z in [(0,0),(.1,-.1)]:
 r=settle(.05,z,5,.64,palm=.132)
 print(z,summary(r),check(r,1.04,1.50))
