from probe44 import *
def scan():
 angles=np.arange(0,10.01,.05)
 s=[path(a/6.5) for a in angles]
 l=np.array([Q.local(u) for Q,u,*_ in s])
 g=check(s,300)
 arms=np.array([both(l[:,:,i:i+1],l[:,:,i:i+1],0,b,300) for i in (0,1) for b in (0,1)]).T
 # hypothetical smaller head at fixed contact height with a vertical load bearing shoe
 widths=np.array([.48,.44,.40,.36,.32])
 distances=clearance(l[:,2,:2],l[:,2,:2]).reshape(len(l),2).min(1)
 save('packing',np.c_[angles,g[:,0],arms,distances[:,None]-widths],'roll,height,upper1,forearm1,upper2,forearm2,R480,R440,R400,R360,R320')
 i=np.where(g[:,5]<0)[0][0];print('first lost clearance',angles[i],arms[i],g[i])
 seg=l[i,0,1]+np.linspace(0,1,1201)[:,None]*(l[i,1,1]-l[i,0,1])
 print(sorted((float(norm(np.maximum(0,abs(seg-[x,y,z])-np.array([w,h,L])/2)).min()-.14),name) for name,m,x,y,z,w,h,L in boxes+extra)[:4])
 print('wrist gaps',distances[:131].min()-widths)
if __name__=='__main__':scan()
