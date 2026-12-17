from seat47 import *
def change(h):
 Q=roll(h,R,a)[0]
 z=-(Q.o[1]+np.cos(np.radians(h))*seat[0])/np.sin(np.radians(h))
 return np.array([seat[0],-.8,z])
if __name__=='__main__':
 for h in [30,32,34,36,38,40]:
    P=change(h);base=roll(h,R,a)[0]
    print('seat',P,'gap',clearance46(base,['pad1_0','pad-1_0','lower','seat']))
    for d in np.arange(.8,1.81,.1):
        vstart[2,:2,2]=D[:2,2]-d
        Q,v,c,g=roll(h,R,a)
        if not g:continue
        print(round(d,2),np.round([solve45(Q,v,c,'rail',.25,6,30,point=P,pair=True)[0],feet(Q,v),*check([(Q,v,c,g)],80)[0,4:]],3))
        break
