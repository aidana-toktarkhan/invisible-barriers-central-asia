# The Price of Invisible Barriers

Code and results for a working paper on the macroeconomic cost of gender gaps in the labour market in Central Asia, by [Aidana Toktarkhan](https://www.linkedin.com/in/aidana-toktarkhan-26578b389), [Invisible Barriers](https://www.instagram.com/invisible_barriers.ca).

All results are preliminary.

## Main results

**Loss in income per capita from gender gaps, 2024**

| Country | Female / male participation | Loss, % | Range, % |
| --- | --- | --- | --- |
| Tajikistan | 0.40 | 30.9 | 30.6–31.1 |
| Kyrgyzstan | 0.62 | 23.4 | 22.5–24.3 |
| Turkmenistan | 0.83 | 11.8 | 11.0–12.6 |
| Kazakhstan | 0.85 | 10.5 | 9.8–11.1 |

The range reflects the span-of-control parameter θ between 0.75 and 0.83. Losses refer to market output: the model does not count home production, so they are an upper bound on total economic losses. Uzbekistan is excluded: ILO modelled employer shares, 14.7% of employed men and 7.7% of employed women, are far outside the regional range and the model cannot be calibrated to them.

**Laws and participation, 160 countries, 2016–2024.** A 10-point higher Women, Business and the Law score goes with a 4 to 7 point higher female to male participation ratio across countries, but with no change within countries after legal reform. Remittances are negatively associated with the ratio. Oil rents are not significant once laws and regions are controlled for. Adding the square of log GDP per capita reveals a U-shaped relationship between income and the participation ratio, with a turning point at about 26,500 dollars per person at PPP; the legal coefficient is unchanged.

## Method

The calibration follows the occupational-choice model of Cuberes and Teignier (2016). Agents draw managerial talent from a Pareto distribution and choose to be workers, self-employed or employers. Women face two frictions: a share of them stays out of the labour force, and a share of those who would become employers cannot. The model is calibrated so that it matches female and male participation, the employer shares of both sexes and the male own-account share. The loss is output per person under the observed gaps relative to an economy without them. See the docstring of `src/model.py` for the equations.

The regression is a pooled panel of the female to male participation ratio on the Women, Business and the Law index, oil rents, remittances, GDP per capita and fertility, with year effects and, depending on the specification, region or country effects. Standard errors are clustered by country.

## Repository

```
src/model.py         model equations and equilibrium
src/calibrate.py     calibration for four countries, 2024, three values of θ
src/timeseries.py    calibration for each year, 2016–2024
src/build_panel.py   builds the cross-country panel from WDI
src/regression.py    seven regression specifications and the Central Asia comparison
results/             outputs in JSON
data/                download instructions and the merged panel
```

## Reproduce

```
pip install -r requirements.txt
# download the data as described in data/README.md
cd src
python calibrate.py
python timeseries.py
python build_panel.py
python regression.py
```

`regression.py` also runs without the raw WDI files: it then uses `data/panel_final.csv` and reproduces every regression table in the paper.

## References

Cuberes, D. and Teignier, M. (2016). Aggregate effects of gender gaps in the labor market: a quantitative estimate. *Journal of Human Capital*.

Data: ILO modelled estimates, November 2026; World Bank World Development Indicators; World Bank Women, Business and the Law via Our World in Data.

## License

Code under the MIT License. Data belong to their original publishers.
