from rise import *
r=np.genfromtxt('results/rise.csv',names=True,delimiter=',')[0]
rows=[]
for t in np.linspace(-16,0,321):
 H,U,D,S,E,W,K,A=pose(t)
 m,p=masspoints(t)
 a=(masspoints(max(-16,t-.05))[1]+masspoints(min(0,t+.05))[1]-2*p)/.05**2
 w=m[:,None]*(a+9.81*Z)/1000
 V,T=w[:,2].sum()/2,w[:,0].sum()/2
 def moment(o,i,j):
    d=p[i:j]-o
    return (d[:,0]*w[i:j,2]-d[:,2]*w[i:j,0]).sum()
 Q=moment(0,0,len(p))/2
 u=smooth((t+4)/4)
 load=0
 R=u*r['hand'];b=(1-u)*(V-load);F=V-b-R
 cx=Q/(V-load);mx=Q-W[0]*R-b*cx;cop=mx/F if F>1e-7 else 0
 def leg(o,i):return abs(mx-F*o[0]+o[2]*T*F/(F+b)-moment(o,i,26))
 def arm(o,i):return abs(R*(W[0]-o[0])-moment(o,i,15))
 assert abs(cx+5.49)<1.35 and abs(cop)<1.55 and abs(T)<.45*(F+b)
 rows.append([t,b,R,F,cx,cop,b/(1.54*(1.35-abs(cx+5.49))),R/1.044,F/(2.14*(1.55-abs(cop))),arm(S,8),arm(E,11),leg(H+.43*Y,22),leg(K,23),leg(A,25)])
header='t,back,hand,foot,backX,COP,back_kPa,track_kPa,foot_kPa,shoulder,elbow,hip,knee,ankle'
np.savetxt('results/preload.csv',rows,delimiter=',',header=header,comments='',fmt='%.7f')
print(header,np.max(rows,axis=0))
