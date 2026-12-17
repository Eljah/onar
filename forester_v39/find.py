from pivot import *
r=cycle(.2);basekg=np.r_[r['mass'][:-16],400,100]
X=r['X'][0,:-16,1]-r['H'][0];Z=r['bx'][0]-r['X'][0,:-16,0]
centre=np.average(np.vstack([np.c_[X,0*X,Z],[.6,0,1.8],[-1.804,0,1.825]]),weights=basekg,axis=0)
G=.00981
assert abs((sum(basekg)+2*(1807+2730))*G-W)<1e-6
def solve(P,params,foot,hand):
 D=params[:,:,:3];J=P.Js
 n=len(D);ks=[];limits=[];ok=np.ones(n,bool)
 for j in range(4):
    if j==0:
        # free arm held at upper side, slight bend
        K=J[0]+P.T[2]*1.85
        K=np.broadcast_to(K,(n,3));D[:,0]=K+1.95*(P.T[2]*np.cos(.28)+P.T[0]*np.sin(.28));cap=np.full(n,49.851)
    else:
        K,good,cap=joints(P,j,D[:,j],params[:,j,3]);ok&=good
    ks.append(K);limits.append(cap)
 K=np.stack(ks,axis=1);limits=np.array(limits).T
 # moving point masses including folded 250 kg tools at ankles
 w0=np.array([270,270,450,450])*G;w1=np.array([733.5,733.5,750,750])*G;w2=np.array([803.5,803.5,1530,1530])*G
 cg=(P.world(centre)*sum(basekg)*G+(J*w0[:,None]+K*w1[:,None]+D*w2[:,None]).sum(axis=1))/W
 C=D.copy();C[:,2:,2]+=foot
 pivot=np.array([sh,0,J[1,2]])
 U=C-pivot;R=(cg-pivot)*W-U[:,1]*hand[:,None]
 det=U[:,2,0]*U[:,3,2]-U[:,2,2]*U[:,3,0]
 F2=(R[:,0]*U[:,3,2]-R[:,2]*U[:,3,0])/det
 F3=(U[:,2,0]*R[:,2]-U[:,2,2]*R[:,0])/det
 F=np.c_[hand*0,hand,F2,F3];B=W-F.sum(1)
 ok&=(np.min(F[:,1:],1)>3)&(B>0)
 def arm(T):return norm(T[:,:,[0,2]])
 proximal=arm((C-J)*F[:,:,None]-(K-J)*w1[:,None]-(D-J)*w2[:,None])
 distal=arm((C-K)*F[:,:,None]-(D-K)*w2[:,None])
 usage=np.c_[proximal/[68.937,68.937,356.07,356.07],distal/limits,F[:,2:]*foot/111.666]
 return locals()
def distances(A,B,C,D):
 # point samples on AB to segment CD. subtract half sample spacing for a lower bound.
 u=D-C;den=(u*u).sum(1)
 ans=np.ones(len(A))*100
 for t in np.linspace(0,1,41):
    v=A+t*(B-A)-C
    ans=np.minimum(ans,norm(v-u*np.clip((v*u).sum(1)/den,0,1)[:,None]))
 return ans-norm(B-A)/80
def cross(q):
 K,D=q['K'],q['D'];J=np.broadcast_to(q['J'],K.shape)
 g=np.full(len(K),10.)
 for i in range(4):
    for j in range(i):
        for A,B in [(J,K),(K,D)]:
            for C,L in [(J,K),(K,D)]:
                g=np.minimum(g,distances(A[:,i],B[:,i],C[:,j],L[:,j])-(.14 if i<2 else .32)-(.14 if j<2 else .32))
 return g
def search(angle=12,N=60000):
 rng=np.random.default_rng(389)
 options=[candidates(j,angle) for j in [1,2,3]]
 print('candidates',list(map(len,options)),flush=True)
 params=np.stack([np.zeros((N,4))]+[v[rng.integers(0,len(v),N)] for v in options],axis=1)
 foot=rng.uniform(0,1.55,(N,2));hand=rng.uniform(7,24,N)
 worst=np.zeros(N)
 for a in [0,angle,angle/2]:
    q=solve(pose(a),params,foot,hand)
    worst=np.maximum(worst,np.where(q["ok"]&(q["usage"].max(1)<.9),q["B"]/W,100))
    worst[q["K"][:,1,1]<.20]=100
    worst[params[:,2:,2].max(1)>-2.55]=100
    worst[params[:,3,0]-params[:,2,0]<.77]=100
    print(a,(worst<1).sum(),min(worst))
 idx=np.argsort(worst)[:3000]
 best=worst[idx].copy()
 for a in [0,angle,angle/2]:
    q=solve(pose(a),params[idx],foot[idx],hand[idx]);g=cross(q)
    best[g<.025]=100
    print('after',a,min(best),sum(best<1))
 j=idx[best.argmin()]
 print(params[j],foot[j],hand[j])
 return params[j:j+1],foot[j:j+1],hand[j:j+1]
if __name__=='__main__':search()
