import csv,math
def read(file):
    with open('results/'+file+'.csv') as f:return list(csv.DictReader(f))
contacts=read('contacts')
assert len(set((r['id'],r['carry']) for r in contacts))==20
summary=read('summary')
assert len(summary)==20
with open('results/verdict.csv','w') as out:
 w=csv.writer(out,lineterminator='\n')
 w.writerow('id carry checks extra_contact centered_mm shift_minus75_mm crown_angle_deg'.split())
 for s in summary:
    i,k=int(s['id']),int(s['carry'])
    if s['fail']=='IK':
        w.writerow([i,k,'IK','not_checked','','','']);continue
    checks=[s['fail']] if s['fail']!='ok' else []
    new=[h for h in contacts if h['id']==s['id'] and h['carry']==s['carry'] and h['new']=='1']
    if new:checks.append('intersection' if any(float(h['volume_cm3'])>0 for h in new) else 'inspect')
    margin=1.5*math.cos(math.radians(float(s['bank'])))-max(float(s['yMax'])-.075,.075-float(s['yMin']))
    allowed=math.degrees(math.asin(float(s['crownMargin'])/9.512)) if k and s['treeRoll'] and s['bank']==s['tilt'] else ''
    w.writerow([i,k,'+'.join(checks) or 'pass',' '.join(h['A']+'-'+h['B'] for h in new),round(float(s['centeredMargin'])*1000,1),round(margin*1000,1),round(allowed,3) if allowed else ''])
