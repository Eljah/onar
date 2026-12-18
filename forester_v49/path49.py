from pair49 import *
def path(n=6):
 vstart[2]=old[2]
 yield 9,70,0,pose49()
 for i in [2,3]:
    for t in np.linspace(0,1,13):
        vstart[2,i,2]=old[2,i,2]+.18*t
        vstart[2,i,1]=.5+.035*np.sin(np.pi*t)
        yield i,70,0,pose49()
 y=reach(70,0)
 for b in np.linspace(Y,y,9):yield 9,70,0,pose49(70,b)
 for j in range(n):
    h=70+j*.82
    for i in [0,1]:
        r=0 if i==0 else -1.14
        for t in np.linspace(0,1,9):
            vstart[2,i,2]=old[2,i,2]-.08*(j+t)
            vstart[2,i,1]=.48+.022*np.sin(np.pi*t)
            yield i+7,h,r,tilt(h,y,Z,r)
        endh=h+.82*i;endr=-1.14-r
        endy=reach(endh,0,endr)
        for t in np.linspace(0,1,7):
            deg=h+(endh-h)*t;roll0=r+(endr-r)*t
            yield 9,deg,roll0,tilt(deg,y+(endy-y)*t,Z,roll0)
        y=endy
if __name__=='__main__':
 seq=list(path())
 print(len(seq),[i for i,(_,_,_,s) in enumerate(seq) if not s[3]])
 for i in [0,13,26,36,52,130,227]:
    p,h,r,s=seq[i];print(i,p,h,r,effort(s,p),flush=True)
