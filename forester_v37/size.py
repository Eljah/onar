from split import *
def main():
 r=weighted(300);rows=[]
 for tag,b,ew,el,kw,kl in [(0,.4,.24,.38,.42,.46),(1,.5,.24,.5,.56,.62)]:
    for stiff in [5000,7500,10000,15000,20000,30000]:
        for mm in [0,20,30,40,50]:
            q=pair(r,stiff,mm,b,shoe=kw*kl,elbow=ew*el)
            # Signed separating-axis margins. Both shoes fixed in plan, no steering.
            gaps=[]
            for x,z,w,l in [(r['xe'],r['ze'],ew,el),(r['xk'],r['zk'],kw,kl)]:
                for t in (q['lo'],q['hi']):
                    gaps.append(np.maximum(abs(r['xb']-x)-.61-w/2,abs(t-z)-b/2-l/2))
            worst=max(q['depth'].max(),q['sk'].max(),q['se'].max())
            rows.append([tag,stiff,mm,worst,q['drive'].max()*.12,max(q['use']),np.min(gaps),q['good'].sum()])
 save('size',rows,'case,k,mm,maxSink,peakTorque,use,planMargin,ok')
 print(np.round([w for w in rows if w[1] in (10000,20000) and w[2] in (0,40)],4))
if __name__=='__main__':main()
