import csv
with open('results/cooling.csv','w') as f:
 w=csv.writer(f);w.writerow('hydraulic_kW jacket_kW CAC_kW dT_K resistance_Pa m3_s face_m_s fan_kW gross_kW reserve_kW oil_lpm'.split())
 for load in (305,365,390,425):
    for rise in (15,20,25):
        for dp in (450,650,950):
            flow=(load+217+80)/(1.14*1.005*rise)
            fan=flow*dp/600
            shaft=load/.96+fan+12
            w.writerow([load,217,80,rise,dp,flow,flow/(1.36*3.04),fan,shaft,459-shaft,60*load/(.85*2*15)])
