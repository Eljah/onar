from pivot52 import *
def scan():
 rows=[]
 for b in [50,53,55,57,59,60,62,65]:
    y=seatheight(b);z=loc(y)
    for rel in [44,55,60,61,64]:
        s=swivel(lean(1,y,z,b+rel-angle),b)
        Q,L,v,d,c,g=s
        cg=(G*((M*centre-350*seatLocal)@Q.T+350*seatLocal@L.T)+G*M*Q.o+(v*wt[:,:,None]).sum((0,1)))/W
        ankle=abs(cg[2]-F[2])*W/2
        rows.append([b,rel,y,z,ankle,min(gaps52(s)),int(g)])
 save('limits',rows,'pelvis,bend,yHip,zHip,ankle,clearance,legIK')
 print([x[:5] for x in rows if x[-1] and x[4]<111.666 and x[5]>0])
if __name__=='__main__':scan()
