from size import *
# Replace the two old point masses of each leg by groups referenced to the moving pins.
groups=dict((n,float(m)) for n,m in list(csv.reader(open('results/loaded_parts.csv')))[1:])
def update(d,reserve):
 name,t,B,K,A,n,q,T,G=d;z=calc(d);P=z[:,14:17];R=z[:,17:];u=(R-P)/z[:,3,None];v=(A-K)/2.5
 x={'BasePin':P,'BaseGE120':P,'BaseEye':P,'RodPin':R,'RodGE120':R,'RodEye':R,'TopBridge':P+.192*(B-K)/2.5,'CalfBridge':K+.9175*v,'LowerBox':K+1.6875*v,'Tube':P+.768*u,'Cap':P+.14*u,'Piston':R-1.51*u,'Rod':R-.785*u}
 for pre in ['neg','pos']:
    x.update({pre+'Thigh':K+1.14*(B-K)/2.5,pre+'Shin':K+.42*v,pre+'KneePin':K,pre+'JointGE120':K,pre+'BaseFork':P+.06*(B-K)/2.5,pre+'RodFork':(K+.89*v+R)/2})
 new=[(groups[k],x[k]) for k in groups]+[(reserve,K),(-900,(B+K)/2),(-600,(K+A)/2)]
 m=np.array([p[0] for p in new]);a=np.array([p[1] for p in new]).transpose(1,0,2)
 f=(np.diff(np.pad(a,((1,1),(0,0),(0,0)),mode='edge'),n=2,axis=0)/dt**2+9.81*Z)*m[None,:,None]*.001
 return m.sum(),f[:,:,2].sum(1),(a[:,:,:2]*f[:,:,2:]-a[:,:,2:]*f[:,:,:2]).sum(1)
D=list(data())
with open('results/mass.csv','w') as f:
 out=csv.writer(f,lineterminator='\n')
 out.writerow('case,extra_per_leg_kg,total_kg,peak_foot_kPa'.split(','))
 for reserve in [0,100,200,300]:
    for i in range(0,6,2):
        name=D[i][0][:-1]
        a=np.loadtxt('input/'+name+'.csv',delimiter=',',skiprows=1)
        t=a[:,0]
        if name=='balance':V=a[:,3];cop=a[:,4:6];dx=a[:,6:8];right=a[:,-1]
        else:
            V=a[:,7]-2*a[:,8];right=t*0+.5 if name=='rise' else .3125*(1-r(t,0,1.75)+r(t,8.25,10))
            cop=a[:,3:5]*a[:,7:8];cop[:,0]-=2*a[:,8]*3.45;cop/=V[:,None]
            dx=np.c_[a[:,9],cop[:,1]-.56*(1-2*right)]
        m,v,b=update(D[i],reserve);m2,v2,b2=update(D[i+1],reserve)
        U=V+v+v2
        error=dx+(V[:,None]*cop+b+b2)/U[:,None]-cop
        press=U*np.maximum(right,1-right)/np.prod([3.10,1.07]-2*abs(error),axis=1)
        out.writerow([name,reserve,24534+m+m2,max(press)])
