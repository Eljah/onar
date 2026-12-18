from check50 import *
def scan():
 def reach(d,fix=False):
    Q,v=model(d)
    if not fix:return norm(v[0,0]-V[2,0])-3.8
    return norm((v[0,0]-V[2,0])[1:])-np.sqrt(1.85**2-.003**2)-np.sqrt(1.95**2-.339**2)
 def load(d):
    return moments(*candidate(d))
 roots=[brentq(lambda x:reach(x,True),0,5),brentq(reach,0,5),brentq(lambda x:calc(x)[2],20,35),brentq(lambda x:calc(x)[3]-111.666,50,65),brentq(lambda x:load(x)[1],0,27),brentq(lambda x:load(x)[3]-1,35,44)]
 print(roots,calc(44),load(44))
 save('sweep',[np.r_[calc(d),load(d)] for d in np.unique(np.r_[np.arange(0,61,.25),roots])],'bend,rigidCG,rigidOutside,rigidAnkle,rigidKnee,rigidHip,rigidWaist,fixedHandDistance,rigidWristGap,forwardCG,forwardOutside,forwardWaist,forwardMaxUse,forwardShoulder,forwardElbow,forwardHip,forwardKnee,forwardAnkle')
 assert np.max(abs(origin-V))<1e-6
if __name__=='__main__':scan()
