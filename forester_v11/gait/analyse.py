from layout import *
def read(name):
    return list(csv.DictReader(open('results/'+name+'.csv')))
def keyed(name):return {(int(r['id']),int(r['carry'])):r for r in read(name)}
motors=read('axle');scan=keyed('scan');balance=keyed('balance')
poses=np.loadtxt('results/poses.csv',delimiter=',',skiprows=1)
out=open('results/summary.csv','w')
w=csv.writer(out,lineterminator='\n')
w.writerow('id carry bank grade lean tilt speed lift yMin yMax centeredMargin bestOffset bestMargin crownMargin leg arm hip knee kPa traction waist treeRoll minUnderFoot motors fail'.split())
hist=open('results/path.csv','w');tr=csv.writer(hist,lineterminator='\n')
tr.writerow('id carry t pelvisY treeY crownY lo hi footX footZ'.split())
baseline={}
if "collisions" in sys.argv:
    ch=open("results/contacts.csv","w");checks=csv.writer(ch,lineterminator="\n");checks.writerow("id carry A B frames worst projection_mm new".split())
for plan in read('plans'):
    i=int(plan['id'])
    b,g,l,t=np.radians([float(plan[x]) for x in ['cross','grade','body','tree']])
    v=np.array([0,np.cos(b),-np.sin(b)])
    axis=np.array([np.sin(g),np.sin(t)*np.cos(g),np.cos(t)*np.cos(g)])
    for k in (0,1):
        s=scan[i,k];r=balance[i,k];rows=poses[(poses[:,0]==i)&(poses[:,1]==k),1:]
        assert len(rows)==17*int(plan['N'])+1
        fail=[]
        def gate(cond,txt):
            if not cond:fail.append(txt)
        gate(float(s['leg'])<=4.85,'leg')
        gate(float(s['arm'])<=4.2195 and float(r['armResidual_m'])<1e-5,'arm')
        gate(max(float(s['hip']),float(s['knee']))<=300 and float(s['ankle'])<=150,'torque')
        gate(float(s['kPa'])<=80,'soil');gate(float(s['traction'])<=.45,'grip')
        gate(float(s['error'])<.001 and float(s['minF_kN'])>0,'contact')
        m=[a for a in motors if int(a['id'])==i and int(a['carry'])==k and float(a['J'])==1]
        ok=len(m)==6 and all(a['filter']=='true' for a in m)
        gate(ok,'motor')
        if float(s['leg'])>5 or float(r['armResidual_m'])>.00001:
            w.writerow([i,k,*[plan[q] for q in ["cross","grade","body","tree","speed","lift"]],*([""]*6),*[s[x] for x in ("leg","arm","hip","knee","kPa","traction")],r["waist_kNm"],r["treeRoll_kNm"],"",int(ok),"IK"]);continue
        items,P=parts(rows,k,l,axis)
        if "collisions" in sys.argv and i in (1,6,7,9,13,16,21,22,23,24,25,30,31,32,33):
            hits=study(rows,k,l,axis)
            pairs={(h[1],h[2]) for h in hits}
            if i==1:baseline[k]=pairs
            for h0 in hits:
                checks.writerow([i,*h0,int((h0[1],h0[2]) not in baseline[k])])
            ch.flush()
        L=[];H=[]
        for name,u in items.items():
            e=abs(u.basis@v)
            dy=e@u.half if not u.cyl else u.half[0]*norm(e[:,:2],axis=1)+u.half[2]*e[:,2]
            y=(u.center+P)@v
            L.append(y-dy);H.append(y+dy)
        tree=rows[:,6:9]@v;cy=tree+9.512*(axis@v)
        edge=1.5*np.cos(b)
        if k:
            L.append(cy-1.148);H.append(cy+1.148)
        lo=np.min(L,axis=0);hi=np.max(H,axis=0)
        a=lo.min();z=hi.max();margin=edge-max(-a,z);best=edge-(z-a)/2
        gate(margin>=0,'width')
        fx=abs(rows[:,12]);fz=rows[:,14]
        under=min(fz[abs(fx-7.5)<=1.75]) if i<30 or 34<=i<=42 or i>=47 else np.nan
        if i>=34 or i in (1,2,3,5,6,7,8,9,12,13,14,15,20,21,22,23,24,25,26,29):
            for j in range(len(rows)):
                tr.writerow([i,k,*np.round([rows[j,2],P[j]@v,tree[j],cy[j],lo[j],hi[j],fx[j],fz[j]],6)])
        w.writerow([i,k,*[plan[q] for q in ['cross','grade','body','tree','speed','lift']],*np.round([a,z,margin,-(a+z)/2,best,edge-max(abs(cy))-1.148 if k else np.nan],5),*[s[x] for x in ('leg','arm','hip','knee','kPa','traction')],r['waist_kNm'],r['treeRoll_kNm'],under,int(ok),'+'.join(fail) or 'ok'])
out.close();hist.close()
