"""Losses with participation rates published before the ILO revisions (section 5.1).
Tajikistan 2019: women 31.3, men 52.8 (Asian Development Bank, 2022).
Kyrgyzstan 2024: women 53.0, men 78.6 (World Bank gender data landscape, Fall 2025).
Employer and own-account shares stay at their 2024 values from results/calibration_2024.json; theta = 0.79."""
import json, os
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(H, '..', 'results')
src = open(os.path.join(H, 'calibrate.py')).read().split('out = {}')[0]
ns = {'__file__': os.path.join(H, 'calibrate.py')}; exec(src, ns)
ns['P']['theta'] = 0.79
base = json.load(open(os.path.join(R, 'calibration_2024.json')))
OLD = {'Tajikistan': (31.3, 52.8), 'Kyrgyzstan': (53.0, 78.6)}
out = {}
for c, (f, m) in OLD.items():
    D = dict(base[c]['inputs (ILO modelled, 2024)'], lfp_female=f, lfp_male=m)
    out[c] = {'loss_current_release': base[c]['results']['theta=0.79']['loss'], 'earlier_data': ns['calibrate'](D)}
    print(c, out[c])
json.dump(out, open(os.path.join(R, 'vintage.json'), 'w'), indent=1)
