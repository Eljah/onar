from audit import *
# Variables: vertical F and horizontal Q on remaining palm, then V,Q,P (first moment) per foot
def test(r,side,edge):
 dx,sz,arm,sx,wx,ex,ez,d,cg,span,H,k,z,knee,cyl=[r[n] for n in 'dx sz arm sx wx ex ez d cg span H k z knee cyl'.split()]
 f,q,u,i,p,v,j,t=np.eye(8)
 A=[];B=[]
 def le(x,y):A.append(x);B.append(y)
 def pair(x,c,lim):le(x,lim-c);le(-x,lim+c)
 pair(dx*f+sz*q,-G*(arm-1807*sx),68.937)
 pair((wx-ex)*f+ez*q,-G*803.5*(wx-ex),49.851)
 le(q-.35*f,0);le(-q-.35*f,0)
 for s in [1,-1]:
    le(s*(side*1.27*f+.56*(v-u))-(.535-edge)*(u+v),s*G*250*(-.525+.5314))
 lever=.53*2.08*sin(knee+radians(26))/cyl
 bore=pi*.24**2/4;rod=bore-pi*.13**2/4
 for V,Q,P,tool in [(u,i,p,d+1.67),(v,j,t,d+.44*(k-d))]:
    for sign in [-1,1]:
        le(sign*Q-.35*V,0);le(sign*P-1.55*V,0)
    pair(-P-.5*Q,G*250*max(0,tool-d),111.666)
    pair(-d*V-P-H*Q,G*(900*k/2+600*(k+d)/2+980*d+250*tool),356.07)
    Tk=-(d-k)*V-P-z*Q
    C=G*(600*(d-k)/2+980*(d-k)+250*(tool-k))
    for sign,aa in [(1,bore),(-1,rod)]:
        le(sign*Tk,(33*aa-.8*(bore+rod-aa))*.90*lever*1000/1.25-sign*C)
 res=linprog(f,A_ub=A,b_ub=B,A_eq=[f+u+v,q+i+j,p+t-span*f],b_eq=[2*W,0,2*W*(cg-d)],bounds=[(0,None),(None,None)]+[(0,None),(None,None),(None,None)]*2)
 return res.x[0] if res.success else np.nan
if __name__=='__main__':
 with open('transfer.csv','w') as f:
    wr=csv.writer(f);wr.writerow(['angle','left_0','right_0','left_50mm','right_50mm'])
    for row in np.loadtxt('track.csv',skiprows=1,delimiter=','):
        r=state(row[0],row[1:5],5.15)
        wr.writerow([row[0]]+[test(r,s,e) for e in [0,.05] for s in [-1,1]])
 for col in np.loadtxt('transfer.csv',skiprows=1,delimiter=',').T[1:]:
    l=np.where(np.isfinite(col))[0];print(len(l),l[:2],l[-2:])
