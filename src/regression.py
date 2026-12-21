"""Panel regression: female/male LFP ratio on legal barriers (WBL), oil rents, remittances.
Data: WDI (ILO modelled LFP, oil rents, remittances, GDP pc PPP, fertility), WBL index via Our World in Data. 2016-2024."""
import re, warnings, pandas as pd, numpy as np, statsmodels.formula.api as smf
warnings.filterwarnings('ignore')
import country_converter as coco
import os
D = os.path.join(os.path.dirname(__file__), '..', 'data')
if os.path.exists(os.path.join(D, 'panel_wdi.csv')):
    p = pd.read_csv(os.path.join(D, 'panel_wdi.csv'))
    w = pd.read_csv(os.path.join(D, 'women-business-and-the-law-index.csv')).rename(columns={'code': 'Country Code', 'sg_law_indx': 'wbl'})
    p = p.merge(w[['Country Code', 'year', 'wbl']], on=['Country Code', 'year'], how='left')
    p['region'] = coco.convert(p['Country Code'].tolist(), src='ISO3', to='UNregion', not_found='Other')
    p['ratio100'] = p.ratio * 100; p['lnremit'] = np.log1p(p.remit)
    p['lnoil'] = np.log1p(p.groupby('Country Code').oil.transform('mean'))
    p.to_csv(os.path.join(D, 'panel_final.csv'), index=False)
else:  # use the merged panel shipped with the repository
    p = pd.read_csv(os.path.join(D, 'panel_final.csv'))
p['lngdp2'] = p.lngdp ** 2
V = ['ratio100', 'wbl', 'lnoil', 'lnremit', 'lngdp', 'fert']
def run(f, df=p):
    toks = set(re.findall(r'[A-Za-z_0-9]+', f)); df = df.dropna(subset=[c for c in V if c in toks])
    m = smf.ols(f, df).fit(cov_type='cluster', cov_kwds={'groups': df['Country Code']})
    return m, df
specs = {'(1) WBL only': 'ratio100 ~ wbl + C(year)',
         '(2) + economy': 'ratio100 ~ wbl + lnoil + lnremit + lngdp + fert + C(year)',
         '(3) + regions': 'ratio100 ~ wbl + lnoil + lnremit + lngdp + fert + C(year) + C(region)',
         '(4) country FE': 'ratio100 ~ wbl + lnremit + lngdp + fert + C(year) + C(Q("Country Code"))',
         '(2q) + log GDP squared': 'ratio100 ~ wbl + lnoil + lnremit + lngdp + lngdp2 + fert + C(year)',
         '(3q) + log GDP squared': 'ratio100 ~ wbl + lnoil + lnremit + lngdp + lngdp2 + fert + C(year) + C(region)',
         '(4q) + log GDP squared': 'ratio100 ~ wbl + lnremit + lngdp + lngdp2 + fert + C(year) + C(Q("Country Code"))'}
rows = []; out = {}
for k, f in specs.items():
    m, df = run(f)
    keep = [v for v in ['wbl', 'lnoil', 'lnremit', 'lngdp', 'lngdp2', 'fert'] if v in m.params]
    out[k] = {v: (round(m.params[v], 3), round(m.bse[v], 3), round(m.pvalues[v], 3)) for v in keep}
    out[k]['N'] = int(m.nobs); out[k]['countries'] = df['Country Code'].nunique(); out[k]['R2'] = round(m.rsquared, 3)
    print(k, out[k])
    if 'lngdp2' in m.params:
        out[k]['turning_point_gdppc'] = round(float(np.exp(-m.params['lngdp'] / (2 * m.params['lngdp2']))))
# Central Asia against the global pattern: spec (2) predictions (paper table) and spec (3) residuals
CA = ['KAZ', 'KGZ', 'TJK', 'TKM', 'UZB']
m2, d2 = run(specs['(2) + economy']); d2 = d2.assign(pred=m2.fittedvalues, gap=m2.resid)
ca2 = d2[d2['Country Code'].isin(CA)].groupby('Country Code')[['ratio100', 'pred', 'gap', 'wbl', 'remit']].mean().round(1)
m3, d3 = run(specs['(3) + regions']); d3 = d3.assign(res=m3.resid)
ca3 = d3[d3['Country Code'].isin(CA)].groupby('Country Code')[['ratio100', 'wbl', 'res']].mean().round(1)
print(ca2); print(ca3)
import json; json.dump({'specs': out, 'central_asia_spec2_mean_2016_2024': ca2.reset_index().to_dict('records'), 'central_asia_spec3_mean_2016_2024': ca3.reset_index().to_dict('records')}, open(os.path.join(os.path.dirname(__file__), '..', 'results', 'regression.json'), 'w'), indent=1, default=str)
