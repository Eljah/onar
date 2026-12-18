from swing import *
knots=np.array([[a0,b0],[-52,0],[-35,60],[-10,66],[12,68],[45,84],[90,114],[135,155],[138,180]])
def motion(n=12):
 for j,(p,q) in enumerate(zip(knots,knots[1:])):
    for t in np.linspace(0,1,n+1)[int(j>0):]:
        a,b=p+(q-p)*t
        yield a,b,arm(V,0,a,b)
if __name__=='__main__':
 for a,b,v in motion(4):
    print(round(a),round(b),np.round(gaps(A,v,0)[:3],3),round(effort((A,v,C,True),7,.51)[0],3),flush=True)
