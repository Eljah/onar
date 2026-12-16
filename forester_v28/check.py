from rails import *
from pack import boxes
from itertools import combinations
def dist(x,row):
 d=abs(x-np.array(row[2:5]))-np.array(row[5:])/2
 return norm(d.clip(0))+np.minimum(0,d.max(-1))
def gaps(p):
 H=p[0];e=np.linspace(0,1,121)[:,None];best=(100,'')
 for i,arm in enumerate(p[3]):
    for j,k in [(3,4),(4,7),(7,8)]:
        x=arm[j]-H+e*(arm[k]-arm[j])
        x=x@np.array([p[2],Y,p[1]]).T
        for row in boxes:best=min(best,(dist(x,row).min()-.2,row[0]+str(i)+'_'+str(j)))
 return best
if __name__=='__main__':
 for i,j in combinations(boxes,2):
    if np.all(abs(np.array(i[2:5])-j[2:5])<(np.array(i[5:])+j[5:])/2):print(i[0],j[0])
 for t in [0,34]:print(t,gaps(pose(t)))
