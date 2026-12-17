import pandas as pd, numpy as np, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
for f in ['/usr/share/fonts/truetype/crosextra/Carlito-Regular.ttf','/usr/share/fonts/truetype/crosextra/Carlito-Bold.ttf']:
    fm.fontManager.addfont(f)
BLUE,ORANGE,AQUA,YELLOW,MAG,GREEN,VIOLET,RED='#257de0','#f47230','#00b894','#f2a600','#ee7fac','#008a17','#6a4ce2','#ec4647'
TXT,TXT2,GRID='#191919','#666666','#e6e6e6'
plt.rcParams.update({'font.family':'Carlito','font.size':9.5,'axes.edgecolor':'#bbbbbb','axes.labelcolor':TXT2,
 'xtick.color':TXT2,'ytick.color':TXT2,'axes.grid':True,'grid.color':GRID,'grid.linewidth':0.6,'axes.axisbelow':True,
 'axes.spines.top':False,'axes.spines.right':False,'lines.linewidth':1.5,'legend.frameon':False,'axes.titlesize':10.5,
 'axes.titleweight':'bold','axes.titlelocation':'left','axes.titlecolor':TXT,'figure.dpi':100,'savefig.dpi':200})
K='/home/claude/407canim/kayitlar/'
d1=pd.read_csv(K+'2026-12-17/62a7ba76-surus_20261217_235042_kisa_surus_yurttan_misbasaka.csv')
d2=pd.read_csv(K+'2026-12-18/surus_20261218_002013_dominos_yurt_sicak.csv')
for d in (d1,d2): d['dk']=d.saniye/60
W=6.9
def save(fig,n): fig.savefig(f'fig/{n}.png',bbox_inches='tight',facecolor='white'); plt.close(fig)
def endlabel(ax,x,y,t,c=TXT,dy=0):
    ax.annotate(t,(x,y),xytext=(4,dy),textcoords='offset points',va='center',fontsize=8.5,color=c)

# 1 timeline
ev=[('17.12 18:51','Tarama 1 (standart OBD)','tarama'),('17.12 19:22','Tarama 2 (ilk PSA taraması)','tarama'),
    ('17.12 19:25','2 kayıt denemesi (boş kaldı)','hata'),('17.12 23:44','CAN testi (CAN ERROR)','test'),
    ('17.12 23:47','Tarama 3 "rölanti" (kısmi)','tarama'),('17.12 23:50','Sürüş 1: yurt → Mısbaşak (4 dk 49 sn)','surus'),
    ('18.12 00:00','Tarama 4 "deneme"','tarama'),('18.12 00:20','Sürüş 2: sıcak marş, Domino\'s → yurt (6 dk 7 sn)','surus'),
    ('18.12 00:35','Turbo testi (uygulama hatası, komut gitmedi)','hata')]
col={'tarama':BLUE,'surus':ORANGE,'test':VIOLET,'hata':'#999999'}
mk={'tarama':'o','surus':'s','test':'D','hata':'x'}
fig,ax=plt.subplots(figsize=(W,3.4))
t=[pd.Timestamp('2026-'+e[0][3:5]+'-'+e[0][:2]+' '+e[0][6:]) for e in ev]
for i,(e,ti) in enumerate(zip(ev,t)):
    y=len(ev)-i
    ax.scatter([ti],[y],s=46,color=col[e[2]],marker=mk[e[2]],zorder=3,linewidths=1.6 if e[2]=='hata' else 0)
    ax.annotate(e[0][6:]+'  '+e[1],(ti,y),xytext=(7,0),textcoords='offset points',va='center',fontsize=8.5,color=TXT)
ax.set_yticks([]); ax.spines['left'].set_visible(False); ax.grid(axis='y',visible=False)
ax.set_xlim(pd.Timestamp('2026-12-17 18:30'),pd.Timestamp('2026-12-18 03:15'))
ax.xaxis.set_major_locator(matplotlib.dates.HourLocator(byhour=[19,21,23,1]))
ax.xaxis.set_major_formatter(matplotlib.dates.DateFormatter('%d.%m %H:%M'))
ax.set_title('Ölçüm oturumları (17-18 Aralık 2026)')
from matplotlib.lines import Line2D
ax.legend([Line2D([],[],marker=mk[k],color=col[k],ls='',markersize=6) for k in ['tarama','surus','test','hata']],
          ['Tam tarama','Sürüş kaydı','Bağlantı testi','Başarısız deneme'],loc='lower left',ncol=4,fontsize=8.5,bbox_to_anchor=(0,-0.28))
save(fig,'01_zaman')

# 2 drive overview small multiples (both drives)
def overview(d,name,title):
    fig,axs=plt.subplots(4,1,figsize=(W,5.4),sharex=True)
    spec=[('C4_VEHICLE_SPEED_kmh','Hız (km/h)',BLUE),('C0_ENGINE_SPEED_rpm','Devir (rpm)',BLUE),
          ('C6_ACCELERATOR_PEDAL_POSITION_pct','Gaz pedalı (%)',BLUE),('C0_COOLANT_TEMPERATURE_C','Su sıcaklığı (°C)',BLUE)]
    for ax,(c,l,cl) in zip(axs,spec):
        s=d[['dk',c]].dropna(); ax.plot(s.dk,s[c],color=cl); ax.set_ylabel(l,fontsize=8.5)
        m=s[c].idxmax()
        if c!='C0_COOLANT_TEMPERATURE_C':
            ax.set_ylim(top=s[c].max()*1.3)
            ax.annotate(f'en fazla {s[c].max():.0f}',(s.dk[m],s[c][m]),xytext=(5,3),textcoords='offset points',fontsize=8,color=TXT2,va='bottom')
    axs[0].set_title(title); axs[-1].set_xlabel('Kayıt süresi (dakika)')
    fig.align_ylabels(axs); save(fig,name)
overview(d1,'02_surus1','Sürüş 1 (17.12 23:50, motor ısınıyor): hız, devir, pedal, su sıcaklığı')
overview(d2,'03_surus2','Sürüş 2 (18.12 00:20, sıcak marş dahil): hız, devir, pedal, su sıcaklığı')

# 4 turbo requested vs measured over time (both drives)
fig,axs=plt.subplots(2,1,figsize=(W,4.6),sharey=True)
for ax,d,tt in [(axs[0],d1,'Sürüş 1'),(axs[1],d2,'Sürüş 2')]:
    s=d[d.C0_ENGINE_SPEED_rpm>0]
    ax.plot(s.dk,s.C0_TURBO_PRESSURE_REFERENCE_VALUE_mbar,color=ORANGE,label='Beynin istediği basınç')
    ax.plot(s.dk,s.C0_TURBO_PRESSURE_mbar,color=BLUE,label='Ölçülen basınç')
    ax.axhline(894.6,color=TXT2,lw=0.9,ls='--'); ax.annotate('atmosfer 895 mbar',(s.dk.min(),894.6),xytext=(2,-9),textcoords='offset points',fontsize=8,color=TXT2)
    ax.set_title(f'{tt}: turbo basıncı, istenen ve ölçülen'); ax.set_ylabel('mbar (mutlak)')
    ax.set_ylim(700,2400)
axs[0].legend(loc='upper right',fontsize=8.5); axs[1].set_xlabel('Kayıt süresi (dakika)')
fig.tight_layout(); save(fig,'04_turbo_zaman')

# 5 scatter requested vs measured boost
fig,ax=plt.subplots(figsize=(W*0.62,3.6))
for d,c,l in [(d1,BLUE,'Sürüş 1'),(d2,ORANGE,'Sürüş 2')]:
    s=d[d.C0_ENGINE_SPEED_rpm>0]
    ax.scatter(s.C0_TURBO_PRESSURE_REFERENCE_VALUE_mbar,s.C0_TURBO_PRESSURE_mbar,s=14,color=c,alpha=.75,label=l,edgecolors='white',linewidths=0.4)
ax.plot([850,2300],[850,2300],color=TXT2,lw=0.9,ls='--'); ax.annotate('istenen = ölçülen',(1500,1500),xytext=(4,-10),textcoords='offset points',fontsize=8,color=TXT2,rotation=0)
ax.set_xlabel('İstenen turbo basıncı (mbar)'); ax.set_ylabel('Ölçülen (mbar)'); ax.set_xlim(850,2300); ax.set_ylim(800,2300)
ax.set_title('Her nokta bir okuma'); ax.legend(loc='upper left',fontsize=8.5)
save(fig,'05_turbo_dagilim')

# 6 turbo position reference vs copy (drive2)
fig,ax=plt.subplots(figsize=(W,2.6))
s=d2
ax.plot(s.dk,s.C3_TURBO_POSITION_REFERENCE_VALUE_pct,color=ORANGE,label='İstenen konum')
ax.plot(s.dk,s.C3_TURBO_POSITION_REPEAT_pct,color=BLUE,label='Konum kopyası (geri bildirim)')
ax.annotate('motor kapalı',(0.05,3),fontsize=8,color=TXT2)
ax.annotate('kopya hep %10,54',(s.dk.max()*0.55,10.54),xytext=(0,-11),textcoords='offset points',fontsize=8.5,color=TXT)
ax.set_ylabel('%'); ax.set_xlabel('Kayıt süresi (dakika)'); ax.set_ylim(-5,108)
ax.set_title('Sürüş 2: turbo kanat konumu, istenen ve geri bildirim'); ax.legend(loc='center right',fontsize=8.5,bbox_to_anchor=(1,0.62))
save(fig,'06_turbo_konum')

# 7 air: measured air vs NA theoretical at displayed MAP
fig,axs=plt.subplots(1,2,figsize=(W,3.2))
ax=axs[0]
for d,c,l in [(d1,BLUE,'Sürüş 1'),(d2,ORANGE,'Sürüş 2')]:
    s=d[d.C0_ENGINE_SPEED_rpm>600]
    ax.scatter(s.C0_ENGINE_SPEED_rpm,s.CC_MEASURED_AIR_FLOW_mgstroke,s=12,color=c,alpha=.75,label=l,edgecolors='white',linewidths=0.4)
ax.axhspan(470,550,color='#dddddd',alpha=.5,lw=0); ax.annotate('turbosuz motorun alabileceği bölge',(720,560),fontsize=8,color=TXT2,va='bottom')
ax.set_xlabel('Devir (rpm)'); ax.set_ylabel('Ölçülen hava (mg/strok)'); ax.set_title('Hava miktarı devirle'); ax.legend(loc='lower right',fontsize=8)
ax.set_ylim(200,620)
ax=axs[1]
for d,c in [(d1,BLUE),(d2,ORANGE)]:
    s=d[d.C0_ENGINE_SPEED_rpm>600].copy()
    T=s.C0_INLET_MANIFOLD_AIR_TEMPERATURE_C+273.15
    th=0.49925e-3*(s.C0_TURBO_PRESSURE_mbar*100)/(287*T)*1e6
    ax.hist(s.CC_MEASURED_AIR_FLOW_mgstroke/th*100,bins=np.arange(40,101,4),color=c,alpha=.6,edgecolor='white')
ax.axvline(100,color=TXT2,lw=1,ls='--'); ax.annotate('%100 sınırı:\ngösterilen basınçta\nalınabilecek\nen fazla hava',(102,30),ha='left',fontsize=8,color=TXT2)
ax.set_xlabel('Ölçülen hava / gösterilen basınçta alınabilecek hava (%)'); ax.set_ylabel('Okuma sayısı'); ax.set_title('Basınç ve hava sensörü uyumu')
ax.set_xlim(40,128)
fig.tight_layout(); save(fig,'07_hava')

# 8 rail
fig,ax=plt.subplots(figsize=(W*0.62,3.3))
for d,c,l in [(d1,BLUE,'Sürüş 1'),(d2,ORANGE,'Sürüş 2')]:
    s=d[(d.CC_REFERENCE_FUEL_PRESSURE_bar>0)&(d.C0_ENGINE_SPEED_rpm>0)]
    ax.scatter(s.CC_REFERENCE_FUEL_PRESSURE_bar,s.CC_MEASURED_FUEL_PRESSURE_bar,s=12,color=c,alpha=.75,label=l,edgecolors='white',linewidths=0.4)
ax.plot([200,1000],[200,1000],color=TXT2,lw=0.9,ls='--')
ax.set_xlabel('İstenen ray basıncı (bar)'); ax.set_ylabel('Ölçülen (bar)'); ax.set_title('Yakıt rayı: istenen ve ölçülen'); ax.legend(loc='upper left',fontsize=8.5)
save(fig,'08_ray')

# 9 cranking zoom drive2
z=d2[d2.saniye<=45]
fig,axs=plt.subplots(3,1,figsize=(W,4.3),sharex=True)
axs[0].plot(z.saniye,z.C0_BATTERY_VOLTAGE_V,color=BLUE,marker='o',ms=3,label='Akü (C0)')
axs[0].plot(z.saniye,z.C6_IGNITION_POSITIVE_VOLTAGE_V,color=ORANGE,marker='o',ms=3,label='Kontak beslemesi (C6)')
axs[0].set_ylabel('Volt'); axs[0].legend(loc='lower right',fontsize=8,ncol=2)
axs[0].annotate('marşta 9,49 V',(14.25,9.49),xytext=(6,0),textcoords='offset points',fontsize=8,color=TXT,va='center')
axs[1].plot(z.saniye,z.CC_MEASURED_FUEL_PRESSURE_bar,color=BLUE,marker='o',ms=3); axs[1].set_ylabel('Ray (bar)')
axs[1].annotate('39 bar → 282 bar',(14.25,39),xytext=(6,4),textcoords='offset points',fontsize=8,color=TXT)
axs[2].plot(z.saniye,z.C0_ENGINE_SPEED_rpm,color=BLUE,marker='o',ms=3); axs[2].set_ylabel('Devir'); axs[2].set_xlabel('Kayıt başlangıcından saniye')
axs[0].set_title('Sürüş 2: marş anı (motor 1 saniyede çalıştı)'); fig.align_ylabels(axs); save(fig,'09_mars')

# 10 warmup: coolant + bypass valve + EGR
fig,axs=plt.subplots(3,1,figsize=(W,4.8),sharex=True)
s=d2
axs[0].plot(s.dk,s.C0_COOLANT_TEMPERATURE_C,color=BLUE); axs[0].set_ylabel('Su (°C)')
axs[1].plot(s.dk,s.C3_OPENING_CYCLIC_RATIO_COOLING_CIRCUIT_BYPASS_pct,color=BLUE); axs[1].set_ylabel('By-pass valfi (%)')
axs[2].plot(s.dk,s.C3_EXHAUST_GAS_RECYCLING_VALVE_POSITION_SETTING_pct,color=ORANGE,label='EGR istenen')
axs[2].plot(s.dk,s.C3_EXHAUST_GAS_RECYCLING_VALVE_POSITION_COPY_pct,color=BLUE,label='EGR kopya')
axs[2].set_ylabel('EGR (%)'); axs[2].legend(loc='upper right',fontsize=8,ncol=2); axs[2].set_xlabel('Kayıt süresi (dakika)')
axs[0].set_title('Sürüş 2: ısınma, soğutma by-pass valfi ve EGR'); fig.align_ylabels(axs); save(fig,'10_isinma')

# 11 injector corrections across snapshots
snap=['Önceki\n(FAPLite)','17.12\n19:22','17.12\n23:47','Sürüş 1\nort.','18.12\n00:00','Sürüş 2\nort.']
def m(d,c): s=d[d.C0_ENGINE_SPEED_rpm>0][c].dropna(); s=s[s>0]; return s.mean()
inj={1:[95.94,95.16,96.72,m(d1,'C8_CYLINDER_INJECTOR_1_FLOW_CORRECTION_pct'),95.16,m(d2,'C8_CYLINDER_INJECTOR_1_FLOW_CORRECTION_pct')],
     2:[106.08,106.86,104.52,m(d1,'C8_CYLINDER_INJECTOR_2_FLOW_CORRECTION_pct'),106.08,m(d2,'C8_CYLINDER_INJECTOR_2_FLOW_CORRECTION_pct')],
     3:[103.74,105.30,104.52,m(d1,'C8_CYLINDER_INJECTOR_3_FLOW_CORRECTION_pct'),103.74,m(d2,'C8_CYLINDER_INJECTOR_3_FLOW_CORRECTION_pct')],
     4:[91.26,90.48,92.04,m(d1,'C8_CYLINDER_INJECTOR_4_FLOW_CORRECTION_pct'),92.82,m(d2,'C8_CYLINDER_INJECTOR_4_FLOW_CORRECTION_pct')]}
print({k:[round(x,2) for x in v] for k,v in inj.items()})
fig,ax=plt.subplots(figsize=(W,3.2))
x=np.arange(len(snap))
for (k,v),c in zip(inj.items(),[BLUE,ORANGE,AQUA,VIOLET]):
    ax.plot(x,v,color=c,marker='o',ms=5,label=f'Enjektör {k}'); endlabel(ax,x[-1],v[-1],f'Enj. {k}',TXT)
ax.axhline(100,color=TXT2,lw=0.9,ls='--'); ax.set_xticks(x); ax.set_xticklabels(snap,fontsize=8.5); ax.set_ylabel('Debi düzeltmesi (%)')
ax.set_xlim(-0.3,len(snap)-0.3+0.6); ax.set_title('Enjektör debi düzeltmeleri, ölçüm ölçüm'); ax.legend(loc='upper left',ncol=4,fontsize=8,bbox_to_anchor=(0,1.0))
ax.set_ylim(86,112)
save(fig,'11_enjektor')

# 12 idle air requested vs measured with EGR
lab=['17.12 19:22\nsu 66 °C, EGR %0','17.12 23:47\nsu 34 °C, EGR %0','18.12 00:00\nsu 58 °C, EGR %31']
ref=[561.35,572.25,277.95]; mea=[436.00,446.90,288.85]
fig,ax=plt.subplots(figsize=(W*0.75,3.0))
x=np.arange(3); w=0.36
b1=ax.bar(x-w/2-0.01,ref,w,color=ORANGE,label='Beynin istediği hava'); b2=ax.bar(x+w/2+0.01,mea,w,color=BLUE,label='Ölçülen hava')
for b in list(b1)+list(b2): ax.annotate(f'{b.get_height():.0f}',(b.get_x()+b.get_width()/2,b.get_height()),xytext=(0,2),textcoords='offset points',ha='center',fontsize=8,color=TXT)
ax.set_xticks(x); ax.set_xticklabels(lab,fontsize=8.5); ax.set_ylabel('mg/strok'); ax.set_title('Rölantide hava: istenen ve ölçülen'); ax.legend(fontsize=8.5,loc='upper right'); ax.set_ylim(0,680); ax.grid(axis='x',visible=False)
save(fig,'12_rolanti_hava')

# 13 sensor cross-check: MAP C0 vs PID0B at idle (dot plot)
fig,ax=plt.subplots(figsize=(W*0.6,2.4))
lab=['17.12 19:22','18.12 00:00']; c0=[873.67,894.98]; p0b=[880,890]
y=np.array([1,0])
ax.scatter(c0,y,s=60,color=BLUE,label='PSA bloğu C0',zorder=3); ax.scatter(p0b,y,s=60,color=ORANGE,marker='s',label='Standart PID 0B',zorder=3)
for i in range(2):
    ax.plot([c0[i],p0b[i]],[y[i],y[i]],color='#cccccc',lw=2,zorder=2)
    ax.annotate(f'{c0[i]:.0f}',(c0[i],y[i]),xytext=(0,8),textcoords='offset points',ha='center',fontsize=8)
    ax.annotate(f'{p0b[i]:.0f}',(p0b[i],y[i]),xytext=(0,-14),textcoords='offset points',ha='center',fontsize=8)
ax.set_yticks(y); ax.set_yticklabels(lab); ax.set_ylim(-0.7,1.7); ax.set_xlim(850,915); ax.set_xlabel('mbar')
ax.set_title('Rölantide manifold basıncı, iki kaynak'); ax.legend(fontsize=8,loc='upper center',ncol=2,bbox_to_anchor=(0.5,1.0)); ax.grid(axis='y',visible=False)
save(fig,'13_map_dogrulama')
print('ok')
