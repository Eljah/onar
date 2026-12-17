from ground import *
from follow37 import follow,checkpath
def weighted(kg):
 m=model(route(.25)[0][::-2],.53,1.04,.43)
 A,B,C,M=m['mass']
 m['mass']=(A-2.4*kg,B,C+kg*2.4,M+kg)
 r=follow(m);r["travel"]=np.r_[np.diff(m["x"]-m["y"]),0];return r
if __name__=='__main__':
 for kg in [0,100,200,300,400]:
    r=weighted(kg)
    print(kg,max(abs(r['E']*r['xe']+r['K']*r['xk']+r['F']*r['xb']-r['W']*r['cx'])),min(r['xk']),max(r['F']),max(r['K']),min((r['high']-r['low'])[~r['start']]))
def verifyroll(r):
 E,K,F,z,W,xe,xk,ze,zk,xb,cx,cz,e,k=[r[t] for t in "E K F z W xe xk ze zk xb cx cz e k".split()]
 assert min(E.min(),K.min(),F.min())>=0 and max(abs(xk))<=1.18
 assert max(abs(E*xe+K*xk+F*xb-W*cx))<1e-6
 assert max(abs(E*ze+K*zk+F*z-W*cz))<1e-6
 assert min((r['high']-r['low'])[~r['start']])>=0
 update(0)
 g=checkpath(r)
 assert min(g[1].min(),g[2].min(),g[4].min(),g[5].min())>0
 assert max(abs(g[0]).max(),abs(g[3]).max())<=45
 # At switch, two body contacts split gravity, rear pads support residual longitudinal moment
 i=sum(r['start'])-1
 S,D=xb[i],xb[i+1]
 shoulder=W*(cx[i]-D)/(S-D)
 high=(W*(cz+.30)-shoulder*3.10)/4.25
 low=W-shoulder-high
 print('handoff',shoulder,low,high)
 assert min(shoulder,low,high)>0
 print('lateral',min(1.5-abs(xb)-.61),min(1.5-abs(xe)-.12),min(1.5-abs(xk)-.32))
 print('range',min(z),max(z))
if __name__=='__main__':
 r=weighted(300);verifyroll(r)
