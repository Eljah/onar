from limbs import *
import cycle as c
def baseline(dt=.1):
 c.core[-1:-1]=[(100,-1.804,1.825),(400,.60,1.8)]
 try:return c.cycle(dt)
 finally:del c.core[-3:-1]
def arms(r,hands):
 S=r['S'];J=r['J'].copy()
 J[:,0]=hands;J[:,1]=.48
 V=J-S;d=norm(V)
 a=(d*d+1.85**2-1.95**2)/(2*d*d)
 E=S+a[:,None]*V+np.sqrt(np.maximum(0,1.85**2/d**2-a*a))[:,None]*V[:,::-1]*[1,-1]
 return S,E,J,d
def test(r,i,x,seat=0):
 S,E,J,d=arms(r,x)
 if not .101<d[i]<3.799 or E[i,1]<.2:return 99
 G=.00981
 # 2D moments of previous and new arm mass per side
 def mass(E,J):return G*(540*(S[i,0]+E[i,0])/2+260*E[i,0]+407*(E[i,0]+J[i,0])/2+600*J[i,0])
 total=r['total'][i]+2*(mass(E,J)-mass(*r['arms'][0]))
 Z=r['fz'][i]/2;H=r['fx'][i]/2
 # unknowns F,Q,load factor. No active seat reaction
 F,Q=np.eye(3)[:2];one=np.array([0.,0.,1.])
 P=(total-seat*r['seat'][i,0])/2*one-x*F
 V=(Z-seat/2)*one-F;X=H*one-Q
 s,e=S[i],E[i]
 Ts=(x-s[0])*F+s[1]*Q-(mass(E,J)-G*1807*s[0])*one
 Te=(x-e[0])*(F-G*803.5*one)+e[1]*Q
 limits=[(Ts,68.937),(Te,49.851)]
 B=r['B'];K,A,L=r['legs'][0];n=r['n']
 for j in [n,n+8]:
    for O,sl,cap in [(B,slice(j,j+4),356.07),(K,slice(j+1,j+4),L[i]*(33*np.pi*(.24**2-.13**2)/4-.8*np.pi*.24**2/4)*1000*.9/1.25),(A,slice(j+2,j+3+(j==n)),111.666)]:
        limits.append((-P+O[i,0]*V-O[i,1]*X+r['moment'](O,sl)[i]*one,cap))
 C=[Q-.35*F,-Q-.35*F,X-.35*V,-X-.35*V,P-1.55*V,-P-1.55*V]
 # Minimax over straight constraints in F,Q.
 U=np.array(C+[a*s for a,b in limits for s in [1,-1]])
 b=np.array([0]*len(C)+[b for a,b in limits for _ in range(2)])
 ans=linprog([0,0,1],np.c_[U[:,:2],-b],-U[:,2],bounds=[(0,None),(None,None),(0,None)])
 return ans.fun if ans.success else 99
if __name__=='__main__':
 r=baseline(.5)
 for sec in [0,10,20,30,40]:
    i=np.argmin(abs(r['t']-sec));print(sec,[(round(x,2),round(test(r,i,x),2)) for x in np.arange(-4.0,-.2,.25)])
