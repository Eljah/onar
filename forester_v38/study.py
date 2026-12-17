from limbs import *
import hands
def calc(dt=.1,x=-3.25,y=-2.28):
 hands.core[-1:-1]=[(100,-1.804,1.825),(400,.60,1.8)]
 try:return hands.cycle(dt,x1=x,x2=y)
 finally:del hands.core[-3:-1]
def stats(r):
 t=r['clock'];s=(t>=0)&(t<=84)
 tilt=((t>=6)&(t<=26))|((t>=50)&(t<=70))
 return [r['use'][s].max(),max(r['use']),max(r['L'][s]),min(r['E'][s,1]),max(r['torque'][tilt]),min(r['U'][tilt]),max(r['F'][s]),max(r['torque']),min(r['seat'][:,1]-hands.radius)]
if __name__=='__main__':
 r=calc(.2)
 print(stats(r))
 for x,y in [(6,26),(50,70),(0,84),(-184,208)]:
    s=(r['clock']>=x)&(r['clock']<=y)
    print(x,r['loads'][s].max(0),r['clock'][s][r['use'][s].argmax()])
