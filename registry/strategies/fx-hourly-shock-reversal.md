# The franc, the yen and the Canadian dollar: fade a large hourly move

Draw `draw-1211164503`: an explore draw for an hourly strategy in the fx market. This thesis was written before any test.

## In brief

- **Claim:** The franc, the yen and the Canadian dollar give back part of a large hourly move against the dollar over the next few hours.
- **Rule:** After an hourly return beyond three standard deviations of the last 120 bars, hold the currency against the move for 4 bars, at most a third of the book each, else bills.
- **Result:** Sharpe -3.13 and -0.8% a year, against bills' +4.4% a year, from 2024 to 2026, with a drawdown of 4.3%; rejected.

## The claim

After an hour in which a currency moves far more than usual against the US dollar, it gives back part of the move over the next few hours. So, for each of CHFUSD, JPYUSD and CADUSD, hold the currency against the direction of a large hourly move for the next 4 hourly bars, and hold bills when no currency had such a move. This rule earns more than bills a unit of risk, after costs.

## The mechanism

A large move in one hour is often a liquidity shock and not news: stop-loss orders that fire one after another, a fund that must hedge at once, or a dealer who must lay off a large client order. The traders who demand liquidity in that hour push the price past the level that the dealers think is fair. When the pressure stops, the price moves back part of the way. The rule supplies liquidity in that hour and is paid for the risk. The traders who lose to it are the impatient traders who trade into the shock. Mancini, Ranaldo and Wrampelmeyer (2013, `docs/literature/fx-liquidity.md`) show that FX liquidity varies over time and is priced, which is the risk that this rule carries.

The currency market trades almost 24 hours on weekdays. So a shock in an hourly bar is an hour of trading, not an overnight gap at the open. That is the test that `commodity-etf-hourly-shock-reversal` could not make: most of its shocks were the first bar of the ETF session, which held the overnight gap and continued. Its write-up asks for a rule that leaves the gaps out. In FX, only the first bar of each week holds a gap (the weekend), which `fx-weekend-gap-reversal` tests on its own.

Related units: `commodity-etf-hourly-shock-reversal` and `commodity-etf-intraday-shock-reversal` (rejected), and `crypto-hourly-shock-rebound` (rejected), fade hourly shocks in other markets. `fx-intraday-momentum-us-close` tests continuation within the day in dollar pairs. No unit fades a large hourly move in currencies.

## The sources

- Borgards, O., Czudaj, R. L. and Hoang, T. H. V. (2021). Price overreactions in the commodity futures market: An intraday analysis of the Covid-19 pandemic impact. *Resources Policy* 71, 101966. <https://doi.org/10.1016/j.resourpol.2020.101966>. It finds, in twenty commodity futures at frequencies up to one hour, that large price moves are followed by moves in the other direction. Its sample end is 2020-06-03, and it was published online on 2021-01-15, as the thesis of `commodity-etf-hourly-shock-reversal` records. Its literature issue is #2061. Its markets are commodity futures, not currencies, so this unit tests whether the claim carries over to another market that trades almost all day. Its thresholds were not read from its text, so this unit does not copy them.
- Mancini, Ranaldo and Wrampelmeyer (2013), `docs/literature/fx-liquidity.md`, for the mechanism only.
- Lo and MacKinlay (1990), `docs/literature/contrarian-profits-overreaction.md`: a contrarian rule can profit from overreaction, and with bid-ask bounce only at lag 1. The rule here holds from the bar after the shock, so bounce in the shock's own close does not pay it.

## What the dependency graph says

No ticker report exists for CHFUSD, JPYUSD or CADUSD in `docs/tickers/`. The draw suggests edges from the build as of 2020-01-01: USDCHF → CHFUSD (lag 4, sign −1), FRED's US three-month rate → CHFUSD (lag 2, monthly), DEXSZUS → CHFUSD (lag 4), DEXJPUS → JPYUSD (lag 5) and MO → JPYUSD (lag 2). They are all daily or monthly edges, and none of them speaks to hourly returns. The thesis uses none of them.

## The exact rule

- Tickers: `CHFUSD`, `JPYUSD` and `CADUSD`, each a foreign currency priced in US dollars, with Yahoo Finance's hourly bars (about 730 days).
- Horizon: hourly. The rule acts on each bar.
- Signal: `z = return(price, 1) / volatility(price, 120)`, the bar's return over the standard deviation of the last 120 one-bar returns (5 trading days of 24 bars). This is a z-score with its mean set to zero, the same form as the commodity unit.
- Shock: a bar with `z > 3` is an up shock, and a bar with `z < −3` is a down shock. The threshold is higher than the commodity unit's 2, because hourly currency returns have fat tails and a 2 would trade every busy London or New York open. It is chosen before the test and not tuned.
- Score: the count of down shocks in the ticker's last 4 bars less the count of up shocks: `difference(sum(lt(z, −3), 4), sum(gt(z, 3), 4))`. With `side: sign`, a ticker is held long after a down shock and short after an up shock, for the 4 bars that follow. A ticker whose score is 0 is not held.
- Sizing: equal weights among the tickers held, each capped at a third of the book (`cap: 0.3333`), and the rest in bills.
- Benchmark: `cash`, the bill rate. The rule is long and short and holds bills most of the time.
- Parameters: `one: 1`, `window: 120`, `high: 3`, `low: −3`, `hold: 4`, `cap: 0.3333`. None were tuned.
- Source: `Borgards, Czudaj and Hoang (2021)`, sample end 2020-06-03, published 2021-01-15. Yahoo's hourly bars start long after that date, so the whole test is after the source.

## The result expected, and what refutes it

Expected: a positive mean return after costs in the hours that the rule holds a currency, and a Sharpe ratio after costs above bills.

Refuted if the mean excess return over bills after costs is at or below 0, or if the deflated Sharpe ratio is below the harness's level. A gross return that is positive but smaller than the cost of the trades refutes the rule as a strategy, not the reversal.

The main risks: many hourly shocks in currencies are scheduled news, such as US payrolls, CPI or a central bank's decision, and the move after news tends to continue, not reverse. The volatility of the last 120 bars mixes the quiet Asian hours with the busy London and New York hours, so shocks gather at the London open and at US data releases. And about 730 days of bars are too few to judge a small edge (#1360).

## The result

The test: `scripts/backtest.py fx-hourly-shock-reversal`, on Yahoo Finance's hourly bars of CHFUSD, JPYUSD and CADUSD from 2024-03-04 to 2026-12-11 (17,248 bars), with idle cash at FRED's three-month bill rate. The rule holds short positions, which the tax rules here don't cover, so the result is before tax.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.000 against the level 0.95, over 1 trial, and the mean excess over bills after costs is −0.000008 a bar.

| Metric | Strategy, net | Bills |
| --- | --- | --- |
| Total | −2.2% | +12.6% |
| A year | −0.8% | +4.4% |
| Volatility | 1.6% | 0.2% |
| Sharpe ratio | −3.13 | — |
| Max drawdown | −4.3% | 0.0% |

The book holds at least one currency in 12% of bars, with a mean gross exposure of 6%. In the bars that it holds a currency, its return is −0.52 bp a bar against bills. Costs come to 11.5% of capital over the record, and the harness's trading-speed check finds that they take 123% of the Sharpe ratio before costs.

**After the source.** Yahoo's hourly bars start in 2024, so every bar is after the source's sample end, 2020-06-03. After it, the mean excess over bills is −0.000008 a bar. There is no span before it to compare.

**The thesis did not hold.** A check outside the harness, on the same bars, counts the shocks and reads each currency's return in the bars that the rule holds it, before costs. Shocks are 1.5% to 1.7% of each currency's bars (CHFUSD 272, JPYUSD 284, CADUSD 260), close to the 1% to 2% that the threshold of 3 aimed at. Only 8 to 17 of them are the first bar after the weekend, so the test is mostly of shocks within trading hours, as the thesis wanted. Before costs, CHFUSD made −0.40 bp a held bar, JPYUSD −1.04 bp and CADUSD +0.54 bp. Over the 4 bars after a shock, the franc and the yen continued: after an up shock JPYUSD rose a further 6.5 bp, and after a down shock it fell 3.1 bp. Only the Canadian dollar reversed, by about 2.3 bp either way, which is less than the cost of the round trip.

The shocks gather at 12:00 to 15:00 UTC, the hours of US data releases and the New York open. So most of them are news, and news continues, which is the risk the thesis named. The reversal in commodity futures that the source finds does not carry over to the franc and the yen in these hours.

## What the unit had to do without

- A long sample. Yahoo keeps about 730 days of hourly bars, so the record covers under three years and holds about 800 shocks (#1360).
- A news calendar. A rule that left out the hours of scheduled US releases would test the liquidity shocks that the mechanism names, apart from news. That is a new trial for a later draw, not a change to this one.
- The source's own thresholds and holding period, which were not read from its text, so the threshold of 3 and the 4-bar hold are this unit's own.

## Wanted

- Hourly bars of the dollar pairs from 2003, from Dukascopy, so that the reversal after a shock can be told from noise and from its cost. See `wanted` in the spec.

## Literature

- Issue #2061: a review of Borgards, Czudaj and Hoang (2021), already open. The other sources have pages in `docs/literature/`, so no new issue is opened.
