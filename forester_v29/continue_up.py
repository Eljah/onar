from steps import *
import next as n
n.D0=end
n.S=end+1.72
with open('upright.csv','w') as f:
 w=csv.writer(f);w.writerow('angle hand_kN horizontal_kN foot_kN use COP knee_MPa shoulder_kNm elbow_kNm wrist_kNm'.split())
 x=[.95,0,.9]
 for a in np.linspace(70,90,201):
    x=n.onward(a,x)
    v=state(a,[H,end,*x[:2]*100],n.S)
    w.writerow([a,*x[:2]*100,v['V'],x[2],v['Ta']/v['V'],max(v['ratios'][4::3])*33,v['Ts'],v['Te'],.48*v['Q']])
    assert min(v['limits'])>=-1e-6 and x[2]<1 and min(gap(v))>0
t=np.loadtxt('upright.csv',delimiter=',',skiprows=1)
print(abs(t).max(0),t[-1])
