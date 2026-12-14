from pathlib import Path
import numpy as np
def read(k):return np.loadtxt('results/'+k+'.csv',delimiter=',',skiprows=1)
for k in ['extended','loaded','folded']:
 assert len(Path('results/'+k+'_clash.csv').read_text().splitlines())==1
 assert len(Path('results/'+k+'_parts.csv').read_text().splitlines())==26
for k in ['balance','step','rise']:
 p=read(k+'_pump')
 x,y=read(k+'0'),read(k+'1')
 for z in [x,y]:
    assert z[:,3].min()>1.78 and z[:,3].max()<2.75 and z[:,6].max()<32
    assert np.allclose(-1.25*z[:,2],z[:,4]*z[:,5],atol=.0001)
 assert max(p[:,1])<2*.252*2000*.94 and max(p[:,2])<35 and max(p[:,3])<2100
 loss=(np.maximum(0,-x[:,10])+np.maximum(0,-y[:,10]))
 print(k,'negative work kJ',round(.05*loss.sum(),2),'peak kW',round(max(loss),2))
print('PASS')
