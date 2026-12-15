# centre x,y,z and size in metres in the pelvis frame
boxes=[
 ('engine',1900,-1.27,0,1.50,1.695,.985,1.723),
 ('pump_group',1750,-1.24,0,2.89,1.64,1.06,.94),
 ('coolers',550,-2.42,0,2.06,.44,1.36,3.04),
 ('fluids_frame',1920,.12,0,2.96,.95,1.25,.80)]
for i in range(9):
 h=1.933 if i<7 else 1.41
 boxes.append(('vessel'+str(i),114 if i<7 else 104,-.27+.27*(i//3),.27*(i%3-1),.53+h/2,.234,.234,h))
