from search import *
from forces import loads, norm
from verify import audit,gap
def joint(m,q):
 # torsion around D, moments at centre of candidate bearing, upper body symmetry
 D,H,N,t=[m[k] for k in ('D','H','N','t')]
 P=H+.6*N+1.8*D
 moment=np.cross(m['tree']+q['cg']*m['U']-P,q['log'])
 for j in range(2):
    for kg,V in q['pos'][len(core)+6+8*j:len(core)+10+8*j]:
        moment+=np.cross(V-P,q['force'](V,kg))
 # centred components contribute zero axial moment by symmetry
 return np.sum(moment*D,axis=1)
def flex(m,alpha):
 # shoulder slider in extended work position; hold global wrist targets
 N,H,D=m['N'],m['H'],m['D'];p=H+.6*N
 u=np.cos(alpha)[:,None];v=np.sin(alpha)[:,None]
 nx=N*u+Y*v;ny=Y*u-N*v;out=[];cmax=[];wall=[]
 for j,(_,_,W,C) in enumerate(m['arms']):
    S=p-.6*nx+2.8*D+(2*j-1)*1.35*ny
    d=W-S;x=(d*nx).sum(1);z=(d*D).sum(1);l=np.hypot(x,z)
    c=(norm(d)**2+1.85**2-1.95**2)/(3.7*l);cmax.append(abs(c))
    phi=(np.arctan2(z,x)+np.arccos(c.clip(-1,1)))[:,None]
    E=S+1.85*(np.cos(phi)*nx+np.sin(phi)*D)
    out.append((S,E,W,C))
    wall.append(np.maximum(abs(S[:,1]),abs(E[:,1]))+.14)
 return dict(m,arms=out),np.max(cmax,0),np.max(wall,0)
def clearance(m):
 g=[]
 for j,(S,E,W,C) in enumerate(m['arms']):
    for P,Q,R in [(S,E,.14),(E,W,.14),(W,C,.11)]:
        G=np.minimum.reduce([gap(m,m['local'](P+f*(Q-P)),j).min(0) for f in np.linspace(0,1,161)])
        g.append(G-R-norm(P-Q)/320)
 return np.min(g,0)
def collar(m,h=1.8,rad=.24):
 vals=[]
 for B,K,A in m['legs']:
    for P,Q in [(B,K),(K,A)]:
        d=np.minimum.reduce([np.hypot(np.maximum(np.hypot(x-.60,y)-rad,0),np.maximum(abs(z-h)-.10,0)) for x,y,z in [m['local'](P+u*(Q-P)).T for u in np.linspace(0,1,201)]])-.32-.00625
        vals.append(d)
 return np.min(vals,0)
if __name__=='__main__':
 m=work(.025,offset=-.35,lean=.10,twist=.42)
 t=m['t'];valid=((t>=11)&(t<=31.5))|(t>=43)
 q=loads(m);T=joint(m,q)
 print('T',abs(T[valid]).max(),t[valid][abs(T[valid]).argmax()])
 print('collar',[(h,round(collar(m,h).min(),3)) for h in [1.2,1.5,1.8,2.1,2.4,2.7]])
 rows=[]
 for kg in [0,250,500,750,1000,1500,2000]:
    z=loads(m,kg)['data'][valid]
    rows.append([kg,*abs(z[:,1:]).max(0)])
 print('mass',np.round(rows,3))
 save('mass',rows,'kg_extra,cop,shoulder,elbow,hip,knee,ankle')
 save('torsion',np.c_[t,T,valid][::4],'time,torque,stationary')
 rows=[]
 for k in [500,1000,2000,4000,8000]:
    for f in [-5,0,5]:
        y=T+f
        alpha=y/k
        mm,c,wall=flex(m,alpha)
        g=clearance(mm)
        rows.append([k,f,max(abs(y[valid])),np.degrees(max(abs(alpha[valid]))),max(c[valid]),min(g[valid]),max(wall[valid]),max(norm(W-S)[valid].max() for S,E,W,C in mm['arms'])])
 print('flex',np.round(rows,5))
 save('flex',rows,'k_kNm_rad,extra_kNm,Tmax,deg,IK_cos,drive_gap,half_width,reach')
