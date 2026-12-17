from trace import *
def testload():
 m=model(route(.25)[0][::-2],.53,1.04,.43)
 r=follow(m)
 xe,xk,ze,zk,e,k=[r[t] for t in "xe xk ze zk e k".split()]
 slip=np.diff(m['x']-m['y'])
 sign=np.r_[np.sign(slip)*(abs(slip)>1e-7),0]
 rows=[]
 for f in np.linspace(0,1,101):
    K=np.where(r['start'],r['K'],r['low']+f*(r['high']-r['low']))
    E=np.where(r['start'],r['E'],r['c0']+r['c1']*K)
    F=r['W']-E-K;z=(r['W']*r['cz']-E*ze-K*zk)/F
    te=F*sign*(z-zk)/(ze-zk);tk=F*sign-te
    def limit(v,x,d,N,H,R,cap):
        a=H**2*(d**2+(v[3]+R)**2);b=2*(x-v[0])*N*(v[3]+R)*H
        c=N**2*v[1]**2-cap**2
        with np.errstate(divide='ignore',invalid='ignore'):
            return np.minimum(np.where(a>0,(-b+np.sqrt(np.maximum(0,b*b-4*a*c)))/(2*a),np.inf),np.where(abs(H)>0,.35*N/abs(H),np.inf))
    bound=np.minimum(limit(e,xe,ze-2.8,E,te,.14,68.937),limit(k,xk,zk,K,tk,.32,356.07))
    rows.append([f,min(bound),m['a'][bound.argmin()],max(E*e[1]),max(K*k[1])])
 save('tune',rows,'fraction,mu_max,chest,shoulderVertical,hipVertical')
 print(max(rows,key=lambda x:x[1]),rows[45])
if __name__=='__main__':testload()
