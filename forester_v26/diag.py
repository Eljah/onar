from frame import *
from scipy.spatial.distance import cdist
def size(b):
 p=np.vstack([corners(z)[:,:2] for z in b]);d=cdist(p,p);i,j=np.unravel_index(d.argmax(),d.shape)
 return d.max(),b[i//8][0],b[j//8][0],p[i],p[j]
head=('head',0,0,0,4.175,1.21,1.16,1.55)
def collisions():
 for i,j in combinations(boxes+[head],2):
    if np.all(abs(np.array(i[2:5])-j[2:5])<(np.array(i[5:])+j[5:])/2-1e-6):print(i[0],j[0])
def leg(p):
 H,D,N=p[:3];u=np.linspace(0,1,101)[:,None]
 B,K,A=p[3][0][:3]
 x=(B-H+u*(K-B))@np.array([N,Y,D]).T
 return min((float(dist(x,b).min()-.32),b[0]) for b in boxes)
if __name__=='__main__':
 collisions();print(size(boxes+[head]))
 a,p,m=run(dx=.26,scale=6);print('rise',min(gaps(o) for o in p[::10]),min(leg(o) for o in p[::5]))
 for t in [0,10,15,22,34,44,50,60,70]:
    print(t,gaps(pose(t)),leg(pose(t)))
