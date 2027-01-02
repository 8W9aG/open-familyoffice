# Low-volatility commodity ETFs over high-volatility ones, held a quarter

Draw `draw-1203022009`: explore, commodities, quarterly.

## In brief

- **Claim:** Calm commodity funds earn more than volatile ones.
- **Rule:** At the start of each quarter, hold the two least volatile of DBA, DBB, DBE, USO, SLV and GLD long and the two most volatile short, over 252 days.
- **Result:** Sharpe +0.03 against the benchmark's +0.22 from 2007 to 2026, with a drawdown of 36% against 63%; rejected.

## Thesis

**The claim.** Among six US-listed commodity funds (DBA, DBB, DBE, USO, SLV, GLD), the two with the lowest past-year volatility earn more over the next quarter than the two with the highest. A book long the two calm funds and short the two volatile ones earns a positive excess return.

**The mechanism.** Fuertes, Miffre and Fernandez-Perez (2015) find that commodity futures with high idiosyncratic volatility earn less than those with low idiosyncratic volatility, as in stocks. Two causes are put forward for this low-volatility effect. Investors who like lottery-like payoffs overpay for the volatile contracts. And investors who cannot borrow buy volatile assets for exposure, in place of leverage. The losers are the investors who hold the volatile funds for their upside, such as retail holders of USO and SLV.

**The sources.** Fuertes, A.-M., Miffre, J. and Fernandez-Perez, A. (2015), "Commodity Strategies Based on Momentum, Term Structure, and Idiosyncratic Volatility", *Journal of Futures Markets* 35(3), 274–297, March 2015. Its abstract states a sample "over the 1985 to 2011 period". So the sample end is 2011 and the publication 2015. The full text could not be read (the publisher and the repository refused automated reads), so the paper's exact IVol estimate, ranking window and quantiles are not used here.

**The exact rule.** At the start of each quarter, score each fund on the inverse of the standard deviation of its daily returns over the last `window` = 252 trading days. Hold the `holdings` = 2 highest scores (the calmest) long and the 2 lowest (the most volatile) short, in equal shares, half the gross on each side. The benchmark is 1/N of the six funds held long.

**What it does without.** Total volatility stands in for idiosyncratic volatility: the grammar has no regression on a commodity factor. Six funds, not 27 futures, so each leg has only two funds. The 252-day window is my choice, not the paper's.

**The result expected.** A positive mean excess return over the benchmark, with a Sharpe ratio of the long-short book above 0, and a positive mean after the source's sample end (2012 on).

**What refutes it.** A long-short Sharpe ratio at or below 0 over the full sample, or a mean excess at or below 0 after 2011.

## The test

`uv run python scripts/backtest.py commodity-etf-low-volatility`, one trial, on Yahoo's daily bars from 2007-07-03 to 2026-12-02 (4,886 periods), rebalanced at the start of each quarter.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.741 against the level 0.95, over 1 trial. StepM rejects a zero alpha at a family-wise error of 10%, but the mean excess over the benchmark after costs is −0.000140 a period.

| Metric | The strategy, net | Buy and hold of the six | 1/N of the six |
| --- | --- | --- | --- |
| A year | +1.1% | +3.8% | +2.1% |
| Volatility | 13.6% | 18.9% | — |
| Sharpe ratio | +0.03 | +0.21 | +0.21 |
| Max drawdown | −35.4% | −58.0% | −71.4% |
| Beta to the benchmark | −0.33 | 1 | — |
| Mean gross exposure | 100.9% | 100% | 100% |

The costs take 21% of the Sharpe ratio before costs.

**The `after the source` check.** Split at the source's sample end, 2011-12-31:

| Span | Periods | Sharpe ratio | The benchmark's | Mean excess a period |
| --- | --- | --- | --- | --- |
| 2007-07 to 2011-12 | 1,135 | +0.53 | +0.38 | −0.000130 |
| 2012-01 to 2026-12 | 3,751 | +0.05 | +0.26 | −0.000143 |

The edge did not hold after the source's date. The long-short book had a Sharpe ratio of +0.53 in the paper's own years, and only +0.05 after them.

**The thesis did not hold.** It named a mean excess at or below 0 after 2011 as a refutation, and that mean is −0.000143 a period. The full-sample Sharpe ratio, +0.03, is above 0 but indistinguishable from it. The book has a beta of −0.33 to the long-only benchmark, so most of its shortfall to the benchmark is the commodity premium it gave up. But even as a market-neutral book, its +0.05 Sharpe ratio after 2011 is no evidence of a low-volatility premium in these funds.

A probable cause, not checked here: with six funds, the ranking may seldom change. Gold and agriculture funds are usually calmer than oil and silver funds, so the book may be mostly a fixed bet long the one pair against the other, not a rotation on a signal. The weights by quarter were not read.

## What it did without

- **Idiosyncratic volatility.** Total volatility stands in for it. The grammar has no regression of a fund's returns on a commodity factor.
- **A broad cross-section.** Six funds, not the paper's 27 futures, so each leg has two funds, and the rank seldom changes.
- **The paper's own rule.** Its full text could not be read, so the window (252 days), the quantile (top and bottom 2 of 6) and the holding period (a quarter, from the draw) are not the paper's.
- **History.** The DB funds start in 2007, so the span before the source's sample end is only four and a half years.

## Datasets wanted

Recorded under `wanted` in the YAML: continuous commodity futures with stated rolls (Norgate Data, paid), for a cross-section of about 27 contracts from 1985, on which the paper's idiosyncratic volatility could be estimated.

## Literature issues opened

- [Issue 1544](https://github.com/8W9aG/open-familyoffice/issues/1544): Fuertes, Miffre and Fernandez-Perez (2015).

## Rerun with a registered spread (2026-12-27, #4485)

This strategy holds `DBA`, `DBB`, `DBE` and `USO`, which had no registered spread. So each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2024-01-01 they now pay 4 bp (`DBA`), 5 bp (`DBB`), 24 bp (`DBE`), 9.13 bp (`USO`). The figure for `USO` is a stand-in, and probably too high, because no readable page states its spread. Before that date the estimate stays (`registry/README.md`, `spread`). Both runs end on the same bar. The earlier run is of 2026-12-19, before the harness charged price impact (#3492). So the difference also holds that and other later changes to the harness.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +1.07% | +1.10% |
| Sharpe ratio, net | +0.033 | +0.035 |
| Maximum drawdown | -35.8% | -35.5% |
| Costs, of capital | 11.4% | 10.7% |
| Deflated Sharpe ratio | 0.190 | 0.197 |

The verdict does not change.
