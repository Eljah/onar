from turn45 import *
def point(z):return np.array([-2.045,-.56,z])
def block(q,z):
 vals=[]
 for name,m,x,y,p,w,h,l in boxes+extra:
    if name.startswith('runner') or name=='cross0':continue
    vals.append((q.world(np.array([x,y,p]))[1]-abs(q.T[:,1])@np.array([w,h,l])/2,name))
 return min(vals)
def entry(z,r=6.5,b=27.5):
 h=brentq(lambda t:state(r,t,b,1.35)[0].world(point(z))[1],0,12)
 return h,state(r,h,b,1.35)
def report(z):
 h,(q,v,c,g)=entry(z)
 res=solve45(q,v,c,'rail',.25,6,30,point=point(z))
 name,m,x,y,p,w0,H,L=boxes[-1]
 print(z,round(h,2),res.round(2),block(q,z),round(q.world(np.array([x,y,p]))[1]-abs(q.T[:,1])@np.array([w0,H,L])/2-.5,3))
if __name__=='__main__':
 for z in [.39,.55,.65,.72,.8,.85,.9,.95,1.0,1.05,1.1]:report(z)
