from layout import parts,shape
from PIL import Image,ImageFont,ImageDraw,ImageColor
import numpy as np,math
def norm(a):return a/np.linalg.norm(a)
def render(rows,k,zoom):
    items,P=parts(rows,k)
    j=np.argmax(rows[:,11])
    ps=[]
    for name,p in items.items():
        if zoom and (not name.startswith('R') or name[1:] in ['Arm','Wrist','Fore','Elbow','Gripper','Shoulder','Foot','Ankle','Tool','Bracket']):continue
        verts,tris=shape(p,j).tessellate(.5,.18)
        ps.append(dict(vertices=[v.toTuple() for v in verts],triangles=tris,color=np.array(ImageColor.getrgb(p.color))/255))
    az,el=(-115,16) if zoom else (-55,12)
    W,H=980,1400
    detail=False
    a,e=math.radians(az),math.radians(el)
    cam=np.array([math.cos(e)*math.cos(a),math.cos(e)*math.sin(a),math.sin(e)])
    right=np.array([-math.sin(a),math.cos(a),0]);up=np.cross(cam,right);mat=np.column_stack([right,up,cam])
    allv=np.concatenate([np.asarray(p['vertices']) for p in ps if not(detail and p['mass_group']=='tree')]);proj=allv@mat
    lo,hi=proj[:,:2].min(0),proj[:,:2].max(0);center=(lo+hi)/2
    top,bottom=120,H-115
    scale=min((W-90)/(hi[0]-lo[0]),(bottom-top-50)/(hi[1]-lo[1]))
    def project(v):
        pp=np.asarray(v)@mat
        return np.column_stack([(pp[:,0]-center[0])*scale+W/2,-(pp[:,1]-center[1])*scale+(top+bottom)/2,pp[:,2]])
    rgb=np.empty((H,W,3),dtype=np.uint8);rgb[:]=[244,247,248]
    zbuf=np.full((H,W),-np.inf,dtype=np.float32)
    light=norm([.9,-1.4,2.4])
    for p in ps:
        vs=np.asarray(p['vertices']);vv=project(vs)
        for face in p['triangles']:
            f=list(face);tri=vv[f];x,y,z=tri[:,0],tri[:,1],tri[:,2]
            den=(y[1]-y[2])*(x[0]-x[2])+(x[2]-x[1])*(y[0]-y[2])
            if abs(den)<1e-8:continue
            xmin=max(140 if detail else 30,int(math.floor(x.min())));xmax=min(W-30,int(math.ceil(x.max())))
            ymin=max(top-10,int(math.floor(y.min())));ymax=min(bottom+12,int(math.ceil(y.max())))
            if xmax<xmin or ymax<ymin:continue
            yy,xx=np.ogrid[ymin:ymax+1,xmin:xmax+1]
            b0=((y[1]-y[2])*(xx-x[2])+(x[2]-x[1])*(yy-y[2]))/den
            b1=((y[2]-y[0])*(xx-x[2])+(x[0]-x[2])*(yy-y[2]))/den
            b2=1-b0-b1;depth=b0*z[0]+b1*z[1]+b2*z[2]
            sl=zbuf[ymin:ymax+1,xmin:xmax+1];mask=(b0>=-1e-6)&(b1>=-1e-6)&(b2>=-1e-6)&(depth>sl)
            if not np.any(mask):continue
            vp=vs[f];nn=np.cross(vp[1]-vp[0],vp[2]-vp[0]);ln=np.linalg.norm(nn)
            shade=.56+.44*max(0,float(np.dot(nn/ln,light))) if ln else .8
            color=np.asarray(p['color'])*255*shade
            rgb[ymin:ymax+1,xmin:xmax+1][mask]=color.astype(np.uint8);sl[mask]=depth[mask]
    im=Image.fromarray(rgb);d=ImageDraw.Draw(im)
    return im
data=np.loadtxt('results/poses.csv',delimiter=',',skiprows=1)
canvas=Image.new('RGB',(2940,1400),'#f4f7f8')
for i,(k,title,sub) in enumerate([(0,'01   Подход','Шаг 2,50 м   /   подъём стопы 0,12 м'),(1,'02   Отход','Ствол 16,4 м   /   удержание двумя руками'),(0,'03   Правая нога','Увеличено   /   продольные приводы')]):
    im=render(data[data[:,0]==k],k,i==2)
    draw=ImageDraw.Draw(im)
    for y,t,size in [(32,title,48),(1290,sub,34)]:
        draw.text((44,y),t,fill='#173c48',font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',size))
    draw.line((0,114,980,114),fill='#137976',width=4)
    canvas.paste(im,(980*i,0))
canvas.resize((2100,1000),Image.Resampling.LANCZOS).save('cad/preview.png')
