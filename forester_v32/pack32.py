from soil import *
def check(r,y=.91,z=1.35,arm=1.35):
 # conservative circular housing envelopes vs centerline capsule, coords body x,y,z
 bx,H,si,co=[r[k] for k in ['bx','H','si','co']]
 def tr(P):
    x=P[:,0]-bx;h=P[:,1]-H
    return np.c_[x*si+h*co,-x*co+h*si]
 def gap(c,d,h):
    x,w=tr(c).T
    rr=np.hypot(x-RACK,d-y)
    def barrel(rad,a,b):
        return np.hypot(np.maximum(rr-rad,0),np.maximum(0,np.maximum(a-w,w-b)))-h
    return np.array([barrel(.153,z,z+1.40),barrel(.220,z,z+.056),barrel(.085,-.76,z),np.hypot(np.maximum(np.hypot(x,w)-.53,0),max(abs(d-y)-.06,0))-h])
 P=np.full((2,4),100.)
 for side in range(2):
    K,A,_=r['legs'][side];E,J=r['arms'][side]
    for j,a,b,d,e,h in [(0,r['B'],K,.43,.495,.32),(0,K,A,.495,.56,.32),(1,r['S'],E,arm,arm,.14),(1,E,J,arm,arm,.14)]:
        for u in np.linspace(0,1,101):
            P[j]=np.minimum(P[j],gap(a+u*(b-a),d+u*(e-d),h).min(1))
 return P
if __name__=='__main__':
 r=cycle(.5)
 for z in [1.35,1.7,2.1,2.5]:
    for y in [.84,.9,.95,1.0]:print(z,y,check(r,y,z).round(3).flatten())
