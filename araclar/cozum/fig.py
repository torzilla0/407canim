exec(open('c7b.py').read().split('print(\'running rows\'')[0])
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
for f in ['/usr/share/fonts/truetype/crosextra/Carlito-Regular.ttf','/usr/share/fonts/truetype/crosextra/Carlito-Bold.ttf']: fm.fontManager.addfont(f)
plt.rcParams.update({'font.family':'Carlito','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.grid':True,'grid.color':'#e6e6e6','axes.edgecolor':'#bbbbbb','axes.titleweight':'bold','axes.titlelocation':'left','legend.frameon':False})
BLUE,ORANGE='#257de0','#f47230'
z=d[(d.surus==2)&(d.saniye<=120)]
fig,ax=plt.subplots(4,1,figsize=(7,6.2),sharex=True)
ax[0].plot(z.saniye,z.C0_ENGINE_SPEED_rpm,color=ORANGE,label='C0 devir (PSA-RE)'); ax[0].plot(z.saniye,z.b1*32,color=BLUE,ls='--',label='C7 bayt 1 × 32'); ax[0].set_ylabel('rpm'); ax[0].legend(fontsize=8.5,loc='upper right')
ax[1].step(z.saniye,z.b11,color=BLUE,where='post'); ax[1].set_yticks([1,4,8]); ax[1].set_ylabel('C7 bayt 11'); 
ax[2].step(z.saniye,z.b15,color=BLUE,where='post'); ax[2].set_yticks([0,1]); ax[2].set_ylabel('C7 bayt 15')
ax[3].plot(z.saniye,z.C6_ACCELERATOR_PEDAL_POSITION_pct,color=ORANGE,label='Pedal % (C6)'); ax[3].step(z.saniye,z.b12*50,color=BLUE,where='post',label='C7 bayt 12 (1 = 50 çizgisi)'); ax[3].set_ylabel('%'); ax[3].legend(fontsize=8.5,loc='upper right')
ax[3].set_xlabel('Sürüş 2, kayıt başlangıcından saniye (marş 14. saniyede)')
ax[0].set_title('C7 bloğu: marş ve ilk 2 dakika')
fig.align_ylabels(ax); fig.tight_layout(); fig.savefig('/home/claude/407canim/belgeler/c7_mars.png',dpi=160,facecolor='white')
