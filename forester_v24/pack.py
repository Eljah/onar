# centre x,y,z and size in metres in the pelvis frame
boxes=[
 ('engine',1900,-1.27,0,1.50,1.695,.985,1.723),
 ('pump_group',1750,-1.24,0,2.89,1.64,1.06,.94),
 ('coolers',550,-2.95,0,2.06,.44,1.36,3.04),
 ('fluids_frame',1920,-1.30,0,3.83,.95,1.25,.80)]
for i in range(9):
 h=1.933 if i<7 else 1.41
 boxes.append(('vessel'+str(i),114 if i<7 else 104,-2.285-.27*(i//5),.27*(i%5-(2 if i<5 else 1.5)),.53+h/2,.234,.234,h))
# Reserve previous 550 kg for engine and charge air heat exchangers and support
boxes[2]=('engine_cooling',550,-3.06,0,3.88,.65,1.536,1.88)
for i in range(4):
 boxes.append(('ASA'+str(i),125,-2.95,(i%2-.5)*1.10,.59+.5715+1.165*(i//2),.435,1.078,1.143))
