from loads import *
def save(name,data,cols):
 np.savetxt(name+'.csv',data,delimiter=',',fmt='%.7f',header=cols,comments='')
def audit(m):
 t=m['t'];H=m['H'];D=m['D'];N=m['N'];T=m['tree'];U=m['U'];local=m['local']
 data=loads(m)
 reach=[];gaps=[];hinges=[];force=[]
 for j,(S,E,W,C) in enumerate(m['arms']):
    B,K,A=m['legs'][j]
    theta=np.arccos(norm(B-A)**2/12.5-1)
    cyl=np.sqrt(2.08**2+.53**2+2*2.08*.53*np.cos(theta+np.radians(13)))
    lever=2.08*.53*np.sin(theta+np.radians(13))/cyl
    hip=np.degrees(np.arctan2(((B-K)*N).sum(1),((B-K)*D).sum(1)))
    ankle=np.degrees(np.arctan2((K-A)[:,0],(K-A)[:,2]))
    bore=pi*.24**2/4;rod=bore-pi*.13**2/4
    pk=(data[:,5]*.001*1.25/.9/lever+.8*bore)/rod
    hinges.append(np.c_[hip,ankle,cyl,pk])
    reach.append(norm(S-W))
    assert max(abs(norm(E-W)-1.95))<1e-7 and max(abs(norm(S-E)-1.85))<1e-7
    for P,Q,R in [(S,E,.14),(E,W,.14),(W,C,.11),(B,K,.32),(K,A,.32)]:
        g=np.minimum.reduce([gap(m,local(P+f*(Q-P)),j).min(0) for f in np.linspace(0,1,161)])-R
        gaps.append(g-norm(P-Q)/320)
    if j==1:
        q=(t>=19)&(t<=29)
        force.append(np.minimum((68.937-data[:,2])/norm(C-S),(49.851-data[:,3])/norm(C-E))[q].min())
    hold=(t>=11)&(t<=63)
    assert max(norm(np.cross(C-T,U))[hold])<1e-7
    assert np.ptp(norm(W-C))<1e-7
 g=np.min(gaps,0)
 # actual nominal cutting sweep and highest bottom contact
 xx,yy=np.mgrid[-90:91,-90:91]*.001
 nodes=np.c_[xx.ravel(),yy.ravel()];nodes=nodes[norm(nodes)<=.0900001]
 rem=np.ones(len(nodes),bool)
 for i in np.where((t>=12)&(t<=14))[0]:
    P,V0=bar(t[i],m['legs'][0][2][i])
    u=nodes+T[i,:2]-P[:2]
    rem&=norm(u-np.clip(u@V0[:2],0,.65)[:,None]*V0[:2])>.055
 # Separate upper head, equipment boxes and ground clearance
 from scipy.spatial import cKDTree
 tip=T+U*length
 bottom=np.minimum(T[:,2]-.09*np.abs(U[:,0]),tip[:,2]-.03*np.abs(U[:,0]))
 mask=(t>=43)&(t<=63)
 head=np.minimum.reduce([norm(np.maximum(0,abs(local(T+u*U)-[0,0,4.175])-[.605,.58,.775]))-rad(u) for u in np.linspace(0,length,301)])
 # stationary intervals only
 valid=((t>=11)&(t<=31.5))|(t>=43)
 h=np.array(hinges)
 output=np.c_[data,np.max(reach,0),g,h[0],bottom,head]
 assert rem.sum()==0 and bottom[mask].min()>-1e-5
 print('missed',rem.sum(),len(rem),'clearance',min(g),'reserve kN',force,'head',head.min(),'ground',bottom[mask].min())
 print('max',output[valid].max(0).round(4),'min',output[valid].min(0).round(4))
 return output
if __name__=='__main__':
 for label,params in [('old',dict(park=0)),('new',dict(offset=-.35,lean=.10,twist=.42))]:
    m=work(.025,**params);a=audit(m)
    save(label,a[::4],'sec,COP,shoulder,elbow,hip,knee,ankle,reach,drive_gap,hip_deg,ankle_deg,cylinder,knee_MPa,wood_bottom,head_gap')
