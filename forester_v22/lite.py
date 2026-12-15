from gearing import *
import csv
def steel(v):return v*7850
with open('results/light.csv','w') as file:
 w=csv.writer(file,lineterminator='\n')
 w.writerow(['bore_radius_mm','OD_mm','mass_kg','shear_MPa','hoop_MPa','saved_kg'])
 for r in [.0,.06,.075,.08]:
    for d in [.24,.232,.226]:
        saved=steel(pi*(r*r*.665+4*1.070*(.120**2-(d/2)**2)))
        hoop=32*((d/2)**2+.095**2)/((d/2)**2-.095**2)
        tau=1.25*300e3*.11*2/(pi*(.11**4-r**4))*1e-6
        w.writerow([r*1000,d*1000,1428.675-saved,tau,hoop,saved])
