import pandas as pd, numpy as np
K='/home/claude/407canim/kayitlar/'
ds=[pd.read_csv(K+'2026-12-17/62a7ba76-surus_20261217_235042_kisa_surus_yurttan_misbasaka.csv'),
    pd.read_csv(K+'2026-12-18/surus_20261218_002013_dominos_yurt_sicak.csv')]
d=pd.concat(ds,ignore_index=True)
d=d[d.C7_ham_hex.notna()].copy()
B=np.array([[int(h[i:i+2],16) for i in range(4,36,2)] for h in d.C7_ham_hex])
num=d.select_dtypes('number').drop(columns=['saniye','yeniden_baglanma'],errors='ignore')
num=num.loc[:,num.std()>0]
print('rows',len(d))
for j in range(B.shape[1]):
    x=B[:,j]; u=np.unique(x)
    line=f'byte{j+1:2d} min {x.min():3d} max {x.max():3d} uniq {len(u):3d}'
    if len(u)>2:
        cs=num.apply(lambda c: np.corrcoef(x[c.notna()],c[c.notna()])[0,1] if c.notna().sum()>20 else np.nan)
        top=cs.abs().sort_values(ascending=False).head(3)
        line+='  '+'; '.join(f'{k}={cs[k]:+.3f}' for k in top.index)
    else: line+='  values '+str(u[:6])
    print(line)
