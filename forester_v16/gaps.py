from loads import *
import itertools
def scan(t,p):
 def box(U,V,y,width,height,pad=0):
    x=V-U;x[:,1]=0
    l=np.linalg.norm(x,axis=1);x/=l[:,None]
    c=(V+U)*.5;c[:,1]=y
    return (c,np.stack([x*(l*.5+pad)[:,None],np.cross(Y,x)*height/2,np.tile(Y*width/2,(len(t),1))],1))
 def fix(c,y,w,h,length):return box(c-length/2*X,c+length/2*X,y,w,h)
 S,E,P,Q,W,C=p.transpose(1,0,2)
 B=dict(upper=box(S,E,.94,.18,.36),base=box(E,P,1.37,.2,.48),middle=box(P,Q,1.15,.2,.48),end=box(Q,W,.93,.18,.28),elbow=fix(E,1.155,.59,.38,.38),pivot=fix(P,1.26,.42,.38,.38),distal=fix(Q,1.04,.42,.38,.38),head=fix(S+1.375*Z,0,1.20,1.55,1.21),body=fix(S-.9*Z-.1*X,0,1.58,3.3,1.7),tool=fix(W+.16*X,.52,.98,.34,.54))
 out={}
 for k,v in itertools.combinations(B,2):
    if k+'-'+v in 'upper-elbow base-elbow base-pivot middle-pivot middle-distal end-distal end-tool head-body'.split():continue
    c,u=B[k];d,w=B[v]
    axes=np.concatenate((u,w),axis=1);axes/=np.linalg.norm(axes,axis=2)[:,:,None]
    r=lambda z:abs(axes@z.transpose(0,2,1)).sum(2)
    gap=(abs((axes@(d-c)[:,:,None])[:,:,0])-r(u)-r(w)).max(1)
    out[k+'-'+v]=gap
 return out
if __name__=='__main__':
 for side in [-1,1]:
    t,p,q,o,m,b=calc(side=side)
    print(side,1.5*m.max(0),np.round(1.5*b.max(0),2))
    for pair,d in scan(t,p).items():
        if d.min()<.01:print(pair,d.min().round(3),t[d.argmin()])
