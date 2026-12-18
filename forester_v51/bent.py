from swing import *
def bent(t,k=70):
 a=a0+(160-a0)*t
 b=b0+(180-b0)*t-k*np.sin(np.pi*min(1,t/.76))**2
 return arm(V,0,a,b)
if __name__=='__main__':
 for t in np.arange(.1,.81,.05):
    v=bent(t)
    print(round(t,2),np.round(gaps(A,v,0)[:2],3),round(effort((A,v,C,True),7,.51)[0],3),flush=True)
