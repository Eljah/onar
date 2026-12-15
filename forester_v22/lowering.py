from power import *
def energy(row):
 parts=masses(state(row[0],True,row[1:3]))
 return .00981*sum((m+{0:183,10:420,19:420}.get(i,0))*x[2] for i,(m,x) in enumerate(parts))
a=np.loadtxt('results/rise.csv',delimiter=',',skiprows=1)[::-1]
U=np.array([energy(row) for row in a])
def capacity(V,p0,low,high):
 v=lambda p:V*((p0+.101)/(p+.101))**(1/1.4)
 return ((high+.101)*v(high)-(low+.101)*v(low))/.4-.101*(v(low)-v(high))
low=capacity(95,13.5,16.5,19);high=capacity(67.8,26,30.5,34.5)
E=U[0]-U
np.savetxt('results/lowering.csv',np.c_[12-a[:,0],U,E,.45*E,np.minimum(.45*E,low),np.minimum(.45*E,low+high)],delimiter=',',header='s,U_kJ,drop_kJ,recovery45_kJ,low_only_kJ,both_kJ',comments='')
print(E[-1],.45*E[-1],low,high)
