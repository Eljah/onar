from stand import *
def unload(s,sgn=1):
 r=state(70,[H0,D0,0,0],s);r['wz']=.48
 if r['L']>3.8:return None
 if sgn<0:
    ex=r['sx']+r['t']*r['dx']-r['b']*r['dz'];ez=r['sz']+r['t']*r['dz']+r['b']*r['dx']
    r=shape(70,H0,D0,degrees(atan2(ex-r['sx'],r['sz']-ez)),degrees(atan2(r['wx']-ex,ez-.48)))
    r['span']=s
 F,Q,U,R=np.eye(4);V=-F-U;X=-Q-R
 cons=[];lim=[]
 def c(row,b):cons.append(row);lim.append(b)
 def pair(row,b,bound):
    c(row,bound-b);c(-row,bound+b)
 cg,sz,wx,sx,ez,ex,arm,k,z,lever=[r[n] for n in 'cg sz wx sx ez ex arm k z lever'.split()]
 P=s*F+(D0+B0)*U;p=W*(cg-D0)
 for j in [1,-1]:
    c(j*Q-.35*F,0);c(j*R-.35*U,0);c(j*X-.35*V,.35*W);c(j*P-1.55*V,1.55*W-j*p)
 pair((wx-sx)*F+sz*Q,-G*(arm-1807*sx),68.937)
 pair((wx-ex)*F+ez*Q,-G*803.5*(wx-ex),49.851)
 for tool in [D0+1.67,D0+.44*(k-D0)]:
    pair(-P-.5*X,-p+G*250*max(0,tool-D0),111.666)
    pair(-D0*V-P-H0*X,-W*D0-p+G*(900*k/2+600*(k+D0)/2+980*D0+250*tool),356.07)
    tk=-(D0-k)*V-P-z*X
    ck=-W*(D0-k)-p+G*(600*(D0-k)/2+980*(D0-k)+250*(tool-k))
    for j,aa in [(1,r['bore']),(-1,r['rod'])]:
        c(j*tk,(33*aa-.8*(r['bore']+r['rod']-aa))*.9*lever*1000/1.25-j*ck)
 res=linprog(U,A_ub=cons,b_ub=lim,bounds=[(0,W),(None,None),(0,W),(None,None)])
 if res.success:return [s,sgn,*res.x,min(gap(r)[2:4])]
if __name__=='__main__':
 with open('release.csv','w') as f:
    w=csv.writer(f);w.writerow('span branch F Q halfSeatZ halfSeatX armGap'.split())
    for s in np.arange(1,5.151,.005):
        for j in [1,-1]:
            u=unload(s,j)
            if u:w.writerow(u)
 p=np.loadtxt('release.csv',delimiter=',',skiprows=1)
 for j in [1,-1]:
    q=p[(p[:,1]==j)&(p[:,4]<1e-6)]
    print(j,q[:1],q[-1:])
 print(unload(1.95),unload(1.95,-1))
