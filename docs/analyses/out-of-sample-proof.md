# How much of the Sharpe ratio is proven out of sample? (2026-12-27)

The maintainer decided on 2026-12-27 that out-of-sample years count as the time to proof, so it need not be live trading. This page applies that. Its rules were committed before it ran.

## The rules

- **Out of sample** starts on 1 January of the year after the source was published. The dates come from each spec: Kalshi 2004, lending standards 2006, futures 2012, gross profitability 2013, pre-FOMC drift 2015, football 2017 and gold 2021. The crypto rule's page names 2019 for its mechanism. The closed-end funds use 2017 (Patro, Piccotti and Wu).
- **The bond-fund trend has no source that was read,** so it has no such date. It is left out of the main figure, and shown apart.
- **The portfolio** holds a member only from its date on. Sizes come from the past only, set each January. Every portfolio is scored from 2018.
- **Proven** means that the out-of-sample years are at least 6.2 / S², with S the Sharpe ratio of monthly returns in those same years.
- **The goal** is S of at least 2.0, and proven.

## Result

To 4 December 2026, on monthly returns, from the models of the other pages and not from the harness.

| | From | Years | S | Years needed | Proven |
| --- | --- | --- | --- | --- | --- |
| `crypto-dollar-falling` | 2020 | 7.0 | +1.07 | 5.4 | yes |
| `kalshi-gdp-stock-quarter` | 2021 | 5.5 | +1.19 | 4.4 | yes |
| `football-odds-dispersion-named-books`, 12 divisions | 2018 | 9.0 | +0.44 | 32.6 | no |
| The same rule, 22 divisions | 2018 | 9.0 | +0.85 | 8.7 | yes |
| `gross-profitability-sp100` | 2014 | 13.0 | +0.77 | 10.5 | yes |
| `pre-fomc-drift-hourly` | 2016 | 11.0 | +0.53 | 21.9 | no |
| `vwehx-lending-standards` | 2007 | 20.0 | +0.70 | 12.5 | yes |
| `futures-risk-parity-commodities-vol-target` | 2013 | 14.0 | +0.51 | 24.3 | no |
| `gold-real-yield-shock-exit` | 2022 | 5.0 | +0.78 | 10.2 | no |
| Closed-end funds, C1 | 2018 | 9.0 | +1.08 | 5.3 | yes |
| **The live eight** | 2018 | 9.0 | +1.20 | 4.3 | yes |
| With 22 football divisions | 2018 | 9.0 | +1.29 | 3.7 | yes |
| **With closed-end funds too** | 2018 | 9.0 | **+1.60** | 2.4 | yes |
| With the bond-fund trend too | 2018 | 9.0 | +1.54 | 2.6 | yes |

- **The goal is not met.** The best portfolio is proven, at +1.60.
- **What "proven" means here:** the ratio is above 0. It doesn't show that the ratio is 2.0, or 1.60. Nine years leave a standard error of about 0.35.
- **The bond-fund trend doesn't help** out of sample, so it leaves the candidate portfolio.
- **The choice of the live eight isn't out of sample.** They were chosen in December 2026, with these years known. That makes every portfolio row too high. The closed-end rule and the ten new football divisions don't have this flaw in the same way: their rules were fixed before their one run.
