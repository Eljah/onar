from split import *
def main():
 r=weighted(300);rows=[]
 for where in range(3):
    for step in range(0,61):
        q=pair(r,10000,step,.5,shoe=.56*.62,elbow=.24*.5,where=where)
        rows.append([where,step,q['good'].sum(),max(q['use']),max(q['Me']),max(q['Mk']),q['drive'].max()*.12])
 save('step',rows,'where,step_mm,ok,maxUse,shoulderMoment,hipMoment,driveMoment')
 for j in range(3):print(j,max(row[1] for row in rows if row[0]==j and row[2]==4561))
 def data(name):return np.loadtxt(name+'.csv',delimiter=',',skiprows=1)
 p=data('payload')
 def load(kg,g):return p[(p[:,0]==kg)&(p[:,1]==g)][0]
 assert load(300,1.10)[2]<1<load(300,0)[2] and load(300,1.1)[-1]<111.666
 assert load(21,0)[2]<1<load(22,0)[2]
 assert np.all(data('size')[:,6]>0)
 assert all(row[2]==4561 for row in rows if row[1]<=30)
if __name__=='__main__':main()
