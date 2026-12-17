from find import *
from release import sweep
def floor(p):
 return min(p.world(np.array([x,y,z]))[1]-(h*abs(p.T[1,1])+l*abs(p.T[2,1]))/2 for _,_,x,y,z,w,h,l in boxes+extra)
def validate(v,n=241):
 rows=[];pa=[];pts=[]
 for deg in np.linspace(0,12,n):
    p=pose(deg);q=solve(p,*v)
    J=p.Js;K=q['K'][0];D=q['D'][0]
    assert q['ok'][0] and max(abs(norm(J-K)-[1.85,1.85,2.5,2.5]))<1e-7
    assert max(abs(norm(K-D)-[1.95,1.95,2.5,2.5]))<1e-7
    F=q['F'][0];B=q['B'][0];cg=q['cg'][0];C=q['C'][0];pivot=q['pivot']
    assert abs(F.sum()+B-W)<1e-6 and max(abs((F@C+B*pivot-W*cg)[[0,2]]))<1e-6
    pts.append(np.array([J,K,D]));pa.append(p.local(np.array([J,K,D])))
    rows.append([deg,*J[2:,1],*cg,B,*F,*q['usage'][0],floor(p)])
 pts=np.stack(pts);pa=np.stack(pa)
 g=np.full(n,10.)
 for j in range(4):
    for k in (0,1):
        g=np.minimum(g,sample(pa[:,k,j],pa[:,k+1,j],.14 if j<2 else .32,160))
 c=cross(dict(J=pts[:,0],K=pts[:,1],D=pts[:,2]))
 # Foot envelope oriented along road, top at ankle. Test against other links and equipment.
 fg=np.full(n,10.)
 for j in (2,3):
    Foot=pts[:,2,j]-[0,.25,0]
    for k in range(4):
        if k==j:continue
        for link in (0,1):
            for f in np.linspace(0,1,101):
                v=pts[:,link,k]*(1-f)+pts[:,link+1,k]*f
                fg=np.minimum(fg,norm(np.maximum(0,abs(v-Foot)-[.37,.25,1.55]))-(.14 if k<2 else .32)-.0125)
    # Along z separation from rear seat and body, which start aft of the feet.
    for i,deg in enumerate(np.linspace(0,12,n)):
        p=pose(deg)
        lower=min(p.world(np.array([x,y,z]))[2]-(h*abs(p.T[1,2])+l*abs(p.T[2,2]))/2 for _,_,x,y,z,w,h,l in boxes+extra)
        lower=min(lower,p.o[2]-.76-1.26*np.sin(np.radians(deg)))
        fg[i]=min(fg[i],lower-Foot[i,2]-1.55)
 margin=np.min(1.5-abs(pts[:,:,:,0])-np.array([.14,.14,.32,.32]),axis=(1,2))
 out=np.c_[rows,g,c,fg,margin];print('min',out.min(0).round(5),'max',out.max(0).round(5))
 save('path',out,'pitch,hipUpper,hipLower,cx,cy,cz,shoulderContact,upperHand,lowerHand,footUpper,footLower,arm1,arm2,hip1,hip2,elbow1,elbow2,knee1,knee2,ankle1,ankle2,bodyFloor,bodyGap,linksGap,footGap,roadGap')
 save('points',pts.reshape(n,-1),','.join(t+str(i)+s for t in ['base','middle','end'] for i in range(4) for s in 'xyz'))
 assert out[:,11:21].max()<1 and out[:,21:].min()>0
if __name__=='__main__':
 v=search();save('chosen',np.c_[v[0][0],np.r_[0,0,v[1][0]]],'x,y,z,phi,pressureOffset')
 validate(v);sweep(*v)
