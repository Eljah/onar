from rise31 import *
from itertools import product
def save(name,x,head):
 np.savetxt(name+'.csv',x,fmt='%.7f',delimiter=',',header=head.replace(' ',','),comments='')
def metrics(r):
 y=r['y']
 m=[np.max(r['reach']),np.min(r['foot']),max(r['U']),max(r['torque']),*r['loads'].max(0),max(r['use']),min(r['clear']),np.max(r['a']-r['angle'])]
 valid=m[0]<=3.799 and m[1]>0 and m[11]<=1 and m[12]>=-1e-8 and np.min(r['U'])>=-1e-8
 return [*m,int(valid)]
cols='reach min_foot seat_kN hinge_kNm shoulder elbow hip knee_MPa ankle COP mu use pad_gap swing_deg passed_existing'
def gaps31(r,i):
 # Coordinates in pelvis frame with ground-parallel axes
 d,H,a,si,co=[r[z][i] for z in ('d','H','a','si','co')]
 b=np.array([row[2:] for row in boxes[:-1]])
 def box(p,rad):
    x,y,z=p.T
    w=np.c_[(x+d)*si+(z-H)*co,y,-(x+d)*co+(z-H)*si]
    diff=abs(w[:,None]-b[:,:3])-b[:,3:]/2
    return np.min(np.linalg.norm(diff.clip(0),axis=2))-rad-np.linalg.norm(p[-1]-p[0])/200
 def line(k,y):return np.insert(r[k][i],1,y)
 hip=line('B',.43);knee=line('K',.495);ankle=line('A',.56)
 seat=line('seat',0)
 # central beam at y=0, radius .075. Excludes common bearing housing.
 beam=np.linspace(line('B',0),seat,101)
 cross=np.linspace(seat-[0,.8,0],seat+[0,.8,0],101)
 g=[box(beam,.075),box(cross,.14)]
 for p,q,rad in [(hip,knee,.32),(knee,ankle,.32),(ankle-[1.55,0,.25],ankle+[1.55,0,-.25],.25)]:
    z=np.linspace(p,q,101)
    g.append(box(z,rad))
    g.append(min(np.linalg.norm((z-seat)[:,[0,2]],axis=1))-rad-.14-np.linalg.norm(q-p)/200)
 for E,J in r['arms']:
    e=np.insert(E[i],1,1.27);w=np.insert(J[i],1,1.27)
    g.extend([box(np.linspace(line('S',1.27),e,101),.2),box(np.linspace(e,w,101),.2)])
 floor=np.min(H+b[:,0]*co+b[:,2]*si-abs(co)*b[:,3]/2-abs(si)*b[:,5]/2)
 return [min(g),floor,seat[2]-radius-r['ground'],*g[:2]]
if __name__=='__main__':
 r=calc();y=r['y']
 save('motion',y[::10],'t angle H d seat_angle seat_kN hand_each foot_L foot_R shoulder elbow hip knee_MPa ankle COP mu cylinder hip_angle ankle_angle hinge_kNm use cg COP_L')
 print('base',metrics(r))
 assert metrics(r)[-1] and min(r['hipang'])>=-168.66 and max(r['hipang'])<=20.55 and min(r['ankang'])>=-14 and max(r['ankang'])<=51
 assert min(r['cyl'])>=1.61 and max(r['cyl'])<=2.518
 assert np.all(r['F'][r['t']>=92]==0) and max(abs(r['U'][r['t']>=50]))<1e-7
 assert min(r['lever'])>0
 for E,J in r['arms']:
    assert np.max(abs(np.linalg.norm(E-r['S'],axis=1)-1.85))<1e-7
    assert np.max(abs(np.linalg.norm(J-E,axis=1)-1.95))<1e-7
 grid=[]
 for L,R,G0 in product([-.12,-.10,-.05,0,.05,.10,.15],[-.12,-.10,-.05,0,.05,.10,.15],[-.05,0,.05]):
    z=calc(.1,L,R,G0)
    grid.append([L,R,G0,*metrics(z)])
 save('terrain',grid,'left right seat_level '+cols)
 x=np.array(grid);print('passes',sum(x[:,-1]),'range',x[x[:,-1]>0].min(0),x[x[:,-1]>0].max(0))
 save('convergence',[[dt,*metrics(calc(dt))] for dt in (.2,.1,.05,.025,.0125)],'dt '+cols)
 g=np.array([gaps31(r,i) for i in range(len(y))])
 print('gaps',g.min(0),y[g.argmin(0),0])
 save('gaps',np.c_[y[::10,0],g[::10]],'t minimum box_floor seat_ground beam_box seat_box')
 assert g.min()>-1e-7
 # Repeat initial screen with the same procedure
 old=keys31.copy()
 keys31[2,4]=84
 keys31[5:7,1:4]=[129,1.55,1.32]
 trial=[[L,R,h,*metrics(calc(.1,L,R,h,1.34))] for L,R,h in x[:,:3]]
 save('initial',trial,'left right seat_level '+cols)
 keys31[:]=old
 assert sum(v[-1] for v in trial)==75 and sum(x[:,-1])==147
 omega=np.gradient(np.deg2rad(r['a']-r['angle']),.05)
 power=abs(omega*r['torque'])
 print('hinge kW, absolute kJ',max(power),sum(power)*.05)
 save('hinge',np.c_[r['t'],omega,r['torque'],power][::10],'t rad_s kNm abs_kW')
 # Extra stress cases, beyond the tuning grid
 extra=[]
 for L,R,h in product([-.20,-.16,.18,.22],[-.20,-.16,.18,.22],[-.08,.08]):
    extra.append([L,R,h,*metrics(calc(.1,L,R,h))])
 save('stress',extra,'left right seat_level '+cols)
 print('stress',sum(v[-1] for v in extra))
