from clearance import *
o=np.loadtxt('results/offset.csv',delimiter=',')
data=[]
for j,v in enumerate(o):
 t=j*.05
 H,D,N,arms,T,U,F,roll,g,rel,frac,saw=pose(t,v)
 l=H[1]+1.47
 rt=min(H[1]-1.17,saw[1]-.32)
 dist=np.linalg.norm(np.cross(U,H+4.15*D-T))
 a=arms[1]
 data.append([t,l,rt,dist,a[5][2],a[6][2],H[1],T[0],T[1],T[2]])
a=np.array(data)
for i in range(1,7):print(i,a[a[:,i].argmin(),[0,i]],a[a[:,i].argmax(),[0,i]])
