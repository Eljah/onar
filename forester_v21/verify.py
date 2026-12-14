from gearing import *
import csv
from pathlib import Path
def read(n):return np.loadtxt('results/'+n+'.csv',delimiter=',',skiprows=1)
G=[];K=[]
for name in ['step','rise','balance']:
 a=read(name+'_legs')
 for rpm in [1800,2000]:
    supply=2*2*.252*rpm*.94
    power=2*2100*rpm*pi/30*.90*.94/1000
    lim=np.minimum(supply,60*power/a[:,2])
    deficit=np.maximum(0,a[:,1]-lim)
    print(name,rpm,'Q,P,shaft Nm each,shortfall lpm/L',a[:,1].max(),a[:,3].max(),max(a[:,3])*1000/(rpm*pi/30*.9*.94*2),deficit.max(),deficit.sum()*.05/60)
 for s in ['0','1']:
    m=name+s
    x=read(m+'_hip');G.append(x)
    K.append(read(m))
    assert (read(m+'_gap')[:,2:]>0).all()
    assert (read(m+'_sat')[:,[4,5,7]]>0).all()
    if name=='balance':assert min(read(m+'_sat')[:,6])>0
for name in ['carry','brace','stepPose']:
 assert len(Path('results/'+name+'_clash.csv').read_text().splitlines())==1
 assert len(Path('results/'+name+'_mass.csv').read_text().splitlines())==40
z=np.vstack(G)
print('min',z.min(0).round(3),'max',z.max(0).round(3))
assert z[:,22].min()>1.58 and z[:,22].max()<2.55
assert z[:,23].max()<32 and z[:,13:16].max()<32
F=z[:,19].max()*1000
print('tooth',F,'Lewis',F/(136*25*.322),'shaft',16*abs(z[:,6]).max()*1.25*1e6/(pi*220**3))
# Polygon profile test. Compare upper envelope of the gear with both rack flanks.
def profile(q,s):
 g=np.array(gear(q))*[1,s];a,b=g,np.roll(g,-1,axis=0)
 k=np.maximum(a[:,1],b[:,1])>=224
 xy=(a[k,None,:]+(b-a)[k,None,:]*np.linspace(0,1,41)[None,:,None]).reshape(-1,2)
 x,z=xy.T
 d=abs(((x-250*q*s)%pitch)-pitch/2)
 floor=np.clip(250+(d-pitch/4+.65)/tan(alpha),225,281.25)
 return (floor-z).min()
p=np.array([[q,profile(q,1),profile(q,-1)] for q in np.linspace(z[:,12].min()/0.25,z[:,12].max()/0.25,801)])
np.savetxt('results/mesh.csv',p,delimiter=',',header='rad,top_dz_mm,bottom_dz_mm',comments='',fmt='%.5f')
print('mesh',p.min(0));assert p[:,1:].min()>0
