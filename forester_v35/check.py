from balance35 import *
def read(n):return np.loadtxt(n+'.csv',delimiter=',',skiprows=1)
def clear(m,P,Q,R):
 t=m['t'];s=np.sin(t);c=np.cos(t)
 def convert(p):
    dx,y,dz=p.T;dx=dx-m['x'];y=y-m['h']
    return np.c_[.6+dx*s+y*c,dx*c-y*s,dz]
 p=convert(P);q=convert(Q);length=np.linalg.norm(p-q,axis=1)
 out=np.full(len(p),np.inf);tags=np.zeros(len(p),int)
 pts=p[:,None,:]+np.linspace(0,1,101)[None,:,None]*(q-p)[:,None,:]
 group=boxes[:-1]+newpads
 for i,(name,_,x,y,z,w,d,h) in enumerate(group):
    a=np.linalg.norm(np.maximum(0,abs(pts-[x,y,z])-np.array([w,d,h])/2),axis=2).min(1)-R
    tags[a<out]=i;out=np.minimum(out,a)
 print('hits',sum(out<0),min(out),group[tags[out.argmin()]][0],'margin',sum(out>=length/200))
 return out
if __name__=='__main__':
 m=motion();a=read('pads45');assert np.isfinite(a).all()
 gaps=[]
 for j,(tag,R,Z) in enumerate([('e',.14,2.8),('k',.32,0)]):
    v=m[tag];P=np.c_[v[0],v[3]+R,np.full(len(a),Z)]
    Q=np.c_[a[:,7+2*j],np.full(len(a),R),a[:,8+2*j]]
    assert np.max(abs(np.linalg.norm(Q-P,axis=1)-[1.85,2.5][j]))<1e-6
    gaps.append(clear(m,P,Q,R))
    print('jump',max(np.linalg.norm(np.diff(Q,axis=0),axis=1)))
 save('gaps',np.c_[a[:,:2],*gaps],'chest,pelvis,arm,thigh')
 print('both',sum(np.min(gaps,axis=0)>=0))
 for _,_,x,y,z,w,d,h in newpads:
    print(min((np.linalg.norm(np.maximum(0,np.abs([x-X,y-Y,z-Z])-np.array([w+W,d+D,h+H])/2)),name) for name,_,X,Y,Z,W,D,H in boxes))
