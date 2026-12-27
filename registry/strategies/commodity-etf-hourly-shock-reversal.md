# Commodity ETFs: fade a large hourly move for a session

Draw `draw-1205002353`: an explore draw for an hourly strategy in the commodities market. This thesis was written before any test.

## In brief

- **Claim:** GLD, SLV and USO give back part of a large hourly move over the next session.
- **Rule:** After an hourly return beyond two standard deviations of the last 140 bars, hold the ETF against the move for 7 bars, at most a third of the book each, else bills.
- **Result:** Sharpe -1.98 and -20.6% a year, against bills' +1.8% a year, from 2004 to 2026, with a drawdown of 99%; rejected.

## The claim

After an hour in which a commodity ETF moves far more than usual, the ETF gives back part of the move over the next session. So, for each of GLD, SLV and USO, hold the ETF against the direction of a large hourly move for the next 7 hourly bars (one regular session), and hold bills when no ETF had such a move. This rule earns more than bills a unit of risk, after costs.

## The mechanism

A large move in one hour is often a liquidity shock, not news: stop-loss orders that fire one after another, a fund that must trade at once, or a margin call. The traders who demand liquidity in that hour push the price past the level that the holders who stay think is fair. When the pressure stops, the price moves back part of the way. The rule supplies liquidity in that hour and is paid for the risk. The traders who lose to it are the impatient traders who buy or sell into the shock.

The repository already tests related ideas. `crypto-hourly-shock-rebound` buys crypto after an hourly crash and was rejected. `gold-silver-ratio-hourly` fades a stretch in the gold/silver ratio and was rejected on a short sample. `commodity-etf-intraday-momentum` tests the opposite sign, continuation within the day. No unit fades a large hourly move in commodity ETFs, on both sides, over the long Alpha Vantage history.

## The sources

- Borgards, O., Czudaj, R. L. and Hoang, T. H. V. (2021). Price overreactions in the commodity futures market: An intraday analysis of the Covid-19 pandemic impact. *Resources Policy* 71, 101966. <https://doi.org/10.1016/j.resourpol.2020.101966>. It tests twenty commodity futures at frequencies from 1 minute to 1 hour, "from November 20, 2019 to June 3, 2020". It finds that large price moves are followed by proportional moves in the other direction, and it tests a contrarian strategy that enters short after an upward overreaction and long after a downward one, gross of costs. Its sample end is 2020-06-03. The page gives "Accepted 2020 Dec 14" and an online date of 2021 Jan 15, so it was published on 2021-01-15. Its thresholds and holding periods were read only from a summary, not from the page text, so this unit does not copy them.

The source's sample is short and falls in the pandemic, and its trades are futures, not ETFs. This unit tests whether the reversal holds over twenty years of ETF bars, before and after the source's sample.

## The exact rule

- Tickers: `GLD`, `SLV` and `USO`, with hourly bars from Alpha Vantage (`alpha-vantage-intraday`). The regular session has 7 bars on that grid, from 09:30 to 16:00 ET. The first bar's return runs from the close before, so it holds the overnight gap.
- Horizon: hourly. The rule acts on each bar.
- Signal: `z = return(price, 1) / volatility(price, 140)`, the bar's return over the standard deviation of the last 140 one-bar returns (20 sessions of 7 bars). This is a z-score with its mean set to zero, which is cheaper to compute (the same change as `crypto-hourly-shock-rebound` made).
- Shock: a bar with `z > 2` is an up shock, and a bar with `z < −2` is a down shock. The source's thresholds were not read from its text. So the threshold is this unit's own, chosen before the test: about the largest 5% of moves under a normal law, and fewer than the source's top decile, to pay fewer spreads.
- Score: the count of down shocks in the ticker's last 7 bars less the count of up shocks: `difference(sum(lt(z, −2), 7), sum(gt(z, 2), 7))`. With `side: sign`, a ticker is held long after a down shock and short after an up shock, for the 7 bars that follow, which is one session. A ticker whose score is 0 is not held.
- Sizing: equal weights among the tickers held, each capped at a third of the book (`cap: 0.3333`). So each ETF's trade is the same size however many ETFs are held, and the rest is in bills.
- Benchmark: `cash`, the bill rate. The rule is long and short, and holds bills most of the time.
- Parameters: `one: 1`, `window: 140`, `high: 2`, `low: −2`, `hold: 7`, `cap: 0.3333`. None were tuned.
- Source: `Borgards, Czudaj and Hoang (2021)`, sample end 2020-06-03, published 2021-01-15.

## The result expected, and what refutes it

Expected: a positive mean return after costs in the hours that the rule holds an ETF, and a Sharpe ratio after costs above bills, both before and after 2020-06-03.

Refuted if the mean excess return over bills after costs is at or below 0, or if the deflated Sharpe ratio is below the harness's level. A gross return that is positive but smaller than the cost of the trades refutes the rule as a strategy, not the reversal.

The main risk is cost. The rule trades in the most volatile hours, and USO has no quoted spread, so it pays the range estimate, which grows with the bar's volatility. Another risk is that the first bar of each session holds the overnight gap, so many shocks are gaps at the open. The intraday momentum units find that the open's move continues to the close, which is the opposite of this claim.

## The result

The test: `scripts/backtest.py commodity-etf-hourly-shock-reversal`, on Alpha Vantage's hourly bars of GLD, SLV and USO from 2004-12-20 to 2026-12-03 (38,652 bars), with idle cash at FRED's three-month bill rate. The rule holds short positions, which the tax rules here don't cover, so the result is before tax.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.000 against the level 0.95, over 1 trial. StepM doesn't reject a zero alpha at a family-wise error of 10%, and the mean excess over bills is −0.000122 a bar.

| Metric | Strategy, net | Bills |
| --- | --- | --- |
| Total | −98.9% | +49.3% |
| A year | −18.4% | +1.8% |
| Volatility | 12.3% | 0.2% |
| Sharpe ratio | −1.74 | — |
| Max drawdown | −99.0% | 0.0% |

The mean gross exposure is 35%, and the book holds at least one ETF in 63% of bars. That is far more than the thesis expected. About 6% of each ETF's bars are shocks, not the 5% of a normal law, and the 7-bar hold spreads each shock over a session.

**After the source.** The harness splits the record at the source's sample end, 2020-06-03. Before it, the Sharpe ratio is −1.36 over 27,214 bars. After it, the Sharpe ratio is −2.11 over 11,438 bars, and the mean excess over bills is −0.000175 a bar. The edge did not hold after the source's date, and it was not there before it either.

**The thesis did not hold.** A check outside the harness, on the same bars, reads each ETF's return in the bars that the rule holds it, before costs. GLD made −0.47 bp a held bar, SLV −1.44 bp and USO +0.01 bp. So there is no reversal to pay the spreads, and the loss of about 18% a year is mostly costs. The harness agrees: its costs take 6115% of the Sharpe ratio before costs, which is close to zero.

The same check shows why. Of each ETF's shocks, 81% (GLD), 81% (SLV) and 68% (USO) are on the first bar of the session. Its return runs from the close before, so it holds the overnight gap, and the volatility of the 140 bars mixes gaps with intraday bars. After a gap up in GLD or SLV, the next 7 bars rose on average (+6.7 bp and +11.8 bp), so the rule's short lost. That is the continuation that the intraday momentum units find, not a reversal. Shocks within the session were fewer, and their signs disagreed: GLD's reversed, SLV's continued, and USO's falls within the session reversed (+24.5 bp over the next 7 bars, on 421 shocks).

## What the unit had to do without

- The source's own thresholds and holding period. Only a summary of its rule was read, so the threshold of 2 and the 7-bar hold are this unit's own. The source exits at the next turning point, which a rule on closed bars can't see.
- Futures. The source trades futures, which trade almost all day, so its shocks are not overnight gaps. The ETFs trade only in the US session, so most of this unit's shocks are gaps at the open. A rule that left out the first bar would test the source's claim more closely. That is a new trial for a later draw, not a change to this one.
- USO's quoted spread. No page states it, so USO pays the range estimate, which is widest in the volatile bars that the rule trades.

## Wanted

- Hourly bars of the CME futures that the source studies (GC, SI, CL), from Databento, so that a shock is an hour of trading and not an overnight gap. See `wanted` in the spec.

## Literature

- Issue #2061: a review of Borgards, Czudaj and Hoang (2021).

## Rerun with a registered spread (2026-12-27, #4485)

This strategy holds `USO`, which had no registered spread. So each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2024-01-01 it now pays 9.13 bp. The figure for `USO` is a stand-in, and probably too high, because no readable page states its spread. Before that date the estimate stays (`registry/README.md`, `spread`). Both runs end on the same bar. The earlier run is of 2026-12-16, before the harness charged price impact (#3492). So the difference also holds that and other later changes to the harness.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | -21.19% | -20.58% |
| Sharpe ratio, net | -2.037 | -1.975 |
| Maximum drawdown | -99.5% | -99.4% |
| Costs, of capital | 110.5% | 110.4% |
| Deflated Sharpe ratio | 0.000 | 0.000 |

The verdict does not change.
