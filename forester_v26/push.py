from frame import *
a=run(dx=.26,scale=6,details=True)
m=a['m'];R=a['x'][-1]-a['H'][-1]
ids=[13,14,15,16,22,23,24,25]
G=.00981;W=sum(m)*G/2
capS=32.2*.88*.32*pi*.11**2*250/1.25
capE=32.2*.88*.28*pi*.10**2*250/1.25
capA=32.2*.88*4.926/1.25
print(capS,capE,capA)
spans=np.arange(4.,6.001,.005)
grid=[]
with open('results/push.csv','w') as f:
 w=csv.writer(f);w.writerow('deg branch wrist_x elbow_x hand_kN shoulder_kNm elbow_kNm ankle_external_kNm utilization gap925_mm gap1290_mm hip_MPa knee_MPa ankle_MPa'.split())
 for row in list(csv.reader(open('results/seat.csv')))[1:]:
    if not row[3]:continue
    angle,H,_,offset,_,_,knee,d=map(float,row)
    th=radians(angle);proj=X*sin(th)-Z*cos(th)
    sx=-2.8*cos(th);sz=H+2.8*sin(th)
    if sz>.48+3.8:continue
    for sign in [-1,1]:
        dx=d-spans-sx;dz=.48-sz
        L=np.hypot(dx,dz);ok=(L<=3.8)&(L>=.1)
        Lmask=ok.copy();dx=dx[ok];L=L[ok]
        t=(L**2+1.85**2-1.95**2)/(2*L**2);h=sign*np.sqrt(np.maximum(0,1.85**2/L**2-t*t))
        ex=sx+t*dx-h*dz;ez=sz+t*dz+h*dx
        wx=sx+dx;ok=(ez>=.2)&(wx<d)
        if not ok.any():continue
        arm=540*(sx+ex)/2+260*ex+407*(ex+wx)/2+600*wx
        cg=d+offset+(2*arm-m[ids]@(R[ids]@proj))/m.sum()
        F=np.arange(0,154,.25)[:,None]
        Ts=abs(F*dx-G*(arm-1807*sx))
        Te=abs((F-G*(407/2+600))*(wx-ex))
        Ta=W*(cg-d)-F*(wx-d)
        usage=np.maximum.reduce([Ts/capS,Te/capE,abs(Ta)/capA,abs(Ta)/((W-F)*1.55)])
        usage[:,~ok]=np.inf
        if sign==-1:
            u=np.full(len(spans),np.inf);u[Lmask]=usage.min(0)
            grid.append(u)
        i,j=np.unravel_index(usage.argmin(),usage.shape)
        def gap(y):
            P=np.array([[sx,sz],[ex[j],ez[j]],[wx[j],.48]])
            line=np.vstack([np.linspace(u,v,151) for u,v in zip(P,P[1:])])
            x,z=line.T
            pts=np.c_[x*sin(th)+(z-H)*cos(th),x*0+y,-x*cos(th)+(z-H)*sin(th)]
            return 1000*min(dist(pts,b).min()-.2 for b in boxes)
        r2=d*d+(H-.5)**2+.13**2
        k=d/2+sqrt((6.25-r2/4)/r2)*(H-.5)
        def torque(x,mom):return -(W-F[i,0])*(d-x)-Ta[i,j]+G*mom
        beta=radians(knee+26)
        lever=.53*2.08*sin(beta)/sqrt(2.08**2+.53**2+2*2.08*.53*cos(beta))
        bore=pi*.24**2/4;rod=bore-pi*.13**2/4
        def pk(t):
            aa=bore if t>=0 else rod
            return (abs(t)*.001*1.25/.90/lever+.8*(bore+rod-aa))/aa
        pressures=[]
        for tool in [d+1.67,d+.44*(k-d)]:
            ph=abs(torque(0,900*k/2+600*(k+d)/2+980*d+250*tool))*1.25/(15.708*.88)+.8
            kn=pk(torque(k,600*(d-k)/2+980*(d-k)+250*(tool-k)))
            pa=abs(torque(d,250*max(0,tool-d)))*1.25/(4.926*.88)+.8
            pressures.append([ph,kn,pa])
        w.writerow([angle,sign,wx[j],ex[j],F[i,0],Ts[i,j],Te[i,j],Ta[i,j],usage[i,j],gap(.925),gap(1.29),*np.max(pressures,axis=0)])

grid=np.array(grid)
assert len(grid)==54
with open('results/span.csv','w') as f:
    w=csv.writer(f);w.writerow(['angle','min_span','max_span','n_pass'])
    for i,u in enumerate(grid):
        z=spans[u<=1]
        w.writerow([i,z.min(),z.max(),len(z)])
j=grid.max(0).argmin()
print('best fixed',spans[j],grid[:,j].max(),'passes',np.sum(grid[:,j]<=1))
