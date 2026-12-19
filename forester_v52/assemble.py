from pathlib import Path
import numpy as np
def assemble():
 parts=[];checks=[]
 for version in ['45','47/previous','47','48','49','51','52','50']:
    folder=Path('../forester_v'+version)
    def read(name):return np.loadtxt(folder/(name+'.csv'),delimiter=',',skiprows=1)
    v=read('points');data=read('rise' if version=='50' else 'bridge' if version=='52' else 'path')
    if version=='45':v=v[:143];data=data[:143]
    if parts:
        err=abs(parts[-1][-1,6:]-v[0]).max()
        checks.append([len(parts),err])
        assert err<1e-6,(version,err)
    for j,(r,u) in enumerate(zip(data,v)):
        if version=='50':p,h,b,peak,seat=10,r[2],r[3],max(r[9:14]),0
        elif version=='52':p,h,b,peak,seat=6+r[0],r[4]+r[5],r[4],r[13],r[12]
        elif version=='51':p,h,b,peak,seat=5,74.92+r[3],74.92,r[10],0
        else:
            p={'45':0,'47/previous':1,'47':2,'48':3,'49':4}[version]
            h=b=r[1];peak=r[10];seat=r[17] if (p==2 and r[0]==6) or p==3 else 0
        if j==0:part=[]
        part.append(np.r_[p,j,h,b,peak,seat,u])
    parts.append(np.array(part))
 seq=np.vstack(parts)
 np.savetxt('sequence.csv',seq,delimiter=',',fmt='%.8f',header='stage,localIndex,torsoPitch,pelvisPitch,peak,seat,'+open('points.csv').readline().strip(),comments='')
 print(len(seq),checks)
 return seq
if __name__=='__main__':assemble()
