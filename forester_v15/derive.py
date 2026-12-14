from model import *
from scipy.spatial.transform import Rotation as Rot
import xml.etree.ElementTree as ET
from itertools import product
def vec(a):return ' '.join('%.11g'%v for v in a)
def add(root,tag,**kw):return ET.SubElement(root,tag,kw)
src=ET.parse('source/lite.urdf').getroot()
root=ET.Element('robot',name='onar_v15')
for l in src.findall('link'):add(root,'link',name=l.get('name'))
def joint(n,pa,ch,xyz,axis=None,lin=False):
 j=add(root,'joint',name=n,type='fixed' if axis is None else 'prismatic' if lin else 'revolute')
 add(j,'parent',link=pa);add(j,'child',link=ch);add(j,'origin',xyz=vec(xyz))
 if axis is not None:
    add(j,'axis',xyz=vec(axis));add(j,'limit',lower='0' if lin else '-6.284',upper=str(MAX/3 if n.startswith('extension') else MAX) if lin else '6.284',effort='0',velocity='0')
def box(link,d,c,color='0.07 0.38 0.39 1'):
 l=root.find("link[@name='%s']"%link)
 v=add(l,'visual');add(v,'origin',xyz=vec(c));add(add(v,'geometry'),'box',size=vec(d));add(add(v,'material',name=link+'mat'+str(len(l))),'color',rgba=color)
for j in src.findall('joint'):
 n=j.get('name');pa=j.find('parent').get('link');ch=j.find('child').get('link')
 s=1 if n.startswith('left') else -1
 key=n.removeprefix('left_').removeprefix('right_')
 xyz={'hip_pitch':s*.43*Y,'knee_pitch':-2.50*Z,'ankle_yaw':-2.50*Z,'waist_yaw':.50*Z,'neck_yaw':2.9*Z,'shoulder_pitch':2.30*Z+s*1.055*Y,'elbow_pitch':-L*Z,'wrist_yaw':-R*Z}.get(key,0*Z)
 axis={'pitch':Y,'roll':X,'yaw':Z}.get(n.split('_')[-1])
 if key in ('knee_pitch','elbow_pitch'):axis=-Y
 if n=='left_wrist_yaw':
    for kk in ['stage1','stage2','slide']:
        add(root,'link',name=kk);joint('extension_'+kk,pa,kk,xyz,-Z,True);pa=kk;xyz=Z*0
    pa='slide';xyz=0*Z
 joint(n,pa,ch,xyz,axis)
for side,s in [('right_',-1),('left_',1)]:
 for link,h,w in [('hip_yaw',2.5,.42),('knee_pitch',2.5,.38),('shoulder_yaw',L,.36),('elbow_pitch',R,.29)]:
    box(side+link,[w,w,h],-.5*h*Z)
 box(side+'foot',[3.1,1.07,.4],-.3*Z)
 box(side+'hand_mount',[.22,.68,.24],V(.16,-s*.31,0),'1 .56 .05 1')
 for k in [-1,1]:box(side+'hand_mount',[.1,.45,.18],V(.32+k*.21,-s*.6,0),'1 .56 .05 1')
for link,width in zip(['stage1','stage2','slide'],[.26,.22,.18]):box(link,[width,width,1.80],.90*Z)
box('pelvis',[1.1,1.45,1],0*Z);box('chest',[1.4,1.55,3],V(-.2,0,1.4));box('head',[1.15,1.1,1.55],.775*Z)
for k,parent,direction,origin in [('carriage','right_foot',X,V(.65,-.44,-.31)),('feed','carriage',Y,0*Z)]:
 add(root,'link',name=k);joint(k+'_stroke',parent,k,origin,direction,True)
add(root,'link',name='disc');joint('height','feed','disc',0*Z,Z,True)
v=add(root.find("link[@name='disc']"),'visual');add(add(v,'geometry'),'cylinder',radius='.32',length='.04')
ET.indent(root);ET.ElementTree(root).write('results/onar.urdf',encoding='utf-8',xml_declaration=True)
def jointset(P,Q,T,seq):
 u=unit(Q-P);v=unit(T-Q);x=unit(v-(u@v)*u)
 mat=Rot.from_matrix(np.stack([x,np.cross(-u,x),-u],1))
 a=math.acos(np.clip(u@v,-1,1))
 return [*mat.as_euler('YXZ'),a,*(mat*Rot.from_rotvec(-Y*a)).inv().as_euler(seq)]
def verify(q,H):
 pos={'pelvis':(H,Rot.identity())}
 for _ in range(16):
    for j in root.findall('joint'):
        n=j.get('name');pa=j.find('parent').get('link');ch=j.find('child').get('link')
        if pa not in pos or ch in pos:continue
        p,M=pos[pa];d=np.fromstring(j.find('origin').get('xyz'),sep=' ')
        z=M.apply(d)+p
        if n in q:
            r=np.fromstring(j.find('axis').get('xyz'),sep=' ')*q[n]
            if j.get('type')=='prismatic':z+=M.apply(r)
            else:M=M*Rot.from_rotvec(r)
        pos[ch]=(z,M)
 return pos
names=[j.get('name') for j in root.findall('joint') if j.get('type')!='fixed']
angles=[];error=[];heights=[]
for t in np.linspace(0,28,281):
 H,arms,tr,saw,g=pose(t);q=dict.fromkeys(names,0.)
 for (B,K,A,S,E,W,C,e),side in zip(arms,['right_','left_']):
    for z,js in [(jointset(B,K,A,'ZYX'),'hip_pitch hip_roll hip_yaw knee_pitch ankle_yaw ankle_pitch ankle_roll'),(jointset(S,E,W,'ZXY'),'shoulder_pitch shoulder_roll shoulder_yaw elbow_pitch wrist_yaw wrist_roll wrist_pitch')]:
        q.update(zip([side+n for n in js.split()],z))
 q['height']=saw[2]-arms[0][2][2]+.31;q.update({'extension_'+kk:arms[1][-1]/3 for kk in ['stage1','stage2','slide']});q['carriage_stroke']=saw[0]-arms[0][2][0]-.65;q['feed_stroke']=saw[1]+1.
 pos=verify(q,H)
 assert len(pos)==len(root.findall('link'))
 for (B,K,A,S,E,W,C,e),side in zip(arms,['right_','left_']):
    for k,v in zip(['knee_pitch','foot','elbow_pitch','hand_mount'],[K,A,E,W]):error.append(np.linalg.norm(pos[side+k][0]-v))
 error.append(np.linalg.norm(pos['disc'][0]-saw))
 angles.append([t,*H,*[q[n] for n in names]])
 heights.append([t,*tr,*saw,arms[0][-2][2],arms[1][-2][2],arms[1][-1]])
assert max(error)<1e-7
print('FK',max(error))
a=np.array(angles)
for k,n in enumerate(names,4):
 if not n.startswith('extension') and n not in ['extension','carriage_stroke','feed_stroke','height']:a[:,k]=np.unwrap(a[:,k])
print('angle range',a[:,4:].min(),a[:,4:].max(),'largest step',np.max(abs(np.diff(a[:,4:],axis=0))))
np.savetxt('results/joints.csv',a,delimiter=',',header=','.join(['time','x','y','z']+names),comments='',fmt='%.10f')
np.savetxt('results/path.csv',heights,delimiter=',',header='t,tree_x,tree_y,lift,saw_x,saw_y,saw_z,hold_z,cutter_z,extension',comments='',fmt='%.7f')
