from scan import *
from drive import save
import csv
def sat(delta,rot,h,k):
 # separating axes for torso box and drive box in torso coordinates
 axes=list(np.eye(3)[:,None,:]*np.ones((3,len(delta),3)))+list(rot.transpose(2,0,1))
 axes+=[np.cross(i,j) for i in axes[:3] for j in axes[3:]]
 def sep(n):
    L=np.linalg.norm(n,axis=1)
    return np.where(L<1e-7,-10,(abs(dot(n,delta))-abs(n)@h-abs(np.einsum('ni,nij->nj',n,rot))@k)/np.maximum(L,1e-9))
 return np.max([sep(n) for n in axes],axis=0)
def check():
 for key in ['rise','step','balance']:
    p=path(key)
    for d in read(key):
        name,t,B,K,A,n,q,M,G,D=d;i=int(name[-1]);s=2*i-1
        H=B-s*.43*Y;N=np.cross(Y,D)
        base=frame(N,np.tile(Y,(len(t),1)),D)
        axes=angles(d,'ZXY')[2]
        module=frame(axes[:,:,1],n,np.cross(axes[:,:,1],n))
        relative=base.transpose(0,2,1)@module
        center=np.einsum('ni,nij->nj',B+.365*n*s-H,base)
        gaps=[]
        for width in [.64,.56,.50,.46]:
            gaps.append(sat(center-[-.955,0,1.91],relative,[.595,width,1.49],[1.32,.125,.42]))
        S,E,W,C=np.array([[z[3][i][j] for j in (3,4,7,8)] for z in p]).transpose(1,0,2)
        arm=project(np.concatenate((line(S,E),line(E,W)),1),H,base)
        ga=boxgap(arm,[-1.55,-.46,.42],[-.36,.46,3.40],.20)
        stem=np.array([z[4] for z in p])
        top=stem+np.array([z[5] for z in p])*10.454
        gs=boxgap(project(line(stem,top,151),B+.365*n*s,module),[-1.32,-.125,-.42],[1.32,.125,.42],.09) if key=='balance' else np.zeros(len(t))
        gw=boxgap(project(line(W,C),B+.365*n*s,module),[-1.32,-.125,-.42],[1.32,.125,.42],.12)
        z=np.c_[t,*gaps,ga,gs,gw];print(name,z.min(0).round(4))
        save(name+'_sat',z,'t,half640,half560,half500,half460,armBody460,stemDrive,adapterDrive')
if __name__=='__main__':check()
