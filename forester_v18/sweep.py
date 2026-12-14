from model import *
# Each point of the section is crossed by the bar centreline during the outbound swing
x,y=np.meshgrid(np.arange(-90,91),np.arange(-90,91))
k=x*x+y*y<=90**2
p=np.c_[.39+x[k]/1000,.20+y[k]/1000]
d=np.linalg.norm(p,axis=1)
angles=np.degrees(np.arctan2(p[:,1],p[:,0]))
assert d.min()>.085 and d.max()<.65 and angles.min()>-90 and angles.max()<55
print(len(p),d.min(),d.max(),angles.min(),angles.max())
tt=np.arange(11,16.401,.001)
a=np.deg2rad(-90+90*r(tt,11,12)+55*r(tt,12,14)-145*r(tt,14.6,16.4))
v=np.gradient(a,tt)
along=.39*np.cos(a)+.20*np.sin(a)
cross=.20*np.cos(a)-.39*np.sin(a)
contact=(abs(cross)<=.145)&(along>0)&(tt<14)
print('contact times',tt[contact].min(),tt[contact].max(),'max normal speed',max(abs(v[contact]*along[contact])))
np.savetxt('results/saw.csv',np.c_[tt,np.degrees(a),v,along,cross,contact],header='t,deg,rad_s,along_m,cross_m,outbound_contact',comments='',delimiter=',',fmt='%.6f')
