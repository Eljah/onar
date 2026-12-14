from rise import *
import itertools
def volumes(t):
 H,U,F,S,E,W,K,A=pose(t);B=H+.43*Y;d=.5*unit((A-K)*[1,0,1])
 parts={}
 def box(n,c,dims,x=X,y=Y,z=Z):parts[n]=(c,np.array([x,y,z])*np.array(dims)[:,None]/2)
 def bar(n,p,q,r):
    z=unit(q-p);x=unit(np.cross(Y,z));box(n,(p+q)/2,[r*2,r*2,np.linalg.norm(q-p)],x,np.cross(z,x),z)
 def panel(n,x,z,dims):box(n,H+x*F+z*U,dims,F,Y,U)
 panel("backplate",-1.91,.90,[.06,1.54,2.70])
 panel('pack',-.97,3.03,[1.12,1.57,2.06]);panel('spine',.05,1.61,[.67,.89,2.03]);panel('cab',.26,2.35,[.98,1.14,1.2]);panel('head',.42,4.05,[1.12,1.16,1.20])
 for j in range(3):
    panel('motor'+str(j),-1.56,.79*j,[.55,1.43,.6]);panel('gft'+str(j),-.99,.79*j,[.565,1.55,.73])
 box('track',W-(ext(t)-.13)*Z,[1.91,.624,.26]);ax,ex,ez=sole(t)
 box('foot',ax-.30*ez,[3.1,1.07,.4],ex,Y,ez)
 bar('mast',W-.32*Z,W-(ext(t)-.13)*Z,.134);bar('upper',S,E,.224);bar('fore',E,W,.19);box('wrist',W,[.64,.38,.64]);box('elbow',E,[.47,.47,.47])
 bar('thigh',B,K,.28);bar('shin',K,A,.25);bar('link',B+.38*Y+d,K+.38*Y+d,.074)
 box('tool',A+.44*(K-A)+.385*Y,[1.12,.31,1.12]);box('knee',K,[.60,.59,.6])
 return parts
def run():
 t=np.linspace(-16,38,1081)
 vols=[volumes(u) for u in t];parts={key:(np.stack([r[key][0] for r in vols]),np.stack([r[key][1] for r in vols])) for key in vols[0]}
 def sat(a,b):
    c,u=parts[a];p,v=parts[b]
    axes=np.concatenate([u,v,np.cross(u[:,:,None,:],v[:,None,:,:]).reshape(len(t),9,3)],1)
    n=np.linalg.norm(axes,axis=2);axes/=np.maximum(1e-10,n[:,:,None])
    extent=lambda u:np.sum(abs(axes@u.transpose(0,2,1)),axis=2)
    gap=abs((axes@(p-c)[:,:,None])[:,:,0])-extent(u)-extent(v)
    gap[n<1e-6]=-999
    return np.max(gap,axis=1)
 skip='track-mast mast-wrist wrist-fore fore-elbow upper-elbow fore-upper knee-thigh shin-knee thigh-shin tool-shin shin-foot'.split()
 with open('results/clearance.csv','w') as f:
    w=csv.writer(f,lineterminator='\n');w.writerow(['part1','part2','gap_m','t_s'])
    for a,b in itertools.combinations(parts,2):
        if (a,b) not in [('foot','tool'),('foot','knee'),('foot','thigh')] and a not in ['track','mast','upper','fore','wrist','elbow'] and b not in ['track','mast','upper','fore','wrist','elbow'] and (a not in ['pack','head','cab','spine'] or b not in ['thigh','knee','tool','foot','shin']):continue
        if a+'-'+b in skip or b+'-'+a in skip:continue
        gap=sat(a,b)
        w.writerow([a,b,round(min(gap),5),t[gap.argmin()]])
        if min(gap)<0:print(a,b,round(min(gap),3),t[gap.argmin()])
if __name__=='__main__':run()
