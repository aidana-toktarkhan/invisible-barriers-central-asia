import os
D = os.path.join(os.path.dirname(__file__), "..", "data")
import pandas as pd, numpy as np, glob
f=[x for x in glob.glob(os.path.join(D, 'wdi', '*.csv')) if 'Metadata' not in x][0]
d=pd.read_csv(f).dropna(subset=['Series Code'])
codes=list(dict.fromkeys(d['Country Code'])); countries=codes[:codes.index('AFE')]
d=d[d['Country Code'].isin(countries)]
long=d.melt(id_vars=['Country Name','Country Code','Series Code'],value_vars=[c for c in d.columns if '[YR' in c],var_name='year',value_name='v')
long['year']=long['year'].str[:4].astype(int); long['v']=pd.to_numeric(long['v'],errors='coerce')
p=long.pivot_table(index=['Country Code','Country Name','year'],columns='Series Code',values='v').reset_index()
p=p.rename(columns={'SL.TLF.CACT.FE.ZS':'lfp_f','SL.TLF.CACT.MA.ZS':'lfp_m','NY.GDP.PETR.RT.ZS':'oil','BX.TRF.PWKR.DT.GD.ZS':'remit','NY.GDP.PCAP.PP.KD':'gdppc','SP.DYN.TFRT.IN':'fert'})
p['ratio']=p.lfp_f/p.lfp_m; p['lngdp']=np.log(p.gdppc)
p=p[(p.year>=2016)&(p.year<=2024)]
p.to_csv(os.path.join(D, 'panel_wdi.csv'),index=False)
print(p.shape, p[['ratio','oil','remit','lngdp','fert']].notna().sum().to_dict())
print(p[p['Country Code'].isin(['KAZ','KGZ','TJK','TKM','UZB'])&(p.year==2024)][['Country Code','ratio','oil','remit','gdppc','fert']].round(2))
