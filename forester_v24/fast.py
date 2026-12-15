from roll import *
def run(v,w,grade,angle,N,eta=.846):
 a=walk23(v,w,grade=grade,pitch=angle,N=N,steps=22)
 m,z=lines(a,eff=eta)
 tr=99.
 if w:
    r=a['rot'];base=a['tmp'][4]-a['tmp'][0]
    tr=1.44-4.95*sin(radians(angle))-.605*cos(radians(angle))-.045
    for j in [0,1]:
        for P,Q in [(a['A'],a['K']),(a['K'],a['B'])]:
            pa=(P[:,j]-a['H'])@r-base;d=(Q[:,j]-P[:,j])@r
            f=np.clip(-dot(pa[:,:2],d[:,:2])/np.maximum(1e-10,dot(d[:,:2],d[:,:2])),0,1)
            tr=min(tr,min(norm((pa+d*f[:,None])[:,:2]))-.32-.09)
 return [v,w,grade,angle,N,eta,*m[:3],max(m[7:11]),max(m[11:15]),tr,gaps(a['tmp'])[0]]
if __name__=='__main__':
 with open('results/fast.csv','w') as f:
    wr=csv.writer(f);wr.writerow('v load grade pitch N eta mean peak margin fraction lps trunk_m arms_m'.split())
    for d,w in [(1,0),(-1,110)]:
        for g in [0,3,-3]:
            for v,ang,n,eff in [(1.35,8,100,.846),(1.35,8,100,.78),(1.52,8,100,.846),(1.52,11 if not w else 8.5,200,.846),(1.52,11 if not w else 8.5,100,.78)]:
                wr.writerow(run(d*v,w,g,ang,n,eff))
