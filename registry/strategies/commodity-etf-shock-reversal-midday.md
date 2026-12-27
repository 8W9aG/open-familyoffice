# Commodity ETFs: fade a large move in a midday hour, with a hold that ends at the close

Draw `draw-1216065918`: a revise draw for an hourly strategy in the commodities market. It revises `commodity-etf-shock-reversal-flat-night`, so it is a new trial in that unit's family, `commodity-etf-hourly-shock-reversal`, the fourth. This thesis was written before any test.

## In brief

- **Claim:** GLD, SLV and USO give back part of a large move in a midday hour, in the hours before the close.
- **Rule:** After a 10:30, 11:30 or 12:30 bar past two standard deviations, hold the ETF against it for 3 bars to the close, at most a third of the book each, else bills.
- **Result:** Sharpe -1.12 and -1.0% a year, against bills' +1.8% a year, from 2004 to 2026, with a drawdown of 41%; rejected.

## The claim

After an hour of the US session in which a commodity ETF moves far more than usual, the ETF gives back part of the move in the next few hours. So, for each of GLD, SLV and USO, hold the ETF against a large move in the 10:30, 11:30 or 12:30 bar, for 3 bars, so that each hold ends at the 16:00 close of the same session. This rule earns more than bills a unit of risk, after costs.

## What failed in the units that this revises

- `commodity-etf-hourly-shock-reversal` faded every large bar, and was rejected at Sharpe −1.76. Most of its shocks were the session's first bar, which holds the overnight gap, and gaps continued.
- `commodity-etf-intraday-shock-reversal` left out the first bar as a shock, and was rejected at Sharpe −0.48. Its 7-bar holds ran over the night and through the next gap.
- `commodity-etf-shock-reversal-flat-night` was flat over the night, and was rejected at Sharpe −1.20 and −3.4% a year. Its write-up names the cause: "a shock from the day before is held again from the next 10:30 close, for what is left of its 7 bars. That is what doubled the trades." The trades went from 954 to 1,974, and the costs from 82% to 120% of capital.

This revision addresses that cause. A shock counts only when its 3-bar hold fits in what is left of the session. So no hold is cut by the close, and no position opens again on the next day. Each shock pays one spread to open and one to close, and no more.

## The mechanism

A large move in one hour of trading is often a liquidity shock, not news: stop-loss orders that fire one after another, a fund that must trade at once, or a margin call. The traders who demand liquidity in that hour push the price past the level that the holders who stay think is fair. When the pressure stops, the price moves back part of the way, in the hours after it. The rule supplies liquidity in that hour and is paid for the risk. The traders who lose to it are the impatient traders who buy or sell into the shock.

A short hold that ends with the session keeps only the hours closest to the shock, where a reversal should be largest. It leaves out the gap, which carries news that has no relation to the shock.

## The sources

- Borgards, O., Czudaj, R. L. and Hoang, T. H. V. (2021). Price overreactions in the commodity futures market: An intraday analysis of the Covid-19 pandemic impact. *Resources Policy* 71, 101966. <https://doi.org/10.1016/j.resourpol.2020.101966>. It tests twenty commodity futures at frequencies from 1 minute to 1 hour, "from November 20, 2019 to June 3, 2020", and finds that large price moves are followed by moves in the other direction. Its sample end is 2020-06-03, and it was published online on 2021-01-15, as the first unit's thesis records. Its literature issue is #2061.

## What the dependency graph says

`docs/tickers/GLD.md` (data through 2026-12-10) says in section 4 that the latest build has no usable edge into `GLD`. No report exists for `SLV` or `USO`. So this thesis uses no edge from the graph.

## The exact rule

- Tickers: `GLD`, `SLV` and `USO`, with hourly bars from Alpha Vantage (`alpha-vantage-intraday`). The regular session has 7 bars on that grid, which start at 09:30, 10:30, …, 15:30 ET.
- Horizon: hourly. A rule that acts at the clock `c` reads the bars closed by `c`, fills at the close of the bar that starts at `c`, and holds to the close of the next bar (`registry/README.md`, *When a rule acts*).
- Shock: `z = return(price, 1) / volatility(price, 140)`, as in the earlier units. A shock counts only when the rule acts at a clock from 11 to before 14: `and(ge(clock, 11), lt(clock, 14))`. Then the newest bar is the 10:30, 11:30 or 12:30 bar. A down shock is `z < −2`, and an up shock is `z > 2`.
- Score: the count of down shocks in the ticker's last 3 bars less the count of up shocks.
- Hold: 3 bars. A shock in the 11:30 bar is held over the 13:30, 14:30 and 15:30 bars. A shock in the 12:30 bar is held over the 14:30 and 15:30 bars only, because of the gate below.
- Flat over the night: `when: clock(America/New_York) < 15`, as in the third unit. At the next session's first clocks, the last 3 bars hold no counted shock, so nothing opens again.
- Sizing: with `side: sign`, a ticker is held long after a down shock and short after an up shock. Equal weights among the tickers held, each capped at a third of the book (`cap: 0.3333`). The rest is in bills.
- Benchmark: `cash`, the bill rate.
- Parameters: `one: 1`, `window: 140`, `high: 2`, `low: −2`, `hold: 3`, `cap: 0.3333`, `shock_start: 11`, `shock_end: 14`, `last: 15`. The hold and the shock hours follow from the one aim, a hold that fits in the session. They were not tuned on the data.
- Family: `commodity-etf-hourly-shock-reversal`.
- Source: `Borgards, Czudaj and Hoang (2021)`, sample end 2020-06-03, published 2021-01-15.

## The result expected, and what refutes it

Expected: fewer trades than any earlier unit, and a cost a year well below the third unit's, with a positive mean return after costs in the hours that the rule holds an ETF. The earlier units' gross gain was a few basis points a held bar, near the spreads, so the likely result is a loss smaller than the second unit's −1.6% a year, not a gain.

Refuted if the mean excess return over bills after costs is at or below 0, or if the deflated Sharpe ratio, over the family's four trials, is below the harness's level. A gross return that is positive but smaller than the cost of the trades refutes the rule as a strategy, not the reversal.

## The result

The test: `scripts/backtest.py commodity-etf-shock-reversal-midday --family`, on Alpha Vantage's hourly bars of GLD, SLV and USO from 2004-12-20 to 2026-12-15 (38,712 bars), with idle cash at FRED's three-month bill rate. The rule holds short positions, which the tax rules here don't cover, so the result is before tax. The family run also reran the three earlier units on the same bars, so their records now count 4 trials. All three stay rejected: `commodity-etf-hourly-shock-reversal` at Sharpe -1.76 and -18.4% a year, `commodity-etf-intraday-shock-reversal` at Sharpe -0.48 and -1.6% a year, and `commodity-etf-shock-reversal-flat-night` at Sharpe -1.20 and -3.4% a year.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.000 against the level 0.95, over 4 trials. StepM doesn't reject a zero alpha at a family-wise error of 10%.

| Metric | Strategy, net | Third unit, net | Bills |
| --- | --- | --- | --- |
| Total | -14.2% | -53.4% | +49.5% |
| A year | -0.7% | -3.4% | +1.8% |
| Volatility | 2.8% | 4.5% | — |
| Sharpe ratio | -0.98 | -1.20 | — |
| Max drawdown | -38.5% | -57.0% | 0.0% |
| Time in the market | 6.6% | 16.7% | — |
| Costs over the 22 years | 61% of capital | 120% of capital | — |
| Trades | 888 | 1,974 | — |

The third unit's column is from its write-up.

**After the source.** The harness splits the record at the source's sample end, 2020-06-03. Before it, the Sharpe ratio is -0.64 over 27,218 bars, and the mean excess over bills is -0.000017 a bar. After it, the Sharpe ratio of the return is +1.07 over 11,494 bars, but the mean excess over bills is still below zero, at -0.000006 a bar. So the edge did not hold after the source's date. The loss over bills was smaller after it.

**The thesis did not hold, but the revision did what it was meant to do.** The trades fell from 1,974 to 888, fewer than any earlier unit, and the costs fell from 120% to 61% of capital. The loss fell from 3.4% to 0.7% a year, and the drawdown from 57% to 39%. The loss over bills, about 2.5% a year, is smaller than the costs, about 2.8% a year. So before costs, the trades earned a little more than bills, as the thesis expected. That gain is still smaller than the spreads that the trades paid. So the rule is refuted as a strategy on the ETFs, not the reversal.

The family now has four trials and four rejections. Each change took away a cause that the last write-up named. What is left is a small reversal that the ETF spreads take.

## What the unit had to do without

- The source's own thresholds. The 2-sigma threshold is the first unit's. The 3-bar hold and the shock hours follow from the session's length, not from the source.
- A volatility of intraday bars only. The 140-bar volatility still holds the gaps, as in the earlier units.
- Futures. The source trades futures, which trade almost all day, so a hold need not end at a close.
- USO's quoted spread. No page states it, so USO pays the range estimate, which is widest in the volatile bars that the rule trades.

## Wanted

- Hourly bars of the CME futures that the source studies (GC, SI, CL), from Databento. On the futures a hold can be as long as the reversal lasts, and a spread of one tick costs less than an ETF's. See `wanted` in the spec.

## Literature

- Issue #2061: a review of Borgards, Czudaj and Hoang (2021). This revision cites no new source, so it opens no literature issue.

## Rerun with a registered spread (2026-12-27, #4485)

This strategy holds `USO`, which had no registered spread. So each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2024-01-01 it now pays 9.13 bp. The figure for `USO` is a stand-in, and probably too high, because no readable page states its spread. Before that date the estimate stays (`registry/README.md`, `spread`). Both runs end on the same bar. The earlier run is of 2026-12-16, before the harness charged price impact (#3492). So the difference also holds that and other later changes to the harness.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | -1.11% | -1.05% |
| Sharpe ratio, net | -1.142 | -1.118 |
| Maximum drawdown | -41.2% | -41.2% |
| Costs, of capital | 66.7% | 65.7% |
| Deflated Sharpe ratio | 0.000 | 0.000 |

The verdict does not change.
