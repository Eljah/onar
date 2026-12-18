from check50 import *
def stand(y,z,h,phi=10,psi=-10):
 Q,v=candidate(h-angle,phi,psi)
 delta=np.array([0,y-y0,z-z0])
 Q.o=Q.o+delta;v[:,:2]+=delta
 Q.Js=v[0].copy();Q.Js[2:]+=delta
 v[0]=Q.Js
 L=copy(A);L.Js=Q.Js
 caps=[]
 for i in [2,3]:
    k,g,c=joints(L,i,v[2,i:i+1],np.array([np.pi]))
    v[1,i]=k[0];caps.append(c[0])
 return Q,v,caps,g[0]
if __name__=='__main__':
 for y in [y0,1.5,2,2.5,3,3.5,4,4.5,4.9,5.1]:
    z=z0-(y-y0)*.45;h=118.92-(y-y0)*7
    Q,v,c,g=stand(y,z,h);C[:]=c
    print(y,round(z,2),g,v[1,2].round(2),round(c[0],1),moments(Q,v).round(2))
