from swing import *
if __name__=='__main__':
 for aa in [-40,-20,0,20,40,60]:
    for bb in [60,80,100,120,140]:
        v=arm(V,0,aa,bb)
        gs=gaps(A,v,0)
        if min(gs)>0:
            print(aa,bb,np.round(gs[:2],2),round(effort((A,v,C,True),7,.51)[0],3),flush=True)
