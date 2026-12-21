"""Loss from gender gaps per year, 2016-2024, theta=0.79, ILO modelled estimates (Nov. 2026)."""
import csv, json, io, contextlib
import os, sys
sys.argv = sys.argv[:1]
src = open(os.path.join(os.path.dirname(__file__), 'calibrate.py')).read().split('out = {}')[0]
ns = {'__file__': __file__}; exec(src, ns); P, cal = ns['P'], ns['calibrate']
U = os.path.join(os.path.dirname(__file__), '..', 'data', '')
F = {'Kazakhstan': 'KAZ_A.csv', 'Kyrgyzstan': 'KGZ_A.csv', 'Tajikistan': 'TJK_A.csv', 'Turkmenistan': 'TKM_A.csv'}
LFP = 'Labour force participation rate by sex and age -- ILO modelled'
ST = 'Employment by sex and status in employment -- ILO modelled estimates, Nov. 2026 (thousands)'
out = {}
for c, f in F.items():
    lfp, st = {}, {}
    for r in csv.DictReader(open(U + f, encoding='utf-8-sig')):
        if r['indicator.label'].startswith(LFP) and r['classif1.label'].endswith('15+'):
            lfp[(r['time'], r['sex.label'])] = float(r['obs_value'])
        elif r['indicator.label'] == ST and 'ICSE-93' in r['classif1.label']:
            st[(r['time'], r['sex.label'], r['classif1.label'].split(': ')[1])] = float(r['obs_value'])
    out[c] = {}
    for y in range(2016, 2025):
        y = str(y)
        try:
            sh = lambda s, k: 100 * st[(y, s, k)] / st[(y, s, 'Total')]
            D = dict(lfp_female=lfp[(y, 'Female')], lfp_male=lfp[(y, 'Male')], emp_share_female=sh('Female', '2. Employers'),
                     emp_share_male=sh('Male', '2. Employers'), self_share_male=sh('Male', '3. Own-account workers'))
            P['theta'] = 0.79
            with contextlib.redirect_stderr(io.StringIO()):
                r = cal(D)
            out[c][y] = dict(ratio=round(D['lfp_female'] / D['lfp_male'], 3), loss=r['loss'], err=r['calib_error_pp'])
        except Exception as e:
            out[c][y] = dict(error=str(e)[:60])
json.dump(out, open(os.path.join(os.path.dirname(__file__), '..', 'results', 'calibration_2016_2024.json'), 'w'), indent=1)
for c, v in out.items():
    print(c, ' '.join(f"{y}:{d.get('loss','x')}" for y, d in v.items() if int(y) % 4 == 0 or y == '2024'),
          '| bad:', [y for y, d in v.items() if 'error' in d or d.get('err', 0) > 0.01])
