from clearance import *
def masses(a):
 H,D,N,arms,T,U,F,roll,grip,release,frac,saw=a
 m=[(4220,H),(180,H-1.91*N+.9*D),(1200,H+2*D-.77*N),(3000,H+3.03*D-.97*N),(400,H+2.1*D-.55*N),(300,H+4.1*D),(700,H-.56*N+.6*D),(6120,H-(1.18-1436/6120)*N+.79*D)]
 for i,(B,K,A,S,E,P,Q,W,C,*_) in enumerate(arms):
    m.extend([(900,(B+K)/2),(600,(K+A)/2),(560,A-.30*Z),(250,saw if i==0 else A+.44*(K-A)),(220,S),(540,(S+E)/2),(130,E)])
    m+=[(407,(E+W)/2),(600,C)]
 return m
