from verify import *
from balance import r0
def run():
 assert r0['use'].max()<1 and r0['F'][-1]==0 and r0['H'][-1]==5.05
 a=np.loadtxt('new.csv',delimiter=',',skiprows=1)
 valid=((a[:,0]>=11)&(a[:,0]<=31.5))|(a[:,0]>=43)
 assert np.all(abs(a[valid,1:7])<np.array([1.55,68.937,49.851,356.07,500,111.666]))
 assert a[:,7].max()<3.8 and min(a[:,8])>0 and min(a[:,9])>=-168.66
 assert min(a[:,11])>=1.61 and max(a[:,11])<=2.518 and max(a[valid,12])<33
 x=np.loadtxt('supports2.csv',delimiter=',',skiprows=1)
 assert np.all(x[4:,6]<1) and np.allclose(x[4:,7:10].sum(1),33186*.00981)
 assert np.allclose(x[4:,7]*x[4:,10]+x[4:,8]*x[4:,12]+x[4:,9]*x[4:,2],33186*.00981*(-.63143225)*np.sin(np.radians(x[4:,0])),atol=1e-4)
 assert np.allclose(x[4:,7]*x[4:,11]+x[4:,8]*x[4:,13]+x[4:,9]*x[4:,14],33186*.00981*x[4:,3],atol=1e-4)
 print('OK')
if __name__=='__main__':run()
