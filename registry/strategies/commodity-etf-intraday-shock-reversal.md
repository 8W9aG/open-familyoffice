# Commodity ETFs: fade a large hourly move within the session, not the gap

Draw `draw-1211071155`: a revise draw for an hourly strategy in the commodities market. It revises `commodity-etf-hourly-shock-reversal`, so it is a new trial in that unit's family. This thesis was written before any test.

## In brief

- **Claim:** GLD, SLV and USO give back part of a large move in an hour of trading, not the open's gap, over the next session.
- **Rule:** After a bar past two standard deviations, not the session's first, hold the ETF against it for 7 bars, at most a third of the book each, else bills.
- **Result:** Sharpe -0.53 and -1.9% a year, against bills' +1.8% a year, from 2004 to 2026, with a drawdown of 59%; rejected.

## The claim

After an hour within the US session in which a commodity ETF moves far more than usual, the ETF gives back part of the move over the next session. The session's first bar, which holds the overnight gap, does not count as a shock. So, for each of GLD, SLV and USO, hold the ETF against the direction of a large move in an hour of trading for the next 7 hourly bars, and hold bills when no ETF had such a move. This rule earns more than bills a unit of risk, after costs.

## What failed in the unit that this revises

`commodity-etf-hourly-shock-reversal` faded every bar whose return was more than 2 standard deviations from zero, and was rejected: Sharpe −1.74, −18.4% a year against bills' +1.8%. Its write-up found two causes:

- Of each ETF's shocks, 81% (GLD), 81% (SLV) and 68% (USO) were the session's first bar, whose return runs from the close before, so it holds the overnight gap. After a gap up, GLD and SLV rose on average over the next 7 bars, so the short lost. That is continuation, not the reversal that the source finds in futures, which trade almost all day and so have few gaps.
- The book held an ETF in 63% of bars, so the spreads took almost all of the return.

This revision addresses the first cause directly: it counts a shock only in a bar that is an hour of trading, as the source's bars are. It also addresses the second, because about three quarters of the shocks go away, so the book trades and pays spreads less often. It changes nothing else.

The predecessor's write-up also reported that shocks within the session were few, and that their signs disagreed: GLD's reversed, SLV's continued, and USO's falls reversed. This revision was chosen after that was known. So it carries hindsight, and it counts as a second trial in the family, whose deflated Sharpe ratio counts both.

## The mechanism

A large move in one hour of trading is often a liquidity shock, not news: stop-loss orders that fire one after another, a fund that must trade at once, or a margin call. The traders who demand liquidity in that hour push the price past the level that the holders who stay think is fair. When the pressure stops, the price moves back part of the way. The rule supplies liquidity in that hour and is paid for the risk. The traders who lose to it are the impatient traders who buy or sell into the shock.

An overnight gap is different. It is the price's move to news that came while the US market was shut, and the futures traded through that news. So it is not a pressure on the ETF that later stops, and the intraday momentum units find that it continues.

## The sources

- Borgards, O., Czudaj, R. L. and Hoang, T. H. V. (2021). Price overreactions in the commodity futures market: An intraday analysis of the Covid-19 pandemic impact. *Resources Policy* 71, 101966. <https://doi.org/10.1016/j.resourpol.2020.101966>. It tests twenty commodity futures at frequencies from 1 minute to 1 hour, "from November 20, 2019 to June 3, 2020", and finds that large price moves are followed by moves in the other direction. Its sample end is 2020-06-03, and it was published online on 2021-01-15, as the predecessor's thesis records. Its literature issue is #2061.

## What the dependency graph says

No research report exists for `GLD`, `SLV` or `USO` in `docs/tickers/`, and `registry/graphs/all.json` lists the graph's members, not its edges. So this thesis uses no edge from the graph.

## The exact rule

- Tickers: `GLD`, `SLV` and `USO`, with hourly bars from Alpha Vantage (`alpha-vantage-intraday`). The regular session has 7 bars on that grid, which start at 09:30, 10:30, …, 15:30 ET. The first bar's return runs from the close before, so it holds the overnight gap.
- Horizon: hourly. The rule acts on each bar.
- Signal: `z = return(price, 1) / volatility(price, 140)`, as in the predecessor.
- Not the gap: `clock(America/New_York)` at a bar is the start of the bar that the rule acts on next. So the session's first bar (09:30) has a clock of 10.5. A bar counts as an hour of trading when its clock is below 10 or at least 11: `intraday = or(lt(clock, 10), ge(clock, 11))`.
- Shock: a bar of trading with `z > 2` is an up shock, and one with `z < −2` is a down shock. The thresholds are the predecessor's, not tuned.
- Score: the count of down shocks in the ticker's last 7 bars less the count of up shocks: `difference(sum(and(lt(z, −2), intraday), 7), sum(and(gt(z, 2), intraday), 7))`. With `side: sign`, a ticker is held long after a down shock and short after an up shock, for the 7 bars that follow. A ticker whose score is 0 is not held.
- Sizing: equal weights among the tickers held, each capped at a third of the book (`cap: 0.3333`). The rest is in bills.
- Benchmark: `cash`, the bill rate.
- Parameters: `one: 1`, `window: 140`, `high: 2`, `low: −2`, `hold: 7`, `cap: 0.3333`, `first_start: 10`, `first_end: 11`. None were tuned. The two clock bounds only pick out the 09:30 bar.
- Family: `commodity-etf-hourly-shock-reversal`.
- Source: `Borgards, Czudaj and Hoang (2021)`, sample end 2020-06-03, published 2021-01-15.

## The result expected, and what refutes it

Expected: a positive mean return after costs in the hours that the rule holds an ETF, and a Sharpe ratio after costs above bills, both before and after 2020-06-03. The predecessor's split by ETF makes a weak result the likely one: SLV's shocks within the session continued, so its trades should lose, and GLD's and USO's should gain.

Refuted if the mean excess return over bills after costs is at or below 0, or if the deflated Sharpe ratio, over the family's two trials, is below the harness's level. A gross return that is positive but smaller than the cost of the trades refutes the rule as a strategy, not the reversal.

The main risk is still cost. USO has no quoted spread, so it pays the range estimate, which is widest in the volatile bars that the rule trades. The volatility of the 140 bars still holds the gaps, so it is larger than the volatility of an hour of trading, and fewer bars of trading pass the threshold than the 5% of a normal law.

## The result

The test: `scripts/backtest.py commodity-etf-intraday-shock-reversal --family`, on Alpha Vantage's hourly bars of GLD, SLV and USO from 2004-12-20 to 2026-12-10 (38,687 bars), with idle cash at FRED's three-month bill rate. The rule holds short positions, which the tax rules here don't cover, so the result is before tax. The family run also reran `commodity-etf-hourly-shock-reversal` on the same bars, so its record now counts 2 trials. It stays rejected, at Sharpe -1.75 and -18.5% a year.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.000 against the level 0.95, over 2 trials. StepM doesn't reject a zero alpha at a family-wise error of 10%, and the mean excess over bills is -0.000018 a bar.

| Metric | Strategy, net | Predecessor, net | Bills |
| --- | --- | --- | --- |
| Total | -30.5% | -98.9% | +49.4% |
| A year | -1.6% | -18.5% | +1.8% |
| Volatility | 6.8% | 12.3% | — |
| Sharpe ratio | -0.48 | -1.75 | — |
| Max drawdown | -57.2% | -99.0% | 0.0% |

Leaving out the gap did what the revision expected of it on costs. The book holds an ETF in 20% of bars, not 63%, its mean gross exposure is 8%, not 35%, and its costs over the 22 years come to 82% of capital, not 109%. But a smaller loss is not a gain: the rule still earns less than bills.

**After the source.** The harness splits the record at the source's sample end, 2020-06-03. Before it, the Sharpe ratio is -0.33 over 27,214 bars. After it, the Sharpe ratio is +0.12 over 11,473 bars, but the mean excess over bills is still -0.000013 a bar. So the edge did not hold after the source's date either.

**The thesis did not hold.** A check outside the harness, on the same bars, reads each ETF's return before costs in the bars that the rule holds it, with the harness's timing (the position decided after bar k closes earns bar k + 2). It also reads the ETF's move over the 7 bars after each shock's fill.

| ETF | Shocks within the session | Bars held | Gross a held bar | Next 7 bars after an up shock | after a down shock |
| --- | --- | --- | --- | --- | --- |
| GLD | 445 (204 up, 241 down) | 7.0% | +0.27 bp | -13.5 bp (n = 203) | -3.0 bp (n = 241) |
| SLV | 401 (173 up, 228 down) | 6.8% | -1.69 bp | +7.0 bp (n = 172) | -13.1 bp (n = 228) |
| USO | 721 (300 up, 421 down) | 12.1% | +2.02 bp | -0.1 bp (n = 300) | +30.7 bp (n = 421) |

So the predecessor's split by ETF held, as the thesis expected. GLD's up shocks reversed. SLV's shocks continued on both sides, so its trades lost before costs. USO's falls reversed by about 31 bp over a session, but its rises did not. The rule fades both sides of every ETF, so two of the six cases pay and the rest cost spreads. The gross gain is a few basis points a held bar, less than the spreads, and the largest part of it is one case (USO's falls), which is too few trials to build a rule on without more hindsight. That is the result that the thesis named as a refutation of the rule as a strategy, not of every reversal.

## What the unit had to do without

- The source's own thresholds and holding period, as in the predecessor. The 2-sigma threshold and the 7-bar hold are the predecessor's, and were kept so that the gap was the one change.
- A volatility of intraday bars only. The 140-bar volatility still holds the gaps, so it is larger than an hour of trading's, and only 1% to 2% of each ETF's bars are shocks. The grammar has no way to leave out the 09:30 bar from `volatility`.
- Futures. The source trades futures, which trade almost all day. The ETFs have one session, so a 7-bar hold that starts late in the day runs over the night and through the next open's gap, the move that this revision meant to leave out.
- USO's quoted spread. No page states it, so USO pays the range estimate, which is widest in the volatile bars that the rule trades.

## Wanted

- Hourly bars of the CME futures that the source studies (GC, SI, CL), from Databento, so that a shock and its hold are hours of trading with no gap. See `wanted` in the spec.

## Literature

- Issue #2061: a review of Borgards, Czudaj and Hoang (2021). No new source was read for this revision, so no new issue was opened.

## Rerun with a registered spread (2026-12-27, #4485)

This strategy holds `USO`, which had no registered spread. So each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2024-01-01 it now pays 9.13 bp. The figure for `USO` is a stand-in, and probably too high, because no readable page states its spread. Before that date the estimate stays (`registry/README.md`, `spread`). Both runs end on the same bar. The earlier run is of 2026-12-16, before the harness charged price impact (#3492). So the difference also holds that and other later changes to the harness.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | -2.02% | -1.94% |
| Sharpe ratio, net | -0.543 | -0.532 |
| Maximum drawdown | -59.3% | -59.3% |
| Costs, of capital | 86.6% | 85.5% |
| Deflated Sharpe ratio | 0.000 | 0.000 |

The verdict does not change.
