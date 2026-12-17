from study import *
rows=[]
for x in [-3.15,-3.25,-3.30,-3.35,-3.40,-3.45,-3.50]:
 for y in [-2.28,-2.38,-2.48]:
    r=calc(.5,x,y);s=stats(r)
    rows.append([x,y,*s])
    print(x,y,round(s[0],4),round(s[2],4),round(max(r['loads'][(r['clock']>=0)&(r['clock']<=84),0]),3))
save('anchors',rows,'x1,x2,midUse,cycleUse,reach,elbowHeight,tiltTorque,tiltSeat,handForce,brakeMoment,seatGap')
