from check43 import *
def steps():
 Q,v,c,g=make(25)
 for j,h in [(2,3.05),(3,p[3,3])]:
    old=v[2,j].copy()
    for t in np.linspace(0,1,61):
        d=(1-t)*old+t*np.array([(-1 if j==2 else 1)*.91,.5,Q.o[2]-1.95])
        d[1]+=.075*np.sin(np.pi*t)
        k,ok,cap=joints(Q,j,d[None],np.array([h*(1-t)+np.pi*t]))
        v[2,j]=d;v[1,j]=k[0];c[j-2]=cap[0]
        yield Q,v.copy(),c.copy(),ok[0] and k[0,1]-d[1]>=2.5*np.cos(np.radians(51)),j,t
def run():
 pts=[];rows=[]
 for Q,v,c,g,j,t in steps():
    f=fit(v,c,mu=.25,free=j)
    pts.append(v);rows.append([j,t,g,*f])
 v=np.array(pts);l=Q.local(v)
 body=np.min([both(l[:,:,i:i+1],l[:,:,i:i+1],0,b,180)-.18 for i in (2,3) for b in (0,1)],0)
 cr=cross(dict(J=v[:,0],K=v[:,1],D=v[:,2]))
 fg=np.full(len(v),10.)
 for j in (2,3):
    foot=v[:,2,j]-[0,.25,0]
    for i in range(4):
        if i==j:continue
        for b in (0,1):
            for t in np.linspace(0,1,101):
                pt=v[:,b,i]*(1-t)+v[:,b+1,i]*t
                fg=np.minimum(fg,norm(np.maximum(0,abs(pt-foot)-[.37,.25,1.55]))-(.14 if i<2 else .32)-.0125)
    for name,m,x,y,z,w,h,L in boxes+extra:
        center=Q.world(np.array([x,y,z]))
        fg=np.minimum(fg,norm(np.maximum(0,abs(center-foot)-[.37+h/2,.25+w/2,1.55+L/2])))
    fg=np.minimum(fg,Q.o[1]-.53-v[:,2,j,1])
 out=np.c_[rows,body,cr,fg]
 print(out.min(0),out.max(0),np.argmin(out,0),fit(v[-1],c,mu=.25))
 save('steps',out,'movingLeg,t,valid,use,E1,E2,W1,W2,F1,F2,rail,friction,shear,bodyGap,linksGap,footGap')
 save('step_points',v.reshape(len(v),-1),','.join(f'{i}{j}{s}' for i in ('base','mid','end') for j in range(4) for s in 'xyz'))
 assert np.isfinite(out).all() and out[:,2].all() and out[:,3].max()<1 and out[:,13:].min()>0
if __name__=='__main__':run()
