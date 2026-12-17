import pandas as pd, numpy as np
K='/home/claude/407canim/kayitlar/'
ds=[pd.read_csv(K+'2026-12-17/62a7ba76-surus_20261217_235042_kisa_surus_yurttan_misbasaka.csv'),
    pd.read_csv(K+'2026-12-18/surus_20261218_002013_dominos_yurt_sicak.csv')]
for i,x in enumerate(ds): x['surus']=i+1
d=pd.concat(ds,ignore_index=True)
d=d[d.C7_ham_hex.notna()].copy()
B=np.array([[int(h[i:i+2],16) for i in range(4,36,2)] for h in d.C7_ham_hex])
for j in range(16): d[f'b{j+1}']=B[:,j]
run=d[d.C0_ENGINE_SPEED_rpm>600]
num=run.select_dtypes('number').drop(columns=['saniye','yeniden_baglanma','surus']+[f'b{j+1}' for j in range(16)],errors='ignore')
num=num.loc[:,num.std()>0]
print('running rows',len(run))
for j in [2,3,4,5,6,7,8,11,14]:
    x=run[f'b{j}'].values.astype(float)
    cs=num.apply(lambda c: np.corrcoef(x[c.notna().values],c.dropna())[0,1] if c.notna().sum()>20 and np.std(x[c.notna().values])>0 else np.nan)
    top=cs.abs().sort_values(ascending=False).head(4)
    print(f'b{j}: range {x.min():.0f}-{x.max():.0f}', '; '.join(f'{k}={cs[k]:+.3f}' for k in top.index))
# scaling fits
def fit(b,col):
    r=run[[b,col]].dropna(); a,c=np.polyfit(r[b],r[col],1); res=(r[col]-(a*r[b]+c)).abs().max(); return a,c,res
for b,col in [('b1','C0_ENGINE_SPEED_rpm'),('b10','C4_VEHICLE_SPEED_kmh'),('b5','C6_ACCELERATOR_PEDAL_POSITION_pct'),('b2','C0_BATTERY_VOLTAGE_V'),('b4','C6_IGNITION_POSITIVE_VOLTAGE_V'),('b2','C6_IGNITION_POSITIVE_VOLTAGE_V'),('b4','C0_BATTERY_VOLTAGE_V')]:
    print(b,col,'slope %.4f intercept %.2f maxerr %.2f'%fit(b,col))
print(pd.crosstab(run.b11, run.C4_GEARBOX_RATIO))
print(pd.crosstab(run.b11, run.C3_GEAR))
for f in ['b12','b13','b15']:
    print(f, run.groupby(f)[['C4_VEHICLE_SPEED_kmh','C6_ACCELERATOR_PEDAL_POSITION_pct','C0_ENGINE_SPEED_rpm','C0_COOLANT_TEMPERATURE_C']].mean().round(1).to_string())
