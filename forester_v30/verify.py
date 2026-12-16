from rise import *
def save(name,a,labels):
 np.savetxt(name+'.csv',a,delimiter=',',header=labels.replace(' ',','),comments='',fmt='%.8f')
rows,y=run(.05)
# Full trace stored every 0.5 s, extrema from full mesh
save('rise',y[::10],'s deg H d hand_x hand_z hand_N_kN hand_X_kN foot_X_kN foot_N_kN COP_m mu shoulder_kNm elbow_kNm hip_kNm knee_MPa ankle_kNm cyl_m use COM_x')
assert np.min(y[:,9])>0 and max(y[:,18])<1
assert np.all(y[y[:,0]>=78,6]==0)
def geometry(r):
 H,d,k,z,sx,sz,ex,ez,wx,wz,si,co=[r[k] for k in 'H d k z sx sz ex ez wx wz si co'.split()]
 assert abs(hypot(sx-ex,sz-ez)-1.85)<1e-8 and abs(hypot(wx-ex,wz-ez)-1.95)<1e-8
 assert abs(hypot(k,H-z)**2+.065**2-6.25)<1e-8
 assert abs(hypot(k-d,z-.5)**2+.065**2-6.25)<1e-8
 assert r['hip']>=-168.66 and r['hip']<=20.55 and -14<=r['ankle']<=51 and 1.61<=r['cyl']<=2.518 and wz>=.48-1e-9
 assert r['knee']+radians(13)<pi
 # lateral separation protects wheel against leg, foot and equipment boxes
 B=np.array([b[2:] for b in boxes+saddles])
 side=1.27-.11-max(.56+.535,.56+.32,max(B[:,1]+B[:,4]/2))
 seat=H+ax*co+az*si-radius
 # seat is round, not its bounding box
 floor=np.min([H+x*co+h*si-abs(co)*dx/2-abs(si)*dh/2 for name,m,x,l,h,dx,dl,dh in boxes+saddles if name!='seat'])
 # control sampling error along each capsule by half the sample spacing
 lower=min(np.array(gap(r))-np.array([2.5,2.5,1.85,1.95,3.1])/200)
 return [r['hip'],r['ankle'],hypot(wx-sx,wz-sz),seat,floor,lower,side]
g=np.array([geometry(r) for r in rows])
print('geometry',g.min(0),g.max(0))
assert g[:,3:].min()>-1e-8
save('geometry',np.c_[y[::10,0],g[::10]],'s hip_deg ankle_deg reach seat_z boxes_z capsule_lower lateral')
# Preload on the seat before lift-off, equal foot reactions
r=rows[0];U=W*(r['d']-r['cg'])/(r['d']+1.04)
print('seat kN',2*U,'foot kN',W-U)
assert 0<U<W
def summary(dt,rr):
 a=run(dt,rr)[1]
 return [dt,rr,*np.max(abs(a[:,[10,11,12,13,14,15,16,18]]),0),a[np.argmax(a[:,18]),0]]
z=[summary(.05,v) for v in (0,.01,.02,.03,.04,.05,.08)]+[summary(dt,.02) for dt in (.1,.025,.0125)]
save('limits',z,'dt resistance COP mu shoulder elbow hip knee_MPa ankle use critical_s')
print(z[-1])
# Affine dependence of signed shoulder torque on the opposing horizontal force
j=y[:,6]>0
crit=(68.937+y[j,12])/(y[j,6]*np.array([r['sz'] for r in rows])[j])+.02
print('shoulder threshold',crit.min(),y[j,0][crit.argmin()])
# Fixed support counterexample restricted to the initial seated geometry
for a in [90,95,100]:
 p=state(a,[H0,1.65,0,0],3.37)
 print('fixed',a,p['L'],p['ratios'][5])
# Static transition at 70 degrees. Seat and foot contacts remain fixed.
pre=[]
for u in np.linspace(0,1,101):
 f=90*u;q=-.02*f;seat=U*(1-u)
 p=state(70,[H0,1.65,f,q],3.37)
 V=W-f-seat
 P=W*(p['cg']-1.65)+3.37*f+2.69*seat
 assert V>0 and abs(P/V)<1.55 and abs(q)<=.35*V
 usage=max(abs(p['Ts'])/68.937,abs(p['Te'])/49.851,abs(P/V)/1.55)
 k,z=p['k'],p['z']
 for tool in [3.32,1.65+.44*(k-1.65)]:
    hip=-V*1.65-P+H0*q+G*(450*k+300*(k+1.65)+980*1.65+250*tool)
    knee=-V*(1.65-k)-P+z*q+G*(1280*(1.65-k)+250*(tool-k))
    ankle=-P+.5*q+G*250*max(0,tool-1.65)
    area=p['bore'] if knee>=0 else p['rod']
    press=(abs(knee)*.001*1.25/.9/p['lever']+.8*(p['bore']+p['rod']-area))/area
    usage=max(usage,abs(hip)/356.07,press/33,abs(ankle)/111.666)
 assert usage<1
 pre.append([u,2*seat,f,q,V,P/V,usage])
save('preload',pre,'fraction seat_total_kN hand_Z hand_X foot_Z COP use')
print('preload max',max(x[-1] for x in pre))
