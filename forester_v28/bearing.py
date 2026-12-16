from next import *
p=np.genfromtxt('cycle.csv',delimiter=',',names=True)
N=max(p['seat'])
print('Peak',N)
with open('bearing.csv','w') as f:
 w=csv.writer(f);w.writerow(['width_m','mean_kPa','indentation_mm'])
 for b in [.02,.05,.10,.15,.20,.25,.28]:
    w.writerow([b,N/(1.6*b),1000*(radius-sqrt(max(0,radius**2-b**2/4)))])
A=.16*.12-.136*.096
Z=(.12*.16**3-.096*.136**3)/(.16*6)
for fraction in [.5,.7]:
 F=N*fraction
 print('bracket',fraction,'axial kN',F*sin(radians(70)),'moment kNm',F*cos(radians(70))*(.41-az),'MPa',.001*F*(sin(radians(70))/A+cos(radians(70))*(.41-az)/Z))
print('joint moment',B0*N)
