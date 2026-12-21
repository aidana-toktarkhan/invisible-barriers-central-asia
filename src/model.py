"""
Preliminary calibration of an occupational-choice model in the spirit of
Cuberes and Teignier (2016), applied to Kazakhstan.

Agents draw managerial talent z ~ Pareto(min 1, shape eta), same distribution for men and women.
Each labour-force participant picks the best of:
  worker:        income w
  self-employed: income A_s * z                (own labour only)
  employer:      profit (1-theta) * z^a * (theta/w)^(theta/(1-theta)),  a = 1/(1-theta)
Occupations follow talent thresholds:
  z1 = w / A_s                                        (self-employment beats wage work)
  z2 = (A_s/(1-theta))^((1-theta)/theta) * w/theta    (employing beats self-employment)
The wage w clears the labour market: workers supplied = labour hired.

Gender gaps (frictions on women only, as in Cuberes and Teignier):
  1) participation gap: share (1 - p_f) of women is out of the labour force, independent of talent;
     p_f = female LFP / male LFP from the data.
  2) entrepreneurship gap: share q of women who would choose to be employers cannot; they become
     self-employed instead. q is calibrated so the female employer share matches the data.

Closed form under the Pareto assumption, so the calibration is smooth and exact.
Loss = 1 - Y(gaps) / Y(no gaps), Y = output per person aged 15+ (men's participation normalised).
"""
import json
import numpy as np
from scipy.optimize import brentq, fsolve

P = {"theta": 0.79}            # span-of-control parameter, standard value in this literature (assumption)


def thresholds(w, As):
    th = P["theta"]
    z1 = max(w / As, 1.0)
    z2 = max((As / (1 - th)) ** ((1 - th) / th) * w / th, z1)
    return z1, z2


def group(w, As, eta, q):
    th = P["theta"]; a = 1 / (1 - th)
    z1, z2 = thresholds(w, As)
    s_worker = 1 - z1 ** (-eta)
    s_emp = (1 - q) * z2 ** (-eta)
    s_self = z1 ** (-eta) - s_emp
    I = eta * z2 ** (a - eta) / (eta - a)
    demand = (1 - q) * (th / w) ** a * I
    y_emp = (1 - q) * (th / w) ** (th / (1 - th)) * I
    y_self = As * eta / (eta - 1) * (z1 ** (1 - eta) - z2 ** (1 - eta)) + q * As * eta / (eta - 1) * z2 ** (1 - eta)
    return dict(worker=s_worker, self=s_self, employer=s_emp, demand=demand, supply=s_worker, Y=y_emp + y_self)


def equilibrium(eta, As, p_f, q):
    def excess(logw):
        w = np.exp(logw)
        m, f = group(w, As, eta, 0.0), group(w, As, eta, q)
        return (m["demand"] + p_f * f["demand"]) - (m["supply"] + p_f * f["supply"])
    w = np.exp(brentq(excess, -20, 20, xtol=1e-13))
    m, f = group(w, As, eta, 0.0), group(w, As, eta, q)
    return dict(w=w, m=m, f=f, Y=(m["Y"] + p_f * f["Y"]) / 2)


def emp_shares(g):
    tot = g["worker"] + g["self"] + g["employer"]
    return {k: g[k] / tot * 100 for k in ("worker", "self", "employer")}


