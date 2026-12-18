from path49 import *
def balance():
 rows=[]
 for i,(p,h,r,(Q,v,c,g)) in enumerate(path()):
    cg=(Q.world(centre)*sum(basekg)*G+(np.repeat(w,2,axis=1)[:,:,None]*v).sum((0,1)))/W
    edge=max(v[2,2:,2])+1.55
    arm=max(v[2,:2,2])-edge
    rows.append([i,h,cg[2],edge,cg[2]-edge,max(0,W*(cg[2]-edge)/arm)])
 save('balance',rows,'index,pitch,cgZ,heelZ,outside,minHandsKN')
 print(rows[0],rows[-1])
if __name__=='__main__':balance()
