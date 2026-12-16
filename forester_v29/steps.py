from next import *
from feet import pose,D,H,B
import csv
end=1.65
def leg(u):
 q=smooth(np.clip(u,0,1));d=D+(end-D)*q
 lift=.065*4*q*(1-q)
 return pose(d,0,13,lift)
def stages(t):
 l=leg((t-5)/20);r=leg((t-35)/20)
 f=.5+.5*smooth(min(t/5,1))-smooth(np.clip((t-25)/10,0,1))+.5*smooth(np.clip((t-55)/5,0,1))
 return l,r,f
def checks():
 with open('feet.csv','w') as file:
    w=csv.writer(file);w.writerow('sec left_x left_lift right_x right_lift left_N_kN right_N_kN seat_kN seat_COP_y ankle_min cyl_min gap min_foot_margin hip_kNm knee_MPa ankle_kNm'.split())
    for t in np.linspace(0,60,601):
        l,r,f=stages(t)
        cg=(l['cg']+r['cg'])/2+125*(l['tool']-r['tool']+.56*(r['d']-l['d'])+.44*(r['k']-l['k']))/M
        F=2*W*(cg+B)/(l['d']*(1-f)+r['d']*f+B)
        V=[F*(1-f),F*f];U=2*W-F
        y=(G*250*(.5314-.525)+.56*(V[0]-V[1]))/U
        loads=[];gaps=[]
        for j,a in enumerate([l,r]):
            d,k,z,h=[a[n] for n in 'd k z h'.split()]
            tool=a['tool'] if not j else d+.44*(k-d)
            hip=-V[j]*d+G*(900*k/2+600*(k+d)/2+980*d+250*tool)
            T=-V[j]*(d-k)+G*(600*(d-k)/2+980*(d-k)+250*(tool-k))
            lever=2.08*.53*sin(a['knee']+radians(13))/a['cyl']
            bore=pi*.24**2/4;rod=bore-pi*.13**2/4;aa=bore if T>=0 else rod
            pk=(abs(T)*.001*1.25/.9/lever+.8*(bore+rod-aa))/aa
            loads.append([abs(hip),pk,abs(G*250*(tool-d)) if not j else 0])
            b=state(70,[H,d,0,0],5.15);b.update(k=k,z=z,h=h)
            gaps.extend(gap(b))
            assert a['ok'] and U>0 and F>0 and abs(y)<.8 and min(gaps)>0
        w.writerow([t,l['d'],l['lift'],r['d'],r['lift'],*V,U,y,min(l['ankle'],r['ankle']),min(l['cyl'],r['cyl']),min(gaps),.8-abs(y),*np.max(loads,0)])
if __name__=='__main__':
 checks()
 x=np.loadtxt('feet.csv',skiprows=1,delimiter=',');print(x.min(0),x.max(0))
