import csv,math
with open('results/cooling.csv','w') as f:
 w=csv.writer(f);w.writerow('air_C oil_C dirty_loss pumps_kW oil_rejection_kW margin_kW oil_eq_C coolant_specific_min_kW_K air_m3_s gross_kW'.split())
 for amb in [25,35,40,45]:
    for loss in [0,.15,.25,.30,.35,.4]:
        for P in [312,350,370,390]:
            spec=4*3.2*(1-loss)
            # Fans, oil pump and pressure drop allowance
            hyd=4*80*20/600/.83+1200*.35/60/.8
            total=P+hyd
            q=(217+80)/(1.14*1.005*20)
            gross=(P+hyd)/.96+q*650/.60/1000+12
            w.writerow([amb,75,loss,P,spec*(75-amb),spec*(75-amb)-total,amb+total/spec,217/((95-amb)*(1-loss)),q,gross])
with open('results/actuator.csv','w') as f:
 w=csv.writer(f);w.writerow('roll_deg side length_mm lever_mm F_kN MPa'.split())
 for i in range(-50,51):
    a=math.radians(i/10)
    for s in [1,-1]:
        y=.38*s*math.cos(a)-.82*math.sin(a);z=.38*s*math.sin(a)+.82*math.cos(a)
        L=math.hypot(y-.38*s,z-.12);arm=abs(y*(z-.12)-z*(y-.38*s))/L
        F=1.25*44/(2*arm)
        A=math.pi*.10**2/4;B=A-math.pi*.06**2/4
        w.writerow([i/10,s,1000*L,1000*arm,F,(F*.001/.90+.8*A)/B])
