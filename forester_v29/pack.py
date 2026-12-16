from math import pi
boxes=[
 ('engine',1900,-.935,0,2.245,1.695,.985,1.723),
 ('pump_group',1750,-1.085,0,.88,1.64,1.06,.94),
 ('engine_cooling',550,-1.465,0,4.085,.65,1.536,1.88),
 ('fluids_frame',1920,-.865,0,4.075,.48,1.16,1.72)]
for s in [-1,1]:
 for i in [0,1]:
    boxes.append(('ASA'+str(s)+'_'+str(i),125,-1.04,s*(.80 if i==0 else .827),1.18 if i==0 else 2.39,1.078,.435,1.143))
for sign in [-1,1]:
 for j in range(5):
    h=1.41 if j==0 else 1.933
    boxes.append((f'vessel{sign}_{j}',104 if j==0 else 114,-1.72+.244*j,sign*.902,3.01+h/2,.234,.234,h))
# torso mass budget for rear members, original 1347 kg kept including attachments
for sign in [-1,1]:
 boxes.append((f'runner{sign}',350,-1.985,sign*.5,2.68,.12,.12,4.58))
for i,z in enumerate([.49,2.68,4.87]):
 boxes.append((f'cross{i}',149,-1.985,0,z,.12,.88,.12))
for s in [-1,1]:
 for n,(x,z) in enumerate([(x,z) for x in [-1.75,-.3] for z in [.52,1.55]]):
    boxes.append((f'pad{s}_{n}',25,x,.982*s,z,.24,.12,.40))
from math import sin,cos,radians
B0=1.04
H0=1.0121150503260783
D0=2.180174949325351
radius=.14
ax=-B0*sin(radians(70))-(H0-radius)*cos(radians(70))
az=B0*cos(radians(70))-(H0-radius)*sin(radians(70))
boxes.append(('seat',350,ax,0,az,2*radius,1.60,2*radius))
# included in the combined 350 kg budget, no additional point mass
saddles=[('saddle'+str(s),0,ax,s*.38,(.41+az)/2,.16,.12,.41-az) for s in [-1,1]]
