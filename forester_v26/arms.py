from rise import *
def angle(d):return np.unwrap(np.arctan2(d[:,0],d[:,2]))
def angles(p,j):
 S,E,W=np.array([[o[3][j][k] for k in (3,4,7)] for o in p]).transpose(1,0,2)
 return np.unwrap(angle(E-S)-angle(np.array([o[1] for o in p]))),np.unwrap(angle(W-E)-angle(E-S))
def work():
 t=np.arange(0,73.001,.05);p=[pose(u) for u in t];parts=[masses(o) for o in p]
 m=np.array([m for m,v in parts[0]]);x=np.array([[v for m,v in part] for part in parts])
 f=m[None,:,None]*(np.diff(np.pad(x,((1,1),(0,0),(0,0)),mode='edge'),n=2,axis=0)/.05**2+Z*9.81)*.001
 for j in [0,1]:
    S,E,W,C=np.array([[o[3][j][k] for k in (3,4,7,8)] for o in p]).transpose(1,0,2)
    k=8+j*9
    share=np.where((t>=14)&(t<=63),np.where((t>18)&(t<30),1-j,.5),0)
    for force in [0,2,5,10]:
        def torque(O,offset):
            sl=slice(k+offset,k+9)
            base=np.cross(x[:,sl]-O[:,None],f[:,sl]).sum(1)+np.cross(C-O,share[:,None]*1.0791*Z)
            return norm(base)+np.where((j==1)&(t>=19)&(t<=29),norm(C-O)*force,0)
        yield j,t,force,*angles(p,j),torque(S,4),torque(E,6),norm(E-W)
if __name__=='__main__':
 for j,t,F,s,e,a,b,l in work():print(j,F,a.max(),b.max(),np.degrees([s.min(),s.max(),e.min(),e.max()]),l.max())
 for j in [0,1]:
    s,e=angles(run(dx=.26)[1],j);print('rise',np.degrees([s.min(),s.max(),e.min(),e.max()]))
if __name__=='__main__':
 import csv
 with open('results/arms.csv','w') as file:
    wr=csv.writer(file);wr.writerow('side extra_kN shoulder_kNm elbow_kNm shoulder_s elbow_s shoulder_MPa elbow_MPa shoulder_deg elbow_deg'.split())
    for j,t,F,s,e,a,b,l in work():
        wr.writerow([j,F,a.max(),b.max(),t[a.argmax()],t[b.argmax()],.8+1.25*a.max()/(.88*.32*pi*.11**2*250),.8+1.25*b.max()/(.88*.28*pi*.1**2*250),np.degrees(np.ptp(s)),np.degrees(np.ptp(e))])
