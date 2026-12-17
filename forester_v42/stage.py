from next42 import *
switch=68.05579421632282
def pose42(a,pitch=1):
 P=at(a)
 if a==switch or pitch!=1:
    if a==switch:
        c,s=np.cos(np.radians(a)),np.sin(np.radians(a))
        P.T=np.array([[c,-s,0],[s,c,0],[0,0,1]])@pose(1).T
        P.o[0]=1.2625+np.interp(a,corr[:,0],corr[:,4])-.6*c
        P.o[1]=-np.array([-2.045,.56,4.97])@P.T[:,1]
    else:
        pt=P.world(np.array([-2.045,.56,4.97]))
        P.T=np.array([[0.,-1,0],[1,0,0],[0,0,1]])@pose(pitch).T
        P.o=pt-np.array([-2.045,.56,4.97])@P.T
    P.Js=P.world(pose(1).local(pose(1).Js))
 b=np.interp(a,[32,45,55,59,61,63,65,68,72,80,90],[8,21,31,38,41.5,46,50,58,66,78,90])
 c,s=np.cos(np.radians(b)),np.sin(np.radians(b))
 P.L=np.array([[c,-s,0],[s,c,0],[0,0,1]])@pose(pitch).T
 P.axis=P.world(np.array([.6,0,0]))
 P.b=b;P.Js[2:]=np.array([[-.6,-.43,0],[-.6,.43,0]])@P.L+P.axis
 P.delta=(basekg[-5:-2]@(X[-3:]-.6))*(P.L[0]-P.T[0])
 return P
def calc(a,v,free=None,pitch=1,move=0,rail=False):
 P=pose42(a,pitch);J=P.Js;q=solve(P,v[None,:,:4].copy(),data[None,2:,4],np.array([22.11829231]))
 K=q['K'][0];D=q['D'][0]
 t=np.radians(np.interp(a,[45,60,90],[0,0,65]))
 D[0]=K[0]+1.95*(P.T[2]*np.cos(.28)+(P.T[0]*np.cos(t)+P.T[1]*np.sin(t))*np.sin(.28))
 if move:
    # Reflection of the grounded arm about the midline
    K[0]=J[0]+1.85*unit((1-move)*(K[0]-J[0])+move*(K[1]-J[1])*[-1,1,1])
    r=P.T[2]*np.cos(.28)+(P.T[0]*np.cos(t)+P.T[1]*np.sin(t))*np.sin(.28)
    D[0]=K[0]+1.95*unit((1-move)*r+move*(D[1]-K[1])*[-1,1,1]/1.95)
 good=[]
 for j in (1,2,3):
    old=P.T
    if j>1:P.T=P.L
    good.append(joints(P,j,D[j:j+1],v[j:j+1,3])[1][0]);P.T=old
 B=P.world(np.array([-2.045,.56,4.97] if a>switch or rail else [-1.87,1.042,3.95]))
 q['B42']=B
 x=lp(P,J,K,D,q,B,free=free)
 return x,good,q
if __name__=='__main__':
 v=p.copy();v[2,0]=-.85
 for a in (45,47,50,55,60,65,68,69,75,80,85,90):
    x,g,q=calc(a,v);print(a,x.round(1),np.array(g)*1,cross(q),[calc(a,v,j)[0][0].round(1) for j in (1,2,3)])
