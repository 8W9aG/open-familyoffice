# Time-series momentum on six commodity funds, capped at a third, with a 10-month moving-average filter

A new trial in the `time-series-momentum` family, from `draw-1211210751`, a revise draw on `time-series-momentum-long-capped-trend` in the commodities market at the monthly horizon. Every earlier unit stays published unchanged. This thesis was written before any test.

## In brief

- **Claim:** On six commodity funds, a 10-month moving-average filter with capped inverse-volatility weights beats 1/N and the family's 252-day-return commodity rule.
- **Rule:** Each month, hold each of GLD, SLV, USO, DBA, DBB and DBE above its 210-day mean, weighted by inverse volatility, capped at a third, else bills.
- **Result:** Sharpe +0.27 against buy and hold's +0.21 from 2005 to 2026, with a drawdown of 53% against 65%; rejected.

## What failed in `time-series-momentum-long-capped-trend`

That unit held those of SPY, TLT, GLD, USO, EURUSD and BTC-USD whose 252-day return was above zero, weighted inverse to their 252-bar volatility and each capped at a third. Its write-up records a net Sharpe ratio of +0.54 against 1/N's +0.66 from each listing, a negative mean excess over its benchmark, and a deflated Sharpe ratio below the level. After the source's sample end in 2009, its Sharpe ratio was 0.75 against the benchmark's 0.79, so the edge didn't hold out of sample. Its verdict is rejected.

Two things in it bear on commodities:

- Its only commodity funds were GLD and USO. USO pays the roll of front-month crude, which is often in contango, so a year of a falling USO price is partly a cost of holding and not a trend.
- A 252-day return reads only the first and the last price of the year. It turns late after a peak: a fund can fall for months and still be above its price of a year earlier. The family's commodity trials all use that signal or a vote that includes it (`time-series-momentum-long-commodities`, `-vol-target`, `-commodities-vote`), and all are rejected.

## The claim

On six commodity funds, a filter on the price against its 10-month (210-weekday) mean, with the parent's sizing (inverse to 252-bar volatility, each capped at a third, the rest in bills), earns a higher net Sharpe ratio than 1/N of the same six funds, and a higher one than `time-series-momentum-long-commodities`, the family's 252-day-return rule on commodity funds.

## The mechanism

A moving average weights every price in the window, so after a peak it falls below the price sooner than the 252-day return turns negative. Commodity funds have long falls (2008, 2011 to 2015, 2020) with high volatility, so an earlier exit should avoid more of each fall. Those who lose to it are holders who keep a commodity through a long fall, such as passive index investors, whose rolls and rebalancing sell late.

The cost is more whipsaw in flat markets: the price crosses its mean more often than the 252-day return changes sign.

## The sources

- Moskowitz, Ooi and Pedersen (2012), reviewed in `docs/literature/time-series-momentum.md`: the family's main source, for trend in commodities. Its sample ends in 2009, and it was published in 2012. The spec's `source` names it, so the harness splits at 2009.
- Hurst, Ooi and Pedersen (2017), reviewed in `docs/literature/century-of-trend-following.md`, for trend in 29 commodities.
- Faber, "A Quantitative Approach to Tactical Asset Allocation", *Journal of Wealth Management* (2007), for the 10-month moving-average filter on asset classes that include commodities. I couldn't read it: SSRN refused the fetch. So this thesis gives it no sample end and no publication date, and a literature issue asks for its review.

## What the dependency graph says

None of the six funds has a research report in `docs/tickers/`, and `registry/graphs/all.json` holds only the build's counts. The rule uses no graph edge, and names none.

## The exact rule

- **Tickers:** GLD, SLV, USO, DBA, DBB and DBE. Their prices start from 2004 to 2007, so each fund can be held only once it has 252 bars.
- **Each month,** hold each fund whose last weekday close is above the mean of its last 210 weekday closes (`window: 210`, about 10 months).
- **Sizing:** the held funds are weighted inverse to their volatility over the last 252 weekday bars, scaled to a gross of 1, and each share is capped at a third (`third: 0.3333`). The rest stays in bills.
- **Benchmark:** 1/N of the six, the harness's default.
- `family: time-series-momentum`.

## The result expected, and what refutes it

Expected: a net Sharpe ratio above 1/N's over the same span, above `time-series-momentum-long-commodities`'s +0.26, and a drawdown shallower than 1/N's.

Refuted if the net Sharpe ratio is at or below 1/N's, or at or below +0.26.

## The result

The test: `uv run python scripts/backtest.py time-series-momentum-commodities-sma-capped --family`, on Yahoo's prices from 2005-12-02 to 2026-12-10 (5,288 periods), with idle cash at the three-month bill rate and UK tax. GLD alone is held until the other five list, in 2006 and 2007.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.248 against the level 0.95, over the family's 24 trials. StepM doesn't reject a zero alpha. The mean excess over the benchmark after costs and tax is −0.000023 a period.

| Metric | This trial, net | `time-series-momentum-long-commodities`, net | Buy and hold (GLD only until the others list, #1184) | 1/N, from each listing |
| --- | --- | --- | --- | --- |
| Total | +167.0% | | +134.0% | |
| A year | +4.8% | +4.2% | +4.1% | +2.6% |
| Volatility | 14.4% | | 18.8% | |
| Sharpe ratio | +0.27 | +0.26 | +0.22 | +0.14 |
| Max drawdown | −53.2% | −38.2% | −64.6% | −71.1% |

Time in market was 90.5%, and the mean gross exposure was 70.5%. Costs came to 26.7% of capital, 13% of the Sharpe ratio before costs. Turnover was 1.29% a rebalance. Capital efficiency was 0.056. Against GLD alone, the competitor check, the mean excess is −0.000227 a period: gold held without a filter did better.

**After the source.** Moskowitz, Ooi and Pedersen's sample ends in 2009. After it, over 4,261 periods, the Sharpe ratio was +0.32 against the benchmark's +0.30, with a mean excess of −0.002% a period: no edge over the benchmark after the source.

**The thesis held only by its letter.** Its refutations were a net Sharpe ratio at or below 1/N's (+0.14) or at or below +0.26. The Sharpe ratio of +0.27 clears both, and the drawdown of 53% is shallower than 1/N's 71%. But the margin over the 252-day-return rule is 0.01, well inside the error of a 21-year sample. The drawdown is deeper than that rule's 38%, so the earlier exit didn't avoid more of the falls. The mean excess over the benchmark is negative, and the DSR, 0.248 over 24 trials, is far below the level. The moving-average filter is no better than the 252-day return on these funds.

The family's records were rerun with this trial, so each counts 24 trials. No member's verdict changed: all stay rejected.

## What it did without

- **Commodity futures.** Six funds stand in for the 24 or more back-adjusted futures that Moskowitz, Ooi and Pedersen used. Five of them list in 2006 and 2007, so the sample has only one full commodity cycle after the first listings, and the funds move together in 2008 and 2020.
- **Faber's paper.** SSRN refused the fetch, so the 10-month window comes from the description of the rule, not from the paper.
- **A roll-free oil series.** USO pays the roll of front-month crude, and the filter can't tell that cost from a trend.

## Literature issues opened

None. #1185 already asks for the review of Faber (2007), and the other sources are reviewed.

## Rerun with a registered spread (2026-12-27, #4485)

This strategy holds `DBA`, `DBB`, `DBE` and `USO`, which had no registered spread. So each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2024-01-01 they now pay 4 bp (`DBA`), 5 bp (`DBB`), 24 bp (`DBE`), 9.13 bp (`USO`). The figure for `USO` is a stand-in, and probably too high, because no readable page states its spread. Before that date the estimate stays (`registry/README.md`, `spread`). Both runs end on the same bar. The earlier run is of 2026-12-19, before the harness charged price impact (#3492). So the difference also holds that and other later changes to the harness.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +4.67% | +4.77% |
| Sharpe ratio, net | +0.263 | +0.270 |
| Maximum drawdown | -53.5% | -53.5% |
| Costs, of capital | 29.5% | 25.3% |
| Deflated Sharpe ratio | 0.089 | 0.094 |

The verdict does not change.
