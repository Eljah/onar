from path49 import *
seq=list(path())
def test(mu):
 rows=[]
 for i,(p,h,r,s) in enumerate(seq):
    f=effort(s,p,mu)
    assert np.isfinite(f).all()
    rows.append([i,p,h,mu,max(solve49.ratios)])
    if i%40==0:print(i,rows[-1][-1],flush=True)
 save('low',rows,'index,phase,pitch,mu,maxUse')
 print(max(rows,key=lambda a:a[-1]))
if __name__=='__main__':test(.49)
