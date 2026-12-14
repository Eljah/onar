from hip import *
def path(name):
 a=np.loadtxt('results/'+name+'.csv',delimiter=',',skiprows=1)
 if name=='balance':return [pose(j*.05,v) for j,v in enumerate(np.loadtxt('results/offset.csv',delimiter=','))]
 return [state(b[0],name=='rise',b[1:3]) for b in a]
def project(points,origin,frame):
 return np.einsum('nmi,nij->nmj',points-origin[:,None,:],frame)
def line(A,B,m=51):
 return A[:,None,:]+(B-A)[:,None,:]*np.linspace(0,1,m)[None,:,None]
def boxgap(pt,lo,hi,rad):
 outside=np.maximum(np.array(lo)-pt,pt-np.array(hi))
 return (np.linalg.norm(np.maximum(outside,0),axis=2)+np.minimum(outside.max(2),0)).min(1)-rad
def scan(d,p,side=.365):
 name,t,B,K,A,n,q,M,G,D=d;i=int(name[-1]);s=2*i-1
 H=B-s*.43*Y
 N=np.cross(Y,D);body=frame(N,np.tile(Y,(len(t),1)),D)
 z=(B-K)/2.5;f=frame(np.cross(n,z),n,z)
 th=project(line(B,K),H,body)
 old=boxgap(th,[-.9,-.775,.4],[.50,.775,3.4],.32)
 new=boxgap(th,[-1.55,-.46,.42],[-.36,.46,3.4],.32)
 S,E,W=np.array([[x[3][i][j] for j in (3,4,7)] for x in p]).transpose(1,0,2)
 arms=np.concatenate((line(S,E),line(E,W)),1)
 angle,T,axes=angles(d,'ZXY')
 housing=frame(axes[:,:,1],n,np.cross(axes[:,:,1],n))
 pts=project(arms,B+side*s*n,housing)
 gaps=[boxgap(pts,[-1.32,-.125,-.42],[1.32,.125,.42],.20)]
 for sign in [-1,1]:
    c=sign*.286
    gaps.append(boxgap(pts,[-1.32,-.125,c-.125],[1.32,.125,c+.125],.20))
 y0=B[:,1]+side*s*n[:,1]
 road=1.5-abs(y0-(.378 if name.startswith('step') else 0))-abs(housing[:,1,:])@[1.32,.125,.42]
 return np.c_[t,old,new,*gaps,road]
if __name__=='__main__':
 for name in ['rise','step','balance']:
    p=path(name)
    for d in read(name):
        a=scan(d,p);print(d[0],a.min(0).round(3),a[a[:,3].argmin(),0]);np.savetxt('results/'+d[0]+'_gap.csv',a,delimiter=',',fmt='%.5f',header='t,old,new,arm_box,arm1,arm2,road',comments='')
