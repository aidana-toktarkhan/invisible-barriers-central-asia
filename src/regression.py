"""Panel regression: female/male LFP ratio on legal barriers (WBL), oil rents, remittances.
Data: WDI (ILO modelled LFP, oil rents, remittances, GDP pc PPP, fertility), WBL index via Our World in Data. 2016-2024."""
import re, warnings, pandas as pd, numpy as np, statsmodels.formula.api as smf
warnings.filterwarnings('ignore')
import country_converter as coco
import os
D = os.path.join(os.path.dirname(__file__), '..', 'data')
p = pd.read_csv(os.path.join(D, 'panel_wdi.csv'))
w = pd.read_csv(os.path.join(D, 'women-business-and-the-law-index.csv')).rename(columns={'code': 'Country Code', 'sg_law_indx': 'wbl'})
p = p.merge(w[['Country Code', 'year', 'wbl']], on=['Country Code', 'year'], how='left')
p['region'] = coco.convert(p['Country Code'].tolist(), src='ISO3', to='UNregion', not_found='Other')
p['ratio100'] = p.ratio * 100; p['lnremit'] = np.log1p(p.remit)
p['lnoil'] = np.log1p(p.groupby('Country Code').oil.transform('mean'))
p.to_csv(os.path.join(D, 'panel_final.csv'), index=False)
V = ['ratio100', 'wbl', 'lnoil', 'lnremit', 'lngdp', 'fert']
def run(f, df=p):
    toks = set(re.findall(r'[A-Za-z_0-9]+', f)); df = df.dropna(subset=[c for c in V if c in toks])
    m = smf.ols(f, df).fit(cov_type='cluster', cov_kwds={'groups': df['Country Code']})
    return m, df
specs = {'(1) WBL only': 'ratio100 ~ wbl + C(year)',
         '(2) + economy': 'ratio100 ~ wbl + lnoil + lnremit + lngdp + fert + C(year)',
         '(3) + regions': 'ratio100 ~ wbl + lnoil + lnremit + lngdp + fert + C(year) + C(region)',
         '(4) country FE': 'ratio100 ~ wbl + lnremit + lngdp + fert + C(year) + C(Q("Country Code"))'}
rows = []; out = {}
for k, f in specs.items():
    m, df = run(f)
    keep = [v for v in ['wbl', 'lnoil', 'lnremit', 'lngdp', 'fert'] if v in m.params]
    out[k] = {v: (round(m.params[v], 3), round(m.bse[v], 3), round(m.pvalues[v], 3)) for v in keep}
    out[k]['N'] = int(m.nobs); out[k]['countries'] = df['Country Code'].nunique(); out[k]['R2'] = round(m.rsquared, 3)
    print(k, out[k])
# residual for Central Asia from spec (3): what laws and economy do not explain
m, df = run(specs['(3) + regions'])
df = df.assign(res=m.resid)
ca = df[df['Country Code'].isin(['KAZ', 'KGZ', 'TJK', 'TKM', 'UZB'])].groupby('Country Code')[['ratio100', 'wbl', 'res']].mean().round(1)
print(ca)
import json; json.dump({'specs': out, 'central_asia_mean_2016_2024': ca.reset_index().to_dict('records')}, open(os.path.join(os.path.dirname(__file__), '..', 'results', 'regression.json'), 'w'), indent=1, default=str)
