from pathlib import Path
import numpy as np,sys
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'forester_v34'))
from search import route,save,boxes
def geom(data):
 a,b,l,r,w,h,y,g=data.T
 t,u=np.radians([a,b]);x=-(l+r)/2
 def limb(theta,X,Y,R,L):
    s,c=np.sin(theta),np.cos(theta)
    v=h+X*c-Y*s-R
    origin=x+X*s+Y*c
    d=np.sqrt(L**2-v**2)
    low=np.maximum(-1.5+R,origin-d)
    high=np.minimum(1.5-R,origin+d)
    def angle(offset):return np.degrees(np.arcsin(np.clip((c*(offset-origin)+s*v)/L,-1,1)))
    al,ah=angle(low),angle(high)
    return origin,d,np.maximum.reduce([al,-ah,np.zeros_like(al)]),v,low,high
 e=limb(t,-.95,1.35,.14,1.85);k=limb(u,-.6,.43,.32,2.5)
 return locals()
def motion(step=.25):return geom(route(step)[0][::-10])
if __name__=='__main__':
 m=motion();e,k=m['e'],m['k']
 for v in [e,k]:
    print('abduction',v[2].max(),m['a'][v[2].argmax()],m['b'][v[2].argmax()],max(v[4]),min(v[5]))
 for lim in [0,5,10,15,20,25,30,35,40,45]:
    ok=(e[2]<=lim)&(k[2]<=lim)
    print(lim,ok.sum(),m['a'][ok][:1],m['a'][ok][-1:])
 save('angles',np.c_[m['a'],m['b'],m['x'],m['h'],e[2],k[2],e[4],e[5],k[4],k[5]],'chest,pelvis,axis,height,elbow_min_deg,knee_min_deg,Elo,Ehi,Klo,Khi')
