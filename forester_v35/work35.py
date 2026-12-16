from geometry import *
from lock import work,audit,clearance,flex,joint
from forces35 import loads
sys.path.insert(0,str(root/'forester_v32'))
import cycle
m=work(.025,offset=-.35,lean=.1,twist=.42)
a=audit(m)
t=m['t'];valid=((t>=11)&(t<=31.5))|(t>=43)
# Account for pads via original core, without moving the seat in rise.
for name,seq in [('rise',cycle.core),('work',loads.__globals__['core'])]:
 seq.insert(-1,(100,-1.804,1.825))
 try:
    if name=='rise':
        seq.insert(-1,(400,.60,1.8))
        try:r=cycle.cycle(.05)
        finally:seq.pop(-2)
        print('rise',max(r['use']),r['loads'].max(0))
        assert max(r['use'])<1
        save('rise35',np.c_[r['t']+184,r['use'],r['loads'][:,4]][::10],'sec,use,ankle')
    else:
        q=loads(m,400);d=q['data'][valid]
        print('pine',abs(d).max(0));assert max(abs(d[:,-1]))<111.666
        save('pine35',d[::4],'sec,cop,shoulder,elbow,hip,knee,ankle')
 finally:seq.pop(-2)
