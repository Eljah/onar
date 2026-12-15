# centre x,y,z and size in metres in the pelvis frame
boxes=[
 ('engine',1900,-1.27,0,1.50,1.695,.985,1.723),
 ('pump_group',1750,-1.24,0,2.89,1.64,1.06,.94),
 ('coolers',550,-2.95,0,2.06,.44,1.36,3.04),
 ('fluids_frame',1920,-1.30,0,3.83,.95,1.25,.80)]
for i in range(9):
 h=1.933 if i<7 else 1.41
 boxes.append(('vessel'+str(i),114 if i<7 else 104,-2.285-.27*(i//5),.27*(i%5-(2 if i<5 else 2)),.53+h/2,.234,.234,h))
boxes.append(("vessel9",114,-2.555,.54,1.4965,.234,.234,1.933))
# Reserve previous 550 kg for engine and charge air heat exchangers and support
boxes[2]=('engine_cooling',550,-3.06,0,4.01,.65,1.536,1.88)
for i in range(4):
 boxes.append(('ASA'+str(i),125,-2.95,(i%2-.5)*1.10,.51+.5715+1.355*(i//2),.435,1.078,1.143))

# trial welded protection, 2 rails, four transverse members and 8 side ties
members=[]
for sign in [-1,1]:
 members.append(('runner'+str(sign),-3.72,sign*.945,2.48,.26,.14,4.4,2,.010))
 for i,z in enumerate([.4,1.76,3.12,4.48]):
    members.append((f'tie{sign}_{i}',-2.745,sign*.945,z,1.69,.12,.16,0,.008))
for i,z in enumerate([.4,1.76,3.12,4.48]):
 members.append(('beam'+str(i),-3.72,0,z,.22,1.75,.14,1,.010))
def kg(row):
 dims=row[4:7];axis=row[7];t=row[8]
 a,b=[d for i,d in enumerate(dims) if i!=axis]
 return 7850*dims[axis]*(a*b-(a-2*t)*(b-2*t))
boxes += [(row[0],kg(row),*row[1:7]) for row in members]
