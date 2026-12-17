from limbs import *
from forces35 import loads
import verify, cycle as c
m=work.work(.025,offset=-.35,lean=.1,twist=.42)
update(0);verify.gap=work.gap
a=verify.audit(m)
c.core.insert(-1,(100,-1.804,1.825))
try:d=loads(m,400)['data']
finally:c.core.pop(-2)
valid=((m['t']>=11)&(m['t']<=31.5))|(m['t']>=43)
assert abs(d[valid,6]).max()<111.666 and min(a[:,8])>0
save('pine',d[valid][::4],'sec,cop,shoulder,elbow,hip,knee,ankle')
print(abs(d[valid]).max(0))
