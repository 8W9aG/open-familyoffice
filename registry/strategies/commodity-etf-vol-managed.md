# Commodity ETFs held 1/N, each cut in the quarters that it is turbulent against its own past

Draw `draw-1218061523`: revise, commodities, quarterly. A revision of [`commodity-etf-relative-volatility`](commodity-etf-relative-volatility.md), a new trial in the family of [`commodity-etf-low-volatility`](commodity-etf-low-volatility.md).

## In brief

- **Claim:** Commodity funds held 1/N earn more per unit of risk when each is cut in the quarters it is turbulent against its own past.
- **Rule:** Each quarter, hold DBA, DBB, DBE, USO, SLV and GLD at 1/6 each, times the fund's 504-day over 63-day volatility, clipped at 1, with the rest in bills.
- **Result:** Sharpe +0.23 against the six funds' +0.23 from 2007 to 2026, with a drawdown of 61.8% against 63.1%; rejected.

## Thesis

**What failed in the unit revised.** `commodity-etf-relative-volatility` scored DBA, DBB, DBE, USO, SLV and GLD on their 504-day over 63-day volatility. It held the two highest scores long and the two lowest short, and it was rejected: Sharpe ratio −0.25, and −0.06 after the source's sample end. The ranking changed from quarter to quarter as planned, but the rotation earned nothing. Its write-up gave a reading: a fund that is turbulent against its own past has often just fallen hard, and when it rebounds, the short leg loses. It also said that Moreira and Muir's result is about the timing of risk in one asset, and says nothing about which of six funds earns more. So the unit revised used the volatility signal in a form that its mechanism does not support.

**The claim.** Use the same signal in the form that the mechanism supports: in time, for each fund on its own, and never short. Hold the six funds long in equal shares. Each quarter, cut each fund's share by its 504-day over 63-day volatility when that ratio is below 1, so a fund whose last quarter was more turbulent than its past two years is held at less than its full share, and the rest is in bills. This book earns a higher Sharpe ratio than 1/N of the six held all the time.

**The mechanism.** Moreira and Muir (2017) find that recent volatility predicts the next month's volatility well and the next month's return barely. So when a fund's volatility jumps, its risk rises and its expected return does not rise with it. A holder who cuts the fund then gives up little return for much less risk. With no short leg, a rebound after a sharp fall costs the book only the part of the fund that it sold, not a short position. Who loses to it: a holder who keeps a fixed share through the turbulent quarters carries the extra risk without pay for it.

**The sources.**

- Fuertes, A.-M., Miffre, J. and Fernandez-Perez, A. (2015), "Commodity Strategies Based on Momentum, Term Structure, and Idiosyncratic Volatility", *Journal of Futures Markets* 35(3), 274–297. The family's main source, kept so that the `after the source` split stays the same as for the other members. Its abstract gives a sample from 1985 to 2011, so the sample end is 2011 and the publication 2015 (issue 1544).
- Moreira, A. and Muir, T. (2017), "Volatility-Managed Portfolios", *Journal of Finance* 72(4), 1611–1644 (`docs/literature/volatility-managed-portfolios.md`). The source of the mechanism. Its sample ends in 2015. It scales a factor by the inverse of its recent variance, up and down. This unit can only scale down, as the grammar's `scale` is clipped at 1, and it uses the ratio of volatilities, not of variances.
- Cederburg, O'Doherty, Wang and Yan (2020) (`docs/literature/volatility-managed-portfolios-reply.md`). Out of sample, across many portfolios, the time-series rule helps about as often as it hurts. This is a reason to expect a small gain at most.

**What the dependency graph says.** Of the six funds, only GLD has a report (`docs/tickers/GLD.md`, data through 2026-12-10), and its section 4 says that the latest build has no usable edge into GLD. The thesis uses no graph edge.

**The exact rule.** At the start of each quarter, hold each of the six funds long at 1/6 of the book. Multiply each fund's share by the standard deviation of its daily returns over the last `long` = 504 trading days, divided by that over the last `short` = 63 trading days, clipped at 1. The rest of the book is in bills. The benchmark is 1/N of the six funds held long. The windows are the ones of the unit revised and were not tuned.

**The result expected.** A Sharpe ratio above the 1/N benchmark's over the full sample, and a mean gross exposure below 100%, with a smaller maximum drawdown than the benchmark's.

**What refutes it.** A Sharpe ratio at or below the 1/N benchmark's over the full sample, or after 2011.

## The test

`uv run python scripts/backtest.py commodity-etf-vol-managed`, on Yahoo's daily bars from 2007-01-04 to 2026-12-17 (5,021 periods), rebalanced at the start of each quarter. USO, SLV and GLD have prices before 2007, so the book starts with them, and the DB funds join when their 504-day windows fill. The family now has 3 trials. `--family` reran both earlier members to count them. Their verdicts stay rejected: `commodity-etf-low-volatility` Sharpe +0.04, `commodity-etf-relative-volatility` Sharpe −0.25.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.550 against the level 0.95, over 3 trials. StepM does not reject a zero alpha at a family-wise error of 10%. The maximum drawdown, 61.8%, is over the cap of 50%. After costs and tax, its Sharpe ratio over bills is below the benchmark's.

| Metric | The strategy, net | The six, reset each quarter (the verdict's benchmark) | 1/N of the six, held |
| --- | --- | --- | --- |
| A year | +4.2% | +4.3% | +2.3% |
| Volatility | 16.5% | 18.4% | — |
| Sharpe ratio | +0.23 | +0.23 | +0.13 |
| Max drawdown | −61.8% | −63.1% | −71.3% |
| Beta to the benchmark | 0.86 | 1 | — |
| Mean gross exposure | 92.9% | 100% | 100% |

The costs take 3% of its Sharpe ratio before costs. The FF5 and momentum alpha is +1.6% a year, with a standard error of 3.5%.

**The `after the source` check.** Split at the source's sample end, 2011-12-31:

| Span | Periods | Sharpe ratio | The benchmark's | Mean excess a period |
| --- | --- | --- | --- | --- |
| 2007-01 to 2011-12 | 1,259 | +0.50 | +0.42 | +0.000031 |
| 2012-01 to 2026-12 | 3,762 | +0.26 | +0.28 | −0.000031 |

The small edge before the source's date did not hold after it.

**The thesis did not hold.** Its second refutation happened: after 2011 the Sharpe ratio is +0.26 against the benchmark's +0.28. Over the full sample the two Sharpe ratios are the same to two decimals, +0.234 against +0.233, which is not the gain the claim expected. The change did what it was made for, in its mechanics: the short leg is gone, and with it the loss from the rebounds. The book made +4.2% a year, where the unit revised made −3.4% on the same data. But cutting the turbulent funds bought only a lower volatility, 16.5% against 18.4%, and the return fell with it. The drawdown fell by only 1.3 points. So, in these six funds, a quarter that is turbulent against the fund's own past was not followed by a worse return per unit of risk. This agrees with Cederburg et al. (2020): out of sample, the time-series rule helps about as often as it hurts. Across the three trials of the family, no use of volatility, level, rank against the fund's past, or time-series scale, has earned more than holding the six funds.

## What it did without

- **Scaling up.** Moreira and Muir scale exposure up in calm times as well as down in turbulent ones. The grammar's `scale` is clipped at 1, and the book has no leverage, so this unit scales down only. A scale up in calm quarters would need leverage, which this family does not take.
- **Variance and a month.** Moreira and Muir scale by the inverse of last month's variance, each month. The draw fixed a quarterly horizon, and the unit uses the ratio of two volatilities, as the unit revised did, so that only the form changed.
- **History.** The DB funds start in 2007, and the 504-day window uses two of those years, so for most of the years before the source's sample end, only USO, SLV and GLD are held.

## Datasets wanted

None new. The family's root already records continuous commodity futures with stated rolls (Norgate Data, paid), which would give a longer test over the paper's own years.

## Literature issues opened

None. Fuertes, Miffre and Fernandez-Perez (2015) has [issue 1544](https://github.com/8W9aG/open-familyoffice/issues/1544). Moreira and Muir (2017) and the reply of Cederburg et al. (2020) already have pages in `docs/literature/`.

## Rerun with a registered spread (2026-12-27, #4485)

This strategy holds `DBA`, `DBB`, `DBE` and `USO`, which had no registered spread. So each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2024-01-01 they now pay 4 bp (`DBA`), 5 bp (`DBB`), 24 bp (`DBE`), 9.13 bp (`USO`). The figure for `USO` is a stand-in, and probably too high, because no readable page states its spread. Before that date the estimate stays (`registry/README.md`, `spread`). Both runs end on the same bar. The earlier run is of 2026-12-19, before the harness charged price impact (#3492). So the difference also holds that and other later changes to the harness.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +4.21% | +4.23% |
| Sharpe ratio, net | +0.233 | +0.234 |
| Maximum drawdown | -61.8% | -61.8% |
| Costs, of capital | 5.0% | 4.2% |
| Deflated Sharpe ratio | 0.492 | 0.507 |

The verdict does not change.
