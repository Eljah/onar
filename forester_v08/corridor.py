from layout import *
from PIL import Image,ImageDraw,ImageFont
with open('results/road.csv','w') as summary,open('results/edges.csv','w') as full:
 w=csv.writer(summary,lineterminator='\n')
 w.writerow(['m','carry','yaw_deg','min_y','max_y','swept','margin','part','time','crown_margin','feet_margin'])
 log=csv.writer(full,lineterminator='\n');log.writerow(['m','carry','t','lo','hi','hipY','treeY'])
 for route in [20,50]:
    data=np.loadtxt('results/poses'+('50' if route==50 else '')+'.csv',delimiter=',',skiprows=1)
    for k in [0,1]:
        rows=data[data[:,0]==k];items,P=parts(rows,k)
        for yaw in [0,-2,2,-5,5]:
            theta=np.deg2rad(yaw);v=np.array([np.sin(theta),np.cos(theta),0])
            lo=[];hi=[]
            for a,u in items.items():
                e=abs(u.basis@v)
                dy=e@u.half if not u.cyl else u.half[0]*norm(e[:,:2],axis=1)+u.half[2]*e[:,2]
                y=u.center@v+P[:,1]
                lo.append(y-dy);hi.append(y+dy)
            feet=1.5-max(max(np.abs(l)) for i,key in enumerate(items) if key.endswith('Foot') for l in (lo[i],hi[i]))
            labels=list(items)
            crown=''
            if k:
                cy=items['Tree'].center@v+P[:,1]
                lo.append(cy-1.148);hi.append(cy+1.148);labels.append('Crown')
                crown=round(1.5-1.148-max(abs(cy)),5)
            left=np.min(lo,axis=0);right=np.max(hi,axis=0)
            allEdges=np.maximum(np.abs(lo),np.abs(hi))
            a,j=np.unravel_index(allEdges.argmax(),allEdges.shape)
            margin=1.5-allEdges[a,j]
            w.writerow([route,k,yaw,*[round(f,5) for f in (min(left),max(right),max(right)-min(left),margin)],labels[a],rows[j,2],crown,round(feet,5)])
            if yaw==0:
                assert margin>0 and feet>.41
                for r,l,h in zip(rows,left,right):log.writerow([route,k,r[2],round(l,6),round(h,6),r[4],r[7] if k else ''])
                if route==20 and k:
                    im=Image.new('RGB',(1680,770),'white');draw=ImageDraw.Draw(im)
                    def label(x,y,t,size):draw.text((x,y),t,font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',size),fill='#173747')
                    label(65,24,'ОНАР   /   Отход с деревом по дороге шириной 3 м',43)
                    label(67,92,'Поперечный габарит машины и кроны в каждый момент времени',28)
                    ix=np.where((rows[:,2]>=-1.5)&(rows[:,2]<=16))[0]
                    Xs=np.linspace(130,1600,len(ix))
                    def path(a):return [(float(x),float(400-144*y)) for x,y in zip(Xs,a[ix])]
                    draw.rectangle((130,184,1600,616),fill='#edf3f4')
                    draw.polygon(path(left)+path(right)[::-1],fill='#a2d9ce')
                    for i in (1.5,0,-1.5):
                        y=400-144*i;draw.line((130,y,1600,y),fill='#85443b' if i else '#819499',width=3)
                        label(24,y-16,str(i)+' м',23)
                    for a in (left,right):draw.line(path(a),fill='#02776c',width=4)
                    draw.line(path(P[:,1]),fill='#244c85',width=4)
                    for t in range(0,17,2):label(Xs[np.argmin(abs(rows[ix,2]-t))]-15,632,str(t)+' с',24)
                    label(130,701,'Синяя линия — центр таза. Минимум до границы дороги — %.0f мм.'%(1000*margin),30)
                    im.save('cad/road.png')
with open('results/road.csv') as f,open('results/centering.csv','w') as out:
 rows=list(csv.DictReader(f));w=csv.writer(out,lineterminator='\n')
 w.writerow(['yaw_set_plus_minus_deg','lo','hi','offset','optimal_margin','margin_at_minus_52mm'])
 for angle in (0,2,5):
    subset=[r for r in rows if abs(float(r['yaw_deg']))<=angle]
    y0=min(float(r['min_y']) for r in subset);y1=max(float(r['max_y']) for r in subset)
    w.writerow([angle,y0,y1,round(-(y0+y1)/2,6),round((3-y1+y0)/2,6),round(min(1.5+y0-.052,1.5-y1+.052),6)])
