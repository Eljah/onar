from check import *
def slope(v,w,g,level=True,**opts):
 a=walk23(v,w,grade=g,level=level,**opts);r=a['rot'];H=a['H'];s=H[:,1]
 upper=a['upper'];T=np.cross(a['rel'][upper],a['f'][:,upper]).sum(1)[:,0]
 edges=[]
 for b in boxes+[('head',0,0,0,4.175,1.21,1.16,1.55)]:
    for sy,sz in [(1,1),(-1,1),(1,-1),(-1,-1)]:
        for sx in [-1,1]:
            edges.append(r[1]@np.array([a["tmp"][2],Y,a["tmp"][1]]).T@(np.array(b[2:5])+.5*np.array(b[5:])*[sx,sy,sz]))
 for arm in a['tmp'][3]:
    for pt in [arm[j] for j in (3,4,7,8)]:
        for sign in [-1,1]:edges.append(r[1]@(pt-a['tmp'][0])+sign*.2)
 if w:
    for u in [0,length]:
        for sign in [-1,1]:edges.append(r[1]@(a['tmp'][4]-a['tmp'][0]+u*Z)+sign*rad(u))
 l=min(-1.095,s.min()+min(edges));h=max(1.095,s.max()+max(edges));shift=-(l+h)/2
 m,z=lines(a)
 return [v,w,g,int(level),a['m'].sum(),1000*shift,1000*(1.5-(h-l)/2),max(abs(T)),a['p'].max(),a['mu'].max(),m[0],m[1],m[2],max(m[7:11]),max(m[11:15]),5-norm(a['d']).max(),abs(a['T'][:,:,0]).max()]
if __name__=='__main__':
 with open('results/slope.csv','w') as f:
    wr=csv.writer(f);wr.writerow('v load grade level kg shift_mm clearance_mm waist_kNm peak_MPa mu mean_kW peak_kW margin_MPa used_fraction max_lps extension_m hip_kNm'.split())
    for u in [1.35,1.52,1.25]:
        for d,w in [(1,0),(-1,110)]:
            for g in [0,1,2,3,4,5,-1,-2,-3,-4,-5]:
                for level in ([True,False] if g else [True]):
                    wr.writerow(slope(d*u,w,g,level))
