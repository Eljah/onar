from curve import *
R,a=1.5,5
def frames():
 D=vstart[2].copy()
 try:
    for h in np.linspace(h0,16,81):yield 5,h,roll(h,R,a)
    for i in range(2):
        for t in np.linspace(0,1,41):
            vstart[2,i,2]=D[i,2]-.22*t
            vstart[2,i,1]=.48+.06*np.sin(np.pi*t)
            yield 7+i,16,roll(16,R,a)
    for h in np.linspace(16,21,51):yield 6,h,roll(h,R,a)
 finally:vstart[2]=D
if __name__=='__main__':
 for phase,h,(Q,v,c,g) in list(frames())[::10]:
    f=solve45(Q,v,c,'rail',.25,phase if phase>=7 else 6,5 if phase>=7 else 30,point=geom(h,R,a)[0],pair=True)
    print(phase,round(h,2),g,np.round([f[0],*f[3:7],clearance46(Q)[0],clearance46(Q,['lower'])[0],feet(Q,v),*check([(Q,v,c,g)],60)[0,4:]],3))
