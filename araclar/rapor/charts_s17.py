import pandas as pd, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from scipy.ndimage import median_filter
plt.rcParams.update({'font.family':'Carlito','font.size':11,'axes.spines.top':False,'axes.spines.right':False,'axes.grid':True,'grid.color':'#e6e6e6','grid.linewidth':.6,'axes.axisbelow':True,'axes.edgecolor':'#888','xtick.color':'#555','ytick.color':'#555','axes.labelcolor':'#333','axes.titlesize':12,'axes.titleweight':'bold','axes.titlelocation':'left','legend.frameon':False,'legend.fontsize':9.5})
B,O,G,GR,R='#2a6fdb','#e07b28','#2e9e6a','#9aa0a6','#c0392b'
d=pd.read_csv('surus.csv'); m=d.saniye/60
out='/home/claude/rapor/fig2/'
def save(f,n): f.tight_layout(); f.savefig(out+n+'.png',dpi=150); plt.close(f)
marks=d.dropna(subset=['rehber_adimi'])[['saniye','rehber_adimi']]
# 1 mars
s=d[d.saniye<60]
f,a=plt.subplots(2,1,figsize=(9,5.2),sharex=True,gridspec_kw={'height_ratios':[2,1]})
a[0].plot(s.saniye,s.C0_ENGINE_SPEED_rpm,color=B,lw=2,label='Devir (rpm)')
a[0].plot(s.saniye,s.CC_MEASURED_FUEL_PRESSURE_bar,color=O,lw=2,label='Ray basıncı ölçülen (bar)')
a[0].plot(s.saniye,s.CC_REFERENCE_FUEL_PRESSURE_bar,color=O,lw=1.2,ls='--',label='Ray basıncı istenen (bar)')
a[0].legend(loc='center right'); a[0].set_title('Marş anı: motor ~2 sn\'de çalıştı')
a[1].plot(s.saniye,s.C0_BATTERY_VOLTAGE_V,color=G,lw=2,label='Akü'); a[1].plot(s.saniye,s.C6_IGNITION_POSITIVE_VOLTAGE_V,color=GR,lw=1.5,label='Kontak +')
a[1].set_ylabel('Volt'); a[1].set_xlabel('kayıt başından saniye'); a[1].legend(loc='lower right',ncol=2)
for x in a: x.axvspan(15.1,17.6,color=GR,alpha=.2)
save(f,'mars')
# 2 isinma
f,a=plt.subplots(2,1,figsize=(9,6),sharex=True,gridspec_kw={'height_ratios':[2,1]})
a[0].plot(m,d.C0_COOLANT_TEMPERATURE_C,color=B,lw=2,label='Su'); a[0].plot(m,d.C6_FUEL_TEMPERATURE_C,color=O,lw=2,label='Yakıt'); a[0].plot(m,d.C0_INLET_MANIFOLD_AIR_TEMPERATURE_C,color=G,lw=1.5,label='Emme manifoldu havası')
a[0].axvspan(15.15/60,196.8/60,color=GR,alpha=.25); a[0].text(0.35,60,'C7 b15 = 1\n(182 sn)',fontsize=10,color='#444')
a[0].set_ylabel('°C'); a[0].legend(loc='center right'); a[0].set_title('Isınma eğrileri')
i=d[(d.C4_VEHICLE_SPEED_kmh==0)&(d.C6_ACCELERATOR_PEDAL_POSITION_pct==0)&(d.C0_ENGINE_SPEED_rpm>600)&(d.C0_ENGINE_SPEED_rpm<1000)]
a[1].scatter(i.saniye/60,i.C0_ENGINE_SPEED_rpm,s=8,color=B); a[1].set_ylabel('Rölanti rpm'); a[1].set_xlabel('dakika'); a[1].set_ylim(700,950)
save(f,'isinma')
# 3 testler
s=d[(d.saniye>75)&(d.saniye<215)]
f,a=plt.subplots(3,1,figsize=(9,6.5),sharex=True,gridspec_kw={'height_ratios':[2,1,1]})
a[0].plot(s.saniye,s.C0_ENGINE_SPEED_rpm,color=B,lw=2); a[0].set_ylabel('Devir'); a[0].set_title('Rehber adımları 7-11: rölanti, vites kolu, 2000 rpm, direksiyon')
a[1].step(s.saniye,s.C3_GEAR,color=O,lw=2,where='post'); a[1].set_ylabel('Vites (motor beyni)'); a[1].set_yticks([0,1])
a[2].step(s.saniye,s.C7_TAHMIN_ROLANTI_DUZELTME_HAM,color=G,lw=2,where='post'); a[2].set_ylabel('C7 b6'); a[2].set_xlabel('kayıt başından saniye')
for _,r in marks[(marks.saniye>75)&(marks.saniye<215)].iterrows():
    for x in a: x.axvline(r.saniye,color='#555',ls=':',lw=1)
    a[0].text(r.saniye+1,2250,f'adım {int(r.rehber_adimi)}',fontsize=9,color='#444')
a[0].set_ylim(600,2450)
save(f,'testler')
# 4 surus
f,a=plt.subplots(3,1,figsize=(9,6.8),sharex=True)
a[0].plot(m,d.C4_VEHICLE_SPEED_kmh,color=B,lw=1.4); a[0].set_ylabel('km/h'); a[0].set_title('Sürüş profili')
a[1].plot(m,d.C0_ENGINE_SPEED_rpm,color=O,lw=1.2); a[1].set_ylabel('rpm')
a[2].plot(m,d.C6_ACCELERATOR_PEDAL_POSITION_pct,color=G,lw=1.2); a[2].set_ylabel('Pedal %'); a[2].set_xlabel('dakika')
save(f,'surus')
# 5 turbo
r=d[d.C0_ENGINE_SPEED_rpm>600]
f,a=plt.subplots(1,1,figsize=(9,4))
a.plot(r.saniye/60,r.C0_TURBO_PRESSURE_REFERENCE_VALUE_mbar,color=O,lw=1.2,label='İstenen')
a.plot(r.saniye/60,r.C0_TURBO_PRESSURE_mbar,color=B,lw=1.6,label='Ölçülen')
a.axhline(895,color=GR,ls='--',lw=1); a.text(0.2,915,'atmosfer ~895 mbar',fontsize=9,color='#555')
a.set_ylabel('mbar (mutlak)'); a.set_xlabel('dakika'); a.legend(loc='upper right'); a.set_title('Turbo basıncı: istenen ve ölçülen')
save(f,'turbo')
r=r.copy(); r['pb']=pd.cut(r.C6_ACCELERATOR_PEDAL_POSITION_pct,[-1,1,20,40,60,100],labels=['0','1-20','20-40','40-60','60-100'])
g=r.groupby('pb',observed=True).agg(ist=('C0_TURBO_PRESSURE_REFERENCE_VALUE_mbar','median'),olc=('C0_TURBO_PRESSURE_mbar','median'),sol=('C3_OPENING_CYCLIC_RATIO_TURBO_PRESSURE_SOLENOID_pct','median'))
f,a=plt.subplots(1,2,figsize=(9,3.6))
x=np.arange(len(g)); a[0].bar(x-0.2,g.ist,0.38,color=O,label='İstenen'); a[0].bar(x+0.2,g.olc,0.38,color=B,label='Ölçülen')
a[0].set_xticks(x,g.index); a[0].set_xlabel('Pedal %'); a[0].set_ylabel('mbar (ortanca)'); a[0].legend(); a[0].set_title('Pedala göre turbo basıncı')
a[1].bar(x,g.sol,0.6,color=GR); a[1].set_xticks(x,g.index); a[1].set_xlabel('Pedal %'); a[1].set_ylabel('%'); a[1].set_title('Turbo solenoid komutu'); a[1].set_ylim(0,105)
for i,v in enumerate(g.sol): a[1].text(i,v+2,f'{v:.0f}',ha='center',fontsize=9)
save(f,'turbo_pedal')
# 6 ray
rr=r[r.CC_REFERENCE_FUEL_PRESSURE_bar>0]
f,a=plt.subplots(1,2,figsize=(9,3.8))
a[0].scatter(rr.CC_REFERENCE_FUEL_PRESSURE_bar,rr.CC_MEASURED_FUEL_PRESSURE_bar,s=6,color=B,alpha=.6); a[0].plot([250,1000],[250,1000],color=GR,ls='--',lw=1)
a[0].set_xlabel('İstenen ray basıncı (bar)'); a[0].set_ylabel('Ölçülen (bar)'); a[0].set_title('Yakıt rayı takibi')
e=rr.CC_MEASURED_FUEL_PRESSURE_bar-rr.CC_REFERENCE_FUEL_PRESSURE_bar
a[1].hist(e.clip(-80,80),bins=40,color=B); a[1].set_xlabel('Ölçülen - istenen (bar)'); a[1].set_ylabel('satır'); a[1].set_title('Fark dağılımı')
save(f,'ray')
# 7 enj
cols=['C8_CYLINDER_INJECTOR_%d_FLOW_CORRECTION_pct'%k for k in [1,2,3,4]]
e=d[['saniye']+cols].dropna(); e=e[(e[cols]>0).all(axis=1)]
f,a=plt.subplots(1,1,figsize=(9,3.6))
for k,c,col in zip([1,2,3,4],cols,[B,O,G,GR]): a.plot(e.saniye/60,e[c].rolling(5,center=True).median(),color=col,lw=1.6,label=f'{k}. silindir')
a.set_ylabel('%'); a.set_xlabel('dakika'); a.legend(ncol=4,loc='upper center'); a.set_title('Enjektör debi düzeltmeleri (5 ölçümlük ortanca)')
save(f,'enj')
# 8 gps
f,a=plt.subplots(2,1,figsize=(9,5),sharex=True)
a[0].plot(m,d.gps_rakim_m,color=G,lw=1.6); a[0].set_ylabel('Rakım (m)'); a[0].set_title('Telefon sensörleri')
a[1].plot(m,d.C4_VEHICLE_SPEED_kmh,color=B,lw=1.4,label='Motor beyni hızı'); a[1].plot(m,d.gps_hiz_kmh,color=O,lw=1,label='GPS hızı'); a[1].set_ylabel('km/h'); a[1].set_xlabel('dakika'); a[1].legend()
save(f,'gps')
# 9 spectrogram
S=np.load('S.npy'); fr=np.load('f.npy'); t=np.load('t.npy')
mf=fr<=4000; L=10*np.log10(S[mf][:,::3]+1e-12)
f,a=plt.subplots(2,1,figsize=(9,6),sharex=True,gridspec_kw={'height_ratios':[3,1]})
a[0].pcolormesh(t[::3]/60,fr[mf],L,shading='auto',vmin=np.percentile(L,25),vmax=np.percentile(L,99.7),cmap='magma',rasterized=True); a[0].set_ylabel('Hz'); a[0].set_title('Ses spektrogramı (0-4 kHz)'); a[0].grid(False)
a[1].plot(d.ses_kaydi_sn/60,d.C0_ENGINE_SPEED_rpm,color=B,lw=1); a[1].set_ylabel('rpm'); a[1].set_xlabel('dakika')
save(f,'spek')
# 10 ses
b=pd.read_csv('band.csv'); st=b.C4_VEHICLE_SPEED_kmh<1
f,a=plt.subplots(1,1,figsize=(9,3.6))
a.scatter(b.t[st]/60,b.b1000_2500[st],s=7,color=B,label='Araç dururken'); a.scatter(b.t[~st]/60,b.b1000_2500[~st],s=7,color=GR,label='Seyirde')
a.axvline(10,color='#555',ls=':',lw=1); a.set_ylabel('1-2,5 kHz seviye (dB)'); a.set_xlabel('dakika'); a.legend(); a.set_title('Tiz bant ses seviyesi')
save(f,'ses')
