from move49 import *
def test(z):
 vstart[2,2:,2]=-2.91
 vstart[2,0,2]=z
 s=pose49(70,1.22);Q,v,c,g=s
 print(z,g,check([s],100)[0,4:].round(3),np.round([effort(s,8,m)[0] for m in [.51,.6]],3),v[1,0].round(2),flush=True)
if __name__=='__main__':
 for z in [1.68,1.6,1.4,1,.5,0,-.4,-.8,-1.2,-1.6]:test(z)
