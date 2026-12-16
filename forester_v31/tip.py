from uneven import *
def test(r):
    results=[]
    for E,J in r['arms']:
        # Conservative foot volume on each side. Check both the original
        # capsule and the slimmer last 650 mm of forearm.
        best=[10.,10.]
        for s in np.linspace(0,1.95,391):
            p=J+(E-J)*(s/1.95)
            gap=np.sqrt(np.maximum(0,abs(p[:,0])-1.55)**2+.175**2+np.maximum(0,abs(p[:,1]-.25)-.25)**2).min()
            best[0]=min(best[0],gap-.2-.0025)
            best[1]=min(best[1],gap-(.11 if s<.65 else .2)-.0025)
        results.extend(best)
    return results
if __name__=='__main__':
 q=[]
 for m,levels in enumerate([[0,-.12,-.1,-.05,.05,.1,.15],[-.2,-.16,.18,.22]]):
    if m:lower()
    for L in levels:
        r=calc(.1,L,L,0)
        q.append([m,L,*test(r)[:2]])
 save('tips',q,'lower height standard_margin narrow_margin')
 print(q)
