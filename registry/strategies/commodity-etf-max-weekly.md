## In brief

- **Claim:** Commodity funds with the smallest one-day jump last month beat those with the biggest over the next week.
- **Rule:** Each week, hold the two of DBA, DBB, DBE, USO, SLV and GLD with the smallest 21-day maximum daily gain long and the two with the largest short.
- **Result:** Sharpe −0.33 against the six funds' +0.16 from 2006 to 2026, with a drawdown of 64% against 58%; rejected.

## Thesis

**The claim.** Among six US-listed commodity funds (DBA, DBB, DBE, USO, SLV, GLD), the two whose largest one-day gain over the last month was the smallest earn more over the next week than the two whose largest one-day gain was the biggest. A book long the two low-MAX funds and short the two high-MAX funds, rebalanced each week, earns a positive excess return.

**The mechanism.** Bali, Cakici and Whitelaw (2011) find that stocks with the largest maximum daily return in the past month earn less in the next month. Their explanation is lottery demand: some investors overpay for an asset that has just shown a very large one-day gain, because they overweight a small chance of another one. Commodity funds have such buyers. Retail flows went into USO in April 2020 and into SLV in the "silver squeeze" of January 2021, each after a jump. If such buyers push a fund above its value after a jump, the fund gives back part of the push in the following days, and a fund with no jump does not. The losers are the buyers who chase the last large move. The rule acts each week, not each month, because a fund's price is tied to its futures by creation and redemption, so a push in its price should not last as long as a push in a single stock's.

**The sources.** Bali, T. G., Cakici, N. and Whitelaw, R. F. (2011), "Maxing out: Stocks as lotteries and the cross-section of expected returns", *Journal of Financial Economics* 99(2), 427–446. It is in issue #2451, which is not reviewed yet, and this unattended run did not read it. So the thesis gives the publication year, 2011, from the journal's volume, and no sample end. The rule here moves its signal from stocks to commodity funds; that move is this unit's own assumption, not the paper's finding.

**Related units.** On the same six funds, `commodity-etf-low-volatility` (quarterly, 252-day volatility) and `commodity-etf-skewness` (monthly, 252-day skewness) were both rejected, with Sharpe ratios of +0.03 and −0.20. MAX over 21 days is correlated with volatility, but it reads a shorter window and only the largest gain, and it is rebalanced each week. A third rejection on this universe would say that the six funds' tails carry no next-period signal at any of the three horizons.

**What the dependency graph says.** No report in `docs/tickers/` covers these six funds, and the graph's edges are on the Modal Volume, not in this checkout. The rule uses no edge.

**The exact rule.** At the start of each week, score each fund on the negative of the largest one-day change in its close over the last `window` = 21 daily bars. Hold the `holdings` = 2 highest scores (the smallest maximum gain) long and the 2 lowest (the largest maximum gain) short, in equal shares, half the gross on each side. The benchmark is 1/N of the six funds held long.

**The result expected.** A long-short Sharpe ratio above 0 over the full sample, and a positive mean excess after the source's publication (2012 on).

**What refutes it.** A long-short Sharpe ratio at or below 0 over the full sample, or a mean excess at or below 0 after 2011-12-31.

## The test

`uv run python scripts/backtest.py commodity-etf-max-weekly`, one trial, on Yahoo's daily bars from 2006-05-16 to 2026-12-09 (5,175 periods), rebalanced at the start of each week. The grammar already had each operator that the rule needs (`max`, `return`, `difference`), so no code changed.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.085 against the level 0.95, over 1 trial. StepM does not reject a zero alpha at a family-wise error of 10%. The mean excess over the benchmark after costs is −0.000404 a period.

| Metric | The strategy, net | Buy and hold of the six | 1/N of the six |
| --- | --- | --- | --- |
| A year | −3.2% | +5.3% | +1.5% |
| Volatility | 13.5% | 22.8% | — |
| Sharpe ratio | −0.30 | +0.27 | +0.08 |
| Max drawdown | −61.4% | −59.2% | −71.7% |
| Mean gross exposure | 100.1% | 100% | 100% |

The benchmark holds USO, SLV and GLD only until DBA, DBB and DBE list (the `benchmark tickers` warning). The trading-speed warning says that the costs take 173% of the Sharpe ratio before costs. So before costs the book earned a small positive return, and the weekly turnover of four of six funds turned it into a loss. The alphas on the Fama–French five factors with momentum (−3.3% a year, standard error 2.8%) and on Carhart's four (−3.2%, 2.8%) are not distinguishable from 0, with an R² under 5%. The book's beta to the benchmark is −0.19.

**The `after the source` check.** Split at the source's publication, 2011-12-31:

| Span | Periods | Sharpe ratio | The benchmark's | Mean excess a period |
| --- | --- | --- | --- | --- |
| 2006-05 to 2011-12 | 1,419 | −0.23 | +0.45 | −0.000617 |
| 2012-01 to 2026-12 | 3,756 | −0.15 | +0.29 | −0.000323 |

The edge did not hold after the source's date, and it did not hold before it.

**The thesis did not hold.** Both refutations that it named came true. The full-sample Sharpe ratio is −0.30, at or below 0, and the mean excess after 2011-12-31 is −0.000323 a period, at or below 0.

This is the third rejection of a tail signal on these six funds, after `commodity-etf-low-volatility` (quarterly, Sharpe +0.03) and `commodity-etf-skewness` (monthly, Sharpe −0.20). Over a quarter, a month and a week, the size of a fund's past moves has not told which fund earns more next. A probable cause, not checked here, is that with six funds a sort on the largest daily gain mostly ranks the sector that last had news, such as oil in 2020 or silver in 2021. The funds' prices are tied to their futures by creation and redemption, so a retail push into a fund's shares moves the futures with it, and leaves no gap in the fund to close. The weights by week were not read.

## What it did without

- **A broad cross-section.** Six funds, not a few thousand stocks or about 25 futures, so each leg holds a third of the universe and the sort is coarse. DBE and USO both hold crude oil.
- **The source's own reading.** This unattended run did not read Bali, Cakici and Whitelaw (2011), so the split is at the publication year and not at its sample end.
- **Futures.** The rule ranks the funds' returns, not front-month futures returns. A test on back-adjusted futures would have a wider cross-section and years before 2006.

The `wanted` entry in the spec asks for back-adjusted futures from Norgate Data.

## Literature

- Issue #2451 already asks for a review of Bali, Cakici and Whitelaw (2011), the source of this rule, so no new issue was opened.

## Rerun with a registered spread (2026-12-27, #4485)

This strategy holds `DBA`, `DBB`, `DBE` and `USO`, which had no registered spread. So each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2024-01-01 they now pay 4 bp (`DBA`), 5 bp (`DBB`), 24 bp (`DBE`), 9.13 bp (`USO`). The figure for `USO` is a stand-in, and probably too high, because no readable page states its spread. Before that date the estimate stays (`registry/README.md`, `spread`). Both runs end on the same bar. The earlier run is of 2026-12-16, before the harness charged price impact (#3492). So the difference also holds that and other later changes to the harness.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | -3.73% | -3.38% |
| Sharpe ratio, net | -0.355 | -0.327 |
| Maximum drawdown | -65.4% | -63.5% |
| Costs, of capital | 95.7% | 92.3% |
| Deflated Sharpe ratio | 0.054 | 0.069 |

The verdict does not change.
