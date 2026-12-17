from stage import *
P=pose42(90,0);r=cycle(.2)
z=P.o[2]+r['bx'][0]-r['arms'][0][1][0,0]
rows=[]
for x in np.arange(.55,1.351,.01):
 h=np.radians(np.arange(0,360,.5))
 d=np.tile([x,.48,z],(len(h),1));J=P.Js[1];k,g,_=joints(P,1,d,h)
 v=np.stack([np.tile(J,(len(h),1)),k,d],axis=1)[:,:,None,:]
 m=P.local(v);n=P.low(v)
 gapW=clearance(P.local(d),P.low(d))-.48
 if gapW[0]>0:
    for b in [0,1]:g&=both(m,n,0,b,80)>0
 g&=(gapW>0)&(x<1.020000001)
 rows.append([x,1.02-x,gapW[0],sum(g)])
save('interface',rows,'wristX,roadGap,bodyGap,validElbows')
print(z,max(rows,key=lambda x:x[-1]),rows[-1])
rows=[]
for x in [.8,.9,1.,1.02]:
 zgrid=np.arange(3.64,6.51,.01)
 d=np.c_[zgrid*0+x,zgrid*0+.48,zgrid]
 gapW=clearance(P.local(d),P.low(d))-.48
 for i in np.where(gapW>.01)[0]:
    h=np.radians(np.arange(0,360,2))
    D=np.tile(d[i],(len(h),1));k,g,_=joints(P,1,D,h)
    if not g.any():continue
    v=np.stack([np.tile(P.Js[1],(len(h),1)),k,D],axis=1)[:,:,None,:]
    for b in [0,1]:g&=both(P.local(v),P.low(v),0,b,80)>.01
    if g.any():
        rows.append([x,zgrid[i],zgrid[i]-z,gapW[i],h[g][0]])
        break
save('alternate',rows,'wristX,wristZ,shift,wristGap,phi')
