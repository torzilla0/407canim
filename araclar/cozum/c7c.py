exec(open('c7b.py').read().split('print(\'running rows\'')[0])
r=run.copy()
r['ped0']=(r.C6_ACCELERATOR_PEDAL_POSITION_pct==0).astype(int)
print('b12==b13', (r.b12==r.b13).mean(), ' b12 vs ped0 agree', (r.b12==r.ped0).mean())
print(pd.crosstab(r.b12,r.ped0))
r['dv']=r.groupby('surus').C4_VEHICLE_SPEED_kmh.diff()
print('b15 dv mean', r.groupby('b15').dv.mean().round(2).to_dict(), 'counts', r.b15.value_counts().to_dict())
print('b15 vs gear0', pd.crosstab(r.b15, r.C3_GEAR))
fl=r.C8_MEASURED_INJECTED_FLOW_mgstroke
print('b11 vs inj flow', r.groupby('b11').agg(inj=('C8_MEASURED_INJECTED_FLOW_mgstroke','mean'),ped=('C6_ACCELERATOR_PEDAL_POSITION_pct','mean'),spd=('C4_VEHICLE_SPEED_kmh','mean'),rpm=('C0_ENGINE_SPEED_rpm','mean')).round(1).to_string())
print(r[['b11','C6_ACCELERATOR_PEDAL_POSITION_pct','C4_VEHICLE_SPEED_kmh','C0_ENGINE_SPEED_rpm','C3_GEAR','b12']].groupby(['b11','b12']).size())
for b in ['b3','b5']:
    s=r[r.C6_ACCELERATOR_PEDAL_POSITION_pct>0]
    a,c=np.polyfit(s[b],s.C6_ACCELERATOR_PEDAL_POSITION_pct,1); print(b,'pedal fit',round(a,3),round(c,1),'b at pedal0',r[r.ped0==1][b].describe()[['min','max','mean']].round(1).tolist(),'b at pedal>95',r[r.C6_ACCELERATOR_PEDAL_POSITION_pct>95][b].tolist())
print('b6 nonzero rows', (r.b6>0).sum(), r[r.b6>0][['b6','C4_VEHICLE_SPEED_kmh','C0_ENGINE_SPEED_rpm','C6_ACCELERATOR_PEDAL_POSITION_pct','C0_COOLANT_TEMPERATURE_C']].describe().round(1).loc[['mean','min','max']].to_string())
print('b6 vs speed0', r.groupby(r.C4_VEHICLE_SPEED_kmh==0).b6.mean())
print('b8 values', r.b8.value_counts().head(8).to_dict()); print(r.groupby(r.b8==255)[['C0_ENGINE_SPEED_rpm','C4_VEHICLE_SPEED_kmh','C6_ACCELERATOR_PEDAL_POSITION_pct']].mean().round(1))
s=r[r.b8<255]; print('b8<255 corr', s[['b8','C0_ENGINE_SPEED_rpm','C4_VEHICLE_SPEED_kmh','C0_COOLANT_TEMPERATURE_C','C3_GEAR','C6_ACCELERATOR_PEDAL_POSITION_pct']].corr().b8.round(2).to_dict())
for b,col in [('b7','CC_MEASURED_FUEL_PRESSURE_bar'),('b14','C3_EXHAUST_GAS_RECYCLING_VALVE_POSITION_SETTING_pct'),('b1','CC_RPM_ENGINE_B')]:
    a,c=np.polyfit(r[b],r[col],1); print(b,col,round(a,3),round(c,1))
print('b1*32 - C0 rpm median abs', (r.b1*32-r.C0_ENGINE_SPEED_rpm).abs().median(), 'idle b1', r[r.ped0==1].b1.mode().tolist())
print('b2 b4 diff', (r.b2-r.b4).describe().round(1).to_dict())
