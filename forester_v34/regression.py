from lock import *
sys.path.insert(0,str(base/'forester_v32'))
import cycle
def rising(r,rad):
 bx,H,si,co,B=[r[k] for k in ('bx','H','si','co','B')]
 g=np.full_like(H,10.)
 for K,A,_ in r['legs']:
    for P,Q,y0 in [(B,K,.43),(K,A,.495)]:
        for f in np.linspace(0,1,201):
            dx,dz=(P+f*(Q-P)).T-[bx,H]
            x=dx*si+dz*co;z=-dx*co+dz*si
            g=np.minimum(g,np.hypot(np.maximum(np.hypot(x-.6,y0+.065*f)-rad,0),np.maximum(abs(z-1.8)-.1,0))-.32625)
 return g
if __name__=='__main__':
 rows=[]
 for kg in [0,250,500,750,1000,1500,2000]:
    cycle.core.insert(-1,(kg,.6,1.8))
    try:r=cycle.cycle(.05)
    finally:cycle.core.pop(-2)
    rows.append([kg,max(r['use']),r['t'][r['use'].argmax()]+184,*r['loads'].max(0),max(r['torque']),min(r['Z1']),min(r['Z2'])])
 print(np.round(rows,4))
 save('rise',rows,'added_kg,use,sec,shoulder,elbow,hip,knee_MPa,ankle,COP,mu,seat_torque,Z1min,Z2min')
 m=work(.025,offset=-.35,lean=.10,twist=.42)
 rows=[]
 for rad in [.1,.12,.14,.16,.24]:
    g=rising(r,rad);w=collar(m,rad=rad)
    rows.append([rad,min(g),r['t'][g.argmin()]+184,min(w),m['t'][w.argmin()]])
 print(rows)
 save('collar',rows,'radius,rise_gap,rise_sec,work_gap,work_sec')
 a=audit(m)
 save('pine',a[::8],'sec,COP,shoulder,elbow,hip,knee,ankle,reach,drive_gap,hip_deg,ankle_deg,cylinder,knee_MPa,wood_bottom,head_gap')
