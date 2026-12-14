import tempfile,shutil,subprocess,sys,csv
from pathlib import Path
import numpy as np
def sample(pair):
 approach,period,back=pair
 with tempfile.TemporaryDirectory() as root:
    root=Path(root)
    for path in Path('.').glob('*.py'):shutil.copy(path,root)
    (root/'results').mkdir()
    for name in ['rise','step']:shutil.copy('results/'+name+'.csv',root/'results')
    src=(root/'model.py').read_text().replace('u=t/.88-j','u=t/('+str(approach)+' if d>0 else '+str(period)+')-j')
    (root/'model.py').write_text(src.replace('back=r(t,65,73)','back=r(t,65,'+str(65+back)+')'))
    bfile=root/'balance.py';bfile.write_text(bfile.read_text().replace('73.001',str(65+back+.001)))
    for mod in ['balance','size','drive']:
        subprocess.run([sys.executable,mod+'.py'],cwd=root,check=True,stdout=subprocess.DEVNULL)
    def read(name):return np.loadtxt(root/'results'/(name+'.csv'),delimiter=',',skiprows=1)
    a=read('balance_legs');b=read('balance')
    k=(b[:,0]>=31)&(b[:,0]<=41)
    return [approach,period,back,3.85/(8*period),a[:,1].max(),a[:,3].max(),a[:,2].max(),b[k,8].max(),max(read('balance'+s+'_hip')[:,6].__abs__().max() for s in ['0','1']),max(abs(read('balance'+s)[:,2]).max() for s in ['0','1'])]
if __name__=='__main__':
 from multiprocessing import Pool
 with Pool(3) as pool:rows=pool.map(sample,[(.88,.88,8),(.88,.96,8),(.96,.96,8),(.96,.96,9),(.98,1.,9),(1.04,1.04,10)])
 np.savetxt('results/speed.csv',rows,header='approach_s,period_s,back_s,speed_mps,Q_peak_lpm,P_peak_kW,p_peak_MPa,foot_kPa,hip_kNm,knee_kNm',delimiter=',',comments='',fmt='%.6f')
 print(rows)
