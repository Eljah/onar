from load45 import *
Q0,vstart,c0,_=route(180)
pivot=np.array([-2.045,-.56,.39])
def turn(h,r=6.5,x0=-1.347,x1=1.35,point=pivot,base=Q0):
 Q=copy(Q0);a,b=np.radians([h,r]);C,S=np.cos(a),np.sin(a);c,s=np.cos(b),np.sin(b)
 Q.T=np.array([[c,-s,0],[s,c,0],[0,0,1]])@np.array([[0,C,-S],[1.,0,0],[0,S,C]])
 Q.o=base.world(point)-point@Q.T
 Q.local=lambda v:(v-Q.o)@Q.T.T
 Q.Js=Q.world(Q0.local(vstart[0]))
 v=vstart.copy();v[0]=Q.Js;ok=True
 for i,x in enumerate([x0,x1]):
    U=v[0,i];D=v[2,i];u=D[1:]-U[1:];d=norm(u)
    l=1.85**2-(x-U[0])**2;m=1.95**2-(x-D[0])**2
    t=(l-m+d*d)/(2*d)
    v[1,i]=np.r_[x,U[1:]+(u*t+np.array([-u[1],u[0]])*np.sqrt(max(0,l-t*t)))/d]
    ok&=l>=t*t
 caps=[]
 for j in (2,3):
    k,g,cap=joints(Q,j,v[2,j:j+1],np.array([np.pi]))
    v[1,j]=k[0];caps.append(cap[0]);ok&=g[0]
 return Q,v,caps,ok
if __name__=='__main__':
 s=[turn(h) for h in np.arange(5,21)]
 print(np.c_[check(s,240),[v[1,0,1]-.14 for Q,v,c,g in s],[solve45(Q,v,c,'rail',.25,6,30)[0] for Q,v,c,g in s],[g for Q,v,c,g in s]].round(3))
