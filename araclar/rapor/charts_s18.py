import pandas as pd, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from scipy.io import wavfile
from scipy.signal import spectrogram
plt.rcParams.update({'font.family':'Carlito','font.size':11,'axes.spines.top':False,'axes.spines.right':False,'axes.grid':True,'grid.color':'#e6e6e6','grid.linewidth':.6,'axes.axisbelow':True,'axes.edgecolor':'#888','xtick.color':'#555','ytick.color':'#555','axes.labelcolor':'#333','axes.titlesize':12,'axes.titleweight':'bold','axes.titlelocation':'left','legend.frameon':False,'legend.fontsize':9.5})
B,O,G,GR,R,PU='#2a6fdb','#e07b28','#2e9e6a','#9aa0a6','#c0392b','#7b4fb8'
out='/home/claude/rapor/fig3/'
def save(f,n): f.tight_layout(); f.savefig(out+n+'.png',dpi=150); plt.close(f)

d=pd.read_csv('s18.csv'); m=d.saniye/60
e=d.SANZ_C0_ENGINE_SPEED_rpm; i=d.SANZ_C0_AUTO_INPUT_SPEED_rpm; o=d.SANZ_C0_AUTO_OUTPUT_SPEED_rpm
r=i/o.where(o>150)
gear=pd.Series(np.select([r<1.15,r<1.8,(r>2.2)&(r<3.2)],[3,2,1],np.nan),index=d.index).where(o>150)
mark=d.saniye[d.isaret.notna()].iloc[0]/60

# 1 genel bakis
f,a=plt.subplots(3,1,figsize=(9.5,7.4),sharex=True,gridspec_kw={'height_ratios':[2.4,1.1,1.2]})
a[0].plot(m,e,color=B,lw=1.4,label='Motor devri'); a[0].plot(m,i,color=O,lw=1.1,label='Şanzıman girişi (türbin)'); a[0].plot(m,o,color=G,lw=1.1,label='Şanzıman çıkışı')
a[0].set_ylabel('dev/dk'); a[0].legend(loc='upper left',ncol=1,fontsize=9); a[0].set_title('Kaydın tamamı: iki kısa sürüş, arada P\'de 2 dk rölanti')
for x0,x1,lab in [(2.8,4.85,'1. sürüş'),(4.85,6.85,'P\'de bekleme'),(6.85,8.75,'2. sürüş')]:
    a[0].text((x0+x1)/2+(0.25 if x0==2.8 else 0),3000,lab,ha='center',fontsize=10,color='#444')
a[0].set_ylim(0,3200)
a[1].step(m,gear,where='post',color='#333',lw=1.5)
for k,c in [('P','#dddddd'),('R','#f3c6c6'),('N','#e4dcf3')]:
    a[1].fill_between(m,0.5,3.5,where=d.SANZ_KOL==k,color=c,step='post',label=f'Kol {k}')
a[1].set_ylim(0.5,3.5); a[1].set_yticks([1,2,3]); a[1].set_ylabel('Vites'); a[1].legend(loc='upper right',ncol=3,fontsize=9)
a[2].plot(m,d.SANZ_C0_OIL_TEMPERATURE_C,color=R,lw=1.8); a[2].set_ylabel('Yağ °C'); a[2].set_xlabel('kayıt başından dakika')
for x in a: x.axvline(mark,color='#d4a000',lw=1.2)
a[2].text(mark+0.05,8,'İŞARET',color='#a07800',fontsize=9)
save(f,'genel')

# 2 oranlar
f,a=plt.subplots(figsize=(9,3.6))
rr=r.dropna(); rr=rr[(rr>0.6)&(rr<3.4)]
a.hist(rr,bins=np.arange(0.6,3.4,0.025),color=B)
for v,lab in [(2.719,'1. (2,72)'),(1.487,'2. (1,49)'),(1.0,'3. (1,00)'),(0.717,'4. (0,72)')]:
    a.axvline(v,color=O,ls='--',lw=1); a.text(v+0.02,a.get_ylim()[1]*0.9,'4HP20\n'+lab,fontsize=9,color='#a04f10')
a.set_xlabel('giriş devri / çıkış devri'); a.set_ylabel('satır sayısı'); a.set_title('Ölçülen vites oranları ZF 4HP20 oranlarının tam üstünde')
save(f,'oranlar')

# 3 konvertor
f,a=plt.subplots(1,2,figsize=(9.5,4))
dr=(d.SANZ_KOL=='D')&(o>300)
lk=dr&(abs(e-i)<25)
a[0].scatter(e[dr&~lk],i[dr&~lk],s=7,color=B,alpha=.5,label='Kaymalı (normal çalışma)')
a[0].scatter(e[lk],i[lk],s=9,color=R,label='Kilitli (motor = türbin)')
a[0].plot([700,2900],[700,2900],color='#777',lw=.8,ls=':')
a[0].set_xlabel('motor devri'); a[0].set_ylabel('türbin devri'); a[0].set_title('Sürüşte tork konvertörü'); a[0].legend(loc='upper left',fontsize=9)
p=d[(d.SANZ_KOL=='P')&(e<900)]
a[1].scatter(p.SANZ_C0_OIL_TEMPERATURE_C,p.SANZ_C0_AUTO_INPUT_SPEED_rpm/p.SANZ_C0_ENGINE_SPEED_rpm*100,s=8,color=G)
a[1].set_ylim(80,100); a[1].set_xlabel('şanzıman yağı °C'); a[1].set_ylabel('türbin / motor (%)'); a[1].set_title('P\'de rölanti: türbin motorun %88-94\'ü')
save(f,'konvertor')

# 4 ses karsilastirma (onceden hesaplanan R tablosu)
S=np.load('/home/claude/s18/S.npy'); fq=np.load('/home/claude/s18/f.npy'); t=np.load('/home/claude/s18/t.npy')
off=d.ses_kaydi_sn.iloc[0]-d.saniye.iloc[0]; ta=d.saniye+off
I=lambda c: np.interp(t,ta,d[c])
rpm=I('SANZ_C0_ENGINE_SPEED_rpm'); ped=I('SANZ_C0_PRESSING_DOWN_PEDAL_pct'); v=I('gps_hiz_kmh')
bands=[(100,300),(1000,2500),(4500,8000)]
E=np.array([S[(fq>=lo)&(fq<hi)].mean(0) for lo,hi in bands])
pre=np.where((t>165)&(t<290))[0]; post=(t>410)&(t<520)
rows=[]
for j in pre:
    c=post&(abs(rpm-rpm[j])<100)&(abs(ped-ped[j])<12)&(abs(v-v[j])<8)
    if c.sum()>=4: rows.append([rpm[j],ped[j]]+list(E[:,j]-E[:,c].mean(1)))
Rt=pd.DataFrame(rows,columns=['rpm','ped','b0','b1','b2'])
Rt=Rt[Rt.ped>20]
Rt['grp']=pd.cut(Rt.rpm,[700,1500,1900,2600],labels=['1100-1500','1500-1900','1900-2600'])
gm=Rt.groupby('grp',observed=True)[['b0','b1','b2']].median(); cnt=Rt.groupby('grp',observed=True).size()
gm.to_csv('fig3/ses_tablo.csv')
f,a=plt.subplots(figsize=(9,4))
x=np.arange(len(gm)); w=0.26
for k,(col,c,lab) in enumerate([('b0',GR,'100-300 Hz (motor uğultusu, kontrol)'),('b1',O,'1-2,5 kHz'),('b2',R,'4,5-8 kHz (tiz)')]):
    a.bar(x+(k-1)*w,gm[col],w,color=c,label=lab)
    for xi,val in zip(x,gm[col]): a.text(xi+(k-1)*w,val+(0.25 if val>=0 else -0.9),f'{val:+.1f}',ha='center',fontsize=9)
a.axhline(0,color='#555',lw=.8)
a.set_xticks(x); a.set_xticklabels([f'{g} rpm, gazda\n({n} ölçüm)' for g,n in zip(gm.index,cnt)])
a.set_ylabel('1. sürüş − 2. sürüş (dB)'); a.set_title('Aynı devir, pedal ve hızda: ilk sürüşte tiz bölge daha yüksek')
a.legend(loc='upper left',fontsize=9); a.set_ylim(-3,10)
save(f,'ses_karsilastirma')

# 5 spektrogram cifti
sr,xw=wavfile.read('/home/claude/s18/ses.wav'); xw=xw.astype(np.float32)/32768
f,a=plt.subplots(2,1,figsize=(9.5,6.6))
for ax,(t0,t1,lab) in zip(a,[(165,290,'1. sürüş (yağ 13-25 °C): gaza basınca 4,5-8 kHz bölgesi parlıyor'),(410,535,'2. sürüş (yağ 30-37 °C): aynı gazda tiz bölge çok daha sönük')]):
    seg=xw[int((t0+off)*sr):int((t1+off)*sr)]
    ff,tt,SS=spectrogram(seg,fs=sr,nperseg=2048,noverlap=1536)
    ax.pcolormesh(tt+t0,ff/1000,10*np.log10(SS+1e-14),shading='auto',vmin=-125,vmax=-70,cmap='magma',rasterized=True)
    ax.set_ylim(0,9); ax.set_ylabel('kHz'); ax.set_title(lab); ax.grid(False)
    mm=(d.saniye>=t0)&(d.saniye<=t1)
    ax2=ax.twinx(); ax2.plot(d.saniye[mm],d.SANZ_C0_ENGINE_SPEED_rpm[mm],color='#38d0ff',lw=1.2,label='devir')
    ax2.plot(d.saniye[mm],d.SANZ_C0_PRESSING_DOWN_PEDAL_pct[mm]*20,color='#7dff7d',lw=0.9,label='pedal ×20')
    ax2.set_ylim(0,4000); ax2.set_ylabel('devir / pedal×20'); ax2.grid(False); ax2.spines['right'].set_visible(True)
    ax2.legend(loc='upper right',fontsize=8.5,labelcolor='white')
a[1].set_xlabel('kayıt başından saniye')
save(f,'spektrogram')
print(gm, cnt)
