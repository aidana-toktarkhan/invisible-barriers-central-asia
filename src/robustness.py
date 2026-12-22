"""Robustness checks for section 5.3 of the paper.
1. Wider range of the span of control: theta = 0.65, 0.70, 0.85 (0.75, 0.79, 0.83 are in calibrate.py).
2. Prime-age participation (Table 4): female and male participation for ages 25-54 replace ages 15+,
   while employer and own-account shares stay at their all-age values (ILOSTAT does not publish them by age).
Needs the ILOSTAT country files described in data/README.md. Output: results/robustness.json."""
import csv, json, os
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(H, '..', 'results')
src = open(os.path.join(H, 'calibrate.py')).read().split('out = {}')[0]
ns = {'__file__': os.path.join(H, 'calibrate.py')}; exec(src, ns)
P, calibrate, inputs, FILES, U, YEAR = ns['P'], ns['calibrate'], ns['inputs'], ns['FILES'], ns['U'], ns['YEAR']

def prime_age(f):
    rows = list(csv.DictReader(open(U + f, encoding='utf-8-sig')))
    return {r['sex.label']: float(r['obs_value']) for r in rows if r['time'] == YEAR
            and r['classif1.label'] == 'Age (Aggregate bands): 25-54'
            and r['indicator.label'].startswith('Labour force participation rate by sex and age -- ILO modelled')}

out = {'wider_theta': {}, 'prime_age_25_54': {}}
for c, f in FILES.items():
    D = inputs(f)
    out['wider_theta'][c] = {}
    for th in (0.65, 0.70, 0.85):
        P['theta'] = th
        try:
            out['wider_theta'][c][f'theta={th}'] = calibrate(D)['loss']
        except Exception as e:
            out['wider_theta'][c][f'theta={th}'] = f'no convergence ({type(e).__name__})'
    l = prime_age(f)
    D2 = dict(D, lfp_female=l['Female'], lfp_male=l['Male'])
    out['prime_age_25_54'][c] = {}
    for th in (0.75, 0.79, 0.83):
        P['theta'] = th
        out['prime_age_25_54'][c][f'theta={th}'] = calibrate(D2)
    P['theta'] = 0.79
    print(c, out['wider_theta'][c], out['prime_age_25_54'][c]['theta=0.79'])
json.dump(out, open(os.path.join(R, 'robustness.json'), 'w'), indent=1, default=float)
