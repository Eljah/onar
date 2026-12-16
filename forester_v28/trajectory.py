from solve import *
def track(a,seed,span):
 def cons(x):
    r=state(a,x[:4]*[1,1,100,100],span,.32)
    l=np.array(r['limits'])
    l[0]-=min(a*.005,.03)
    l[1]-=.05
    l[6]-=.02
    l[8]-=.002
    return np.r_[l,x[4]-np.array(r['ratios'])]
 def cost(x):
    return x[4]**2+1.5*(x[0]-2)**2+1.5*(x[1]-1.7)**2+1.8*(x[2]-.7)**2+2*x[3]**2
 res=minimize(cost,seed,method='SLSQP',constraints=dict(type='ineq',fun=cons),bounds=[(2.045,2.045) if not a else (.65,3),(.2,4),(.001,1.48),(-.7,.7),(0,10)],options={'ftol':1e-10,'maxiter':100})
 return res.x,min(cons(res.x))
def build(span,end):
 x=[2.045,1.5,.7,0,1];rows=[]
 for a in range(end+1):
    x,e=track(a,x,span)
    if e<-.00001:break
    rows.append(x[:4]*[1,1,100,100])
 return np.array(rows)
if __name__=='__main__':
 for span in [5.05,5.15,5.25]:
    p=build(span,75);print(span,len(p)-1)
    for a,v in enumerate(p):
        r=state(a,v,span)
        if a%10==0 or a==len(p)-1:print(a,v.round(2),np.round([r['hip'],r['L'],max(r['ratios']),r['ez'],r['ex']],3))
