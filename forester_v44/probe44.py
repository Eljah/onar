from loads44 import *
def path(t):
 u=min(t*6.5/3,1)
 return state(6.5*t,2.3*u,25+2.4*u,1.347+.003*u)
if __name__=='__main__':
 for t in (0,.5,1):
    Q,v,c,g=path(t);print(t,v[1,1],[(m,fit(Q,v,c,mu=.25,free=5,minfoot=m).round(3)) for m in [10,20,30]])
