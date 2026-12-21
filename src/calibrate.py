"""Multi-country version of the occupational-choice calibration (Cuberes and Teignier style).
Same model as ct_kazakhstan.py; inputs taken consistently from ILOSTAT, ILO modelled estimates (Nov. 2026), year 2024:
LFP rate 15+ by sex; employers and own-account workers as % of employment by sex."""
import csv, json, sys, io, contextlib
import numpy as np
from scipy.optimize import brentq, fsolve
from model import P, equilibrium, emp_shares
import os
U = os.path.join(os.path.dirname(__file__), '..', 'data', '')
FILES = {'Kazakhstan': 'KAZ_A.csv', 'Kyrgyzstan': 'KGZ_A.csv', 'Tajikistan': 'TJK_A.csv', 'Turkmenistan': 'TKM_A.csv'}
YEAR = '2024'
def inputs(f):
    rows = list(csv.DictReader(open(U + f, encoding='utf-8-sig')))
    lfp = {r['sex.label']: float(r['obs_value']) for r in rows if r['time'] == YEAR and r['classif1.label'].endswith('15+')
           and r['indicator.label'].startswith('Labour force participation rate by sex and age -- ILO modelled')}
    st = {(r['sex.label'], r['classif1.label']): float(r['obs_value']) for r in rows if r['time'] == YEAR
          and r['indicator.label'] == 'Employment by sex and status in employment -- ILO modelled estimates, Nov. 2026 (thousands)'}
    sh = lambda s, k: 100 * st[(s, f'Status in employment (ICSE-93): {k}')] / st[(s, 'Status in employment (ICSE-93): Total')]
    return dict(lfp_female=lfp['Female'], lfp_male=lfp['Male'], emp_share_female=sh('Female', '2. Employers'),
                emp_share_male=sh('Male', '2. Employers'), self_share_male=sh('Male', '3. Own-account workers'))
def calibrate(D):
    p_f = D['lfp_female'] / D['lfp_male']
    def resid(x):
        eta, As, q = x[0], x[1], min(max(x[2], 0), 0.999)
        try:
            r = equilibrium(eta, As, p_f, q); sm, sf = emp_shares(r['m']), emp_shares(r['f'])
        except Exception:
            return [1e3, 1e3, 1e3]
        return [sm['employer'] - D['emp_share_male'], sm['self'] - D['self_share_male'], sf['employer'] - D['emp_share_female']]
    a = 1 / (1 - P['theta']); best = None
    for g in ([a + 1, .9, .4], [a + .3, .9, .4], [a + 3, 1., .2], [a + .1, .8, .6]):
        with contextlib.redirect_stderr(io.StringIO()):
            sol = fsolve(resid, g, xtol=1e-12)
        err = float(np.max(np.abs(resid(sol))))
        if best is None or err < best[1]: best = (sol, err)
    sol, err = best; eta, As, q = sol
    base, nogap = equilibrium(eta, As, p_f, q), equilibrium(eta, As, 1., 0.)
    lc, ec = equilibrium(eta, As, 1., q), equilibrium(eta, As, p_f, 0.)
    return dict(p_f=round(p_f, 4), eta=round(eta, 3), A_s=round(As, 3), q=round(q, 3), calib_error_pp=round(err, 6),
                loss=round((1 - base['Y'] / nogap['Y']) * 100, 2), gain_lfp_only=round((lc['Y'] / base['Y'] - 1) * 100, 2),
                gain_ent_only=round((ec['Y'] / base['Y'] - 1) * 100, 2))
out = {}
for c, f in FILES.items():
    D = inputs(f); res = {}
    for th in (0.75, 0.79, 0.83):
        P['theta'] = th; res[f'theta={th}'] = calibrate(D)
    P['theta'] = 0.79
    out[c] = {'inputs (ILO modelled, 2024)': {k: round(v, 2) for k, v in D.items()}, 'results': res}
print(json.dumps(out, indent=1))
json.dump(out, open(os.path.join(os.path.dirname(__file__), '..', 'results', 'calibration_2024.json'), 'w'), indent=1)
