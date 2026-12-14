"""CAD and envelope validation for Java trajectories. Dimensions in metres internally."""
import csv,itertools,sys
from pathlib import Path
import numpy as np
from numpy.linalg import norm
from dataclasses import dataclass
X,Y,Z=np.eye(3)
def unit(v):return v/np.maximum(1e-14,norm(v,axis=-1,keepdims=True))
def dot(a,b):return np.sum(a*b,axis=-1)
@dataclass
class Part:
    center:np.ndarray
    basis:np.ndarray
    half:np.ndarray
    color:str
    cyl:bool
def parts(rows,carry):
    points=rows[:,3:].reshape(-1,18,3)
    n=len(rows)
    zero=np.zeros((n,3))
    P=points[:,0].copy()
    points=points-P[:,None,:]
    for j in [14,16]:points[:,j]+=P
    items={}
    def make(name,c,z,h,col,cyl=False):
        z=unit(z+zero);x=unit(np.cross(np.where((np.abs(z[:,0])<.8)[:,None],Y,Z),z))
        bad=norm(x,axis=1)<.5
        x[bad]=unit(np.cross(Z,z[bad]))
        y=np.cross(z,x)
        items[name]=Part(c+zero,np.stack((x,y,z),1),np.array(h),col,cyl)
    def drum(name,c,d,r,L,col):make(name,c,d,[r,r,L/2],col,True)
    def box(name,c,h,col):make(name,c,Z,np.array(h)*.5,col)
    def bar(name,p,q,r,col):
        length=norm(q-p,axis=1)
        if np.ptp(length)>1e-4:raise ValueError(name)
        drum(name,(p+q)/2,q-p,r,length.mean(),col)
    frame='#435764';dark='#203842';yellow='#eba83b';jade='#137976';steel='#aec2cb'
    box('Pelvis',[0,0,0],[.72,1.60,.54],frame)
    box('Spine',[.08,0,1.25],[.66,1.05,2.1],frame)
    box('Cab',[.26,0,2.33],[.94,2.10,1.06],yellow)
    box('Glass',[.745,0,2.45],[.05,1.83,.62],dark)
    box('Head',[.42,0,4.07],[.95,1.1,1.16],jade)
    box('Neck',[.38,0,3.18],[.45,.55,.65],dark)
    box('Backpack',[-1.05,0,1.46],[1.12,1.52,2.06],jade)
    if carry:drum('Tree',points[:,1]+8.2*Z,Z,.095,16.4,'#98643e')
    for s,tag in enumerate(['R','L']):
        sign=2*s-1
        F=points[:,2+s];A=F+.5*Z
        K,H,S,E,W=[points[:,4+5*s+j] for j in range(5)]
        z=unit((H-A)*[0,1,1]);y=sign*np.cross(z,X)
        D=points[:,14+2*s]
        C=points[:,15+2*s]
        def cyl(key,*args):drum(tag+key,*args)
        box(tag+'Foot',F+.20*Z,[2.4,1.4,.40],dark)
        bar(tag+'Shin',A+.15*unit(K-A),K,.209,frame);bar(tag+'Thigh',K,H,.233,frame)
        cyl('Knee',K,y,.295,.52,yellow)
        cyl('Ankle',A,y,.21,.50,steel)
        bar(tag+'Arm',S,E,.19,frame);bar(tag+'Fore',E,W-.43*unit(W-E),.168,steel)
        cyl('Elbow',E,Y,.23,.46,jade)
        cyl('Gripper',W,Z,.32,.62,yellow)
        cyl('Shoulder',S,Y,.32,.56,dark)
        cyl('Tool',C,y,.58,.23,jade)
        bar(tag+'Bracket',A+.44*(K-A),C,.082,dark)
        # Parallelogram in the local plane of the rolling hip. Rod OD 150 mm.
        off=.37*y
        bar(tag+'CrankH',H+off,H+off+D,.09,yellow)
        bar(tag+'CrankK',K+off,K+off+D,.09,yellow)
        bar(tag+'Tie',H+off+D,K+off+D,.075,steel)
        cyl('Stub',K+.3*y,y,.095,.24,dark)
        for j,t in enumerate([1,-1]):
            label=['Flex','Kdrive'][j];d=1.30
            g=H+t*.495*X+.66*z
            cyl(label+'GFT',g+(d-.19)*y,y,.3675,.565,jade)
            cyl(label+'Motor',g+(d+.38)*y,y,.29,.55,dark)
            radius=.825/(1+[2.05,1.82][j])
            cyl(label+'Pinion',g+(.65-t*.08)*y,y,radius,.115,steel)
            cyl(label+'Wheel',H+(.65-t*.08)*y,y,.825-radius,.115,yellow)
        cyl('RollGFT',[-1.03,sign*.78,0],X,.3675,.565,jade)
        cyl('RollMotor',[-1.60,sign*.78,0],X,.29,.55,dark)
    return items,P

def separating(a,b,ix):
    d=b.center[ix]-a.center[ix];u=a.basis[ix];v=b.basis[ix]
    dirs=np.concatenate([u,v,np.cross(u[:,:,None,:],v[:,None,:,:]).reshape(len(ix),9,3)],axis=1)
    lens=norm(dirs,axis=2)
    dirs=unit(dirs)
    def extent(p,W):
        coeff=np.abs(dirs@W.transpose(0,2,1))
        if p.cyl:return p.half[0]*norm(coeff[:,:,:2],axis=2)+p.half[2]*coeff[:,:,2]
        return coeff@p.half
    gap=abs((dirs@d[:,:,None])[:,:,0])-extent(a,u)-extent(b,v)
    gap[lens<1e-6]=-1e10
    return gap.max(axis=1)
def study(rows,k):
    items,P=parts(rows,k);hits=[]
    for a,b in itertools.combinations(items,2):
        u,v=items[a],items[b]
        ix=np.where(norm(u.center-v.center,axis=1)<=norm(u.half)+norm(v.half)+.005)[0]
        if not len(ix):continue
        gap=separating(u,v,ix)
        if min(gap)<-1e-5:
            j=ix[np.argmin(gap)]
            hits.append([k,a,b,int(np.sum(gap< -1e-5)),j,round(min(gap)*1000,1)])
    return hits

def shape(p,j):
    import cadquery as cq
    v=lambda x:cq.Vector(*(x*1000))
    a,b,c=p.basis[j]
    if p.cyl:return cq.Solid.makeCylinder(p.half[0]*1000,p.half[2]*2000,v(p.center[j]-p.half[2]*c),v(c))
    return cq.Workplane(cq.Plane(v(p.center[j]),v(a),v(c))).box(*(p.half*2000)).val()
def export(rows,k,j,name):
    import cadquery as cq
    items,P=parts(rows,k)
    asm=cq.Assembly(name='Onar07')
    for key,p in items.items():
        asm.add(shape(p,j),name=key,color=cq.Color(p.color))
    path='cad/'+name+'.step';asm.save(path)
    body=cq.importers.importStep(path).val()
    assert body.isValid() and len(body.Solids())==len(items)
    print(name,len(items))
if __name__=='__main__':
    suffix='9' if 'fast' in sys.argv else ''
    data=np.loadtxt('results/poses'+suffix+'.csv',delimiter=',',skiprows=1)
    with open('results/contacts'+suffix+'.csv','w') as f:
        w=csv.writer(f,lineterminator='\n');w.writerow(['carry','a','b','frames','worst','projection_mm','common_cm3'])
        for k in [0,1]:
            rows=data[data[:,0]==k]
            items,P=parts(rows,k)
            for hit in study(rows,k):
                _,a,b,_,j,_=hit
                if 'check' in sys.argv:vol=-1
                else:vol=shape(items[a],j).intersect(shape(items[b],j)).Volume()/1000
                w.writerow(hit+[round(vol,3)])
            if 'check' not in sys.argv:
                export(rows,k,np.argmax(rows[:,3+6+2]),['approach','return'][k]+suffix)
