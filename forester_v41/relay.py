from support41 import *
a0=15.890599597866768
def at(a):
 P=position(a)
 if a==a0:
    t=np.radians(a);c,s=np.cos(t),np.sin(t)
    orig=pose(1)
    P.T=np.array([[c,-s,0],[s,c,0],[0,0,1]])@orig.T
    P.o=orig.world(np.array([.6,0,0]))+[np.interp(a,corr[:,0],corr[:,4]),.20849102395543506,0]-P.T[0]*.6
    P.Js=P.world(orig.local(orig.Js))
 b=max(min(a,8),a-24)+max(0,a-55)*.4
 t=np.radians(b);c,s=np.cos(t),np.sin(t)
 P.L=np.array([[c,-s,0],[s,c,0],[0,0,1]])@pose(1).T
 P.axis=P.world(np.array([.6,0,0]))
 P.low=lambda v:(v-P.axis)@P.L.T+[.6,0,0]
 P.Js[2:]=np.array([[-.6,-.43,0],[-.6,.43,0]])@P.L+P.axis
 P.b=b
 P.delta=(basekg[-5:-2]@(X[-3:]-.6))*(P.L[0]-P.T[0])
 return P
def test(a,p,free=None,dual=False):
 P=at(a);J=P.Js
 q=solve(P,p[None,:,:4].copy(),data[None,2:,4],np.array([22.11829231]))
 K=q['K'][0];D=q['D'][0]
 B=P.world(np.array([-1.87,1.042,3.95]))
 good=[joints(P,j,D[j:j+1],p[j:j+1,3])[1][0] for j in (1,2,3)]
 old=P.T;P.T=P.L
 for j in [2,3]:good[j-1]=joints(P,j,D[j:j+1],p[j:j+1,3])[1][0]
 P.T=old
 x=lp(P,J,K,D,q,B,dual=dual,free=free)
 return x,good,q
if __name__=='__main__':
 p=data.copy();choice=choose(15.9);np.savetxt('goal.csv',choice[:,:4],delimiter=',',fmt='%.14g')
