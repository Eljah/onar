from profile45 import *
h0=entry(.39,0,27.5)[0]
Q=state(0,h0,27.5,1.347)[0]
def margin(h):
 u=turn(h,0,-1.347,1.347,pivot,Q)[0]
 n,m,x,y,z,w,H,l=boxes[-1]
 return u.world(np.array([x,y,z]))[1]-np.array([w,H,l])@abs(u.T[:,1])/2-.5
hmax=brentq(lambda h:margin(h)-.01,3,9)
seq=[state(0,h0*t,25+2.5*t,1.347) for t in np.linspace(0,1,31)]+[turn(h,0,-1.347,1.347,pivot,Q) for h in np.linspace(h0,hmax,51)]
assert abs(seq[0][1]-v0).max()<1e-7
gaps=check(seq,200);rows=[]
for i,(q,v,c,g) in enumerate(seq):
 h=np.degrees(np.arcsin(q.T[2,1]))
 vals=[]
 for limit in [49.851,65]:
    f=solve45(q,v,c,'lift' if i<31 else 'rail',.25,-1 if i<31 else 6,30,point=pivot,pair=True,elbow=limit)
    vals.append(f[0])
 assert g
 rows.append([h,v[1,0,1]-.14,*vals,*gaps[i,1:]])
save('stock',rows,'pitch,elbowGap,useStandard,use65,floor,wall,edge,wrist,body')
print(hmax, np.max(rows,0),np.min(rows,0))
