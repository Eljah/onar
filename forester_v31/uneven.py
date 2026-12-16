from checks import *
def lower():
 keys31[2,4]=78
 keys31[4,2:4]=[1.41,1.42]
 keys31[5:7,1:4]=[131,1.45,1.39]
if __name__=='__main__':
 lower()
 q=[]
 for L,R,h in product([-.20,-.16,.18,.22],[-.20,-.16,.18,.22],[-.08,.08]):
    r=calc(.1,L,R,h)
    assert min(r['hipang'])>=-168.66 and max(r['ankang'])<51 and min(r['cyl'])>1.61
    q.append([L,R,h,*metrics(r)])
 save('lower',q,'left right seat_level '+cols)
 print(sum(x[-1] for x in q),np.max(q,0),np.min(q,0))
 r=calc(.05,-.20,.22,-.08)
 print('leg',min(r['hipang']),min(r['cyl']))
 print('gaps',np.min([gaps31(r,i) for i in range(0,len(r['y']),4)],axis=0))
