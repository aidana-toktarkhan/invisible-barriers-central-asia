# Data

Raw files are not stored in the repository. Download them into this folder before running the code.

| File name here | Source | What to download |
| --- | --- | --- |
| `KAZ_A.csv`, `KGZ_A.csv`, `TJK_A.csv`, `TKM_A.csv` | [ILOSTAT](https://ilostat.ilo.org) | Annual country file with all indicators. The code uses ILO modelled estimates, November 2026: labour force participation rate by sex and age, and employment by sex and status in employment |
| `wdi/*.csv` | [World Development Indicators](https://databank.worldbank.org/source/world-development-indicators) | All countries, 2016–2024, series `SL.TLF.CACT.FE.ZS`, `SL.TLF.CACT.MA.ZS`, `NY.GDP.PETR.RT.ZS`, `BX.TRF.PWKR.DT.GD.ZS`, `NY.GDP.PCAP.PP.KD`, `SP.DYN.TFRT.IN`, CSV export |
| `women-business-and-the-law-index.csv` | [Our World in Data](https://ourworldindata.org/grapher/women-business-and-the-law-index), from World Bank Women, Business and the Law | Full CSV, all years: the lagged specifications use index values from 2013 |

`panel_final.csv` is the merged country-year panel used in the regression, included for convenience.

Data accessed on 17 December 2026.
