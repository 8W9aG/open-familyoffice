# The Canadian dollar catches up with oil

Draw `draw-1210190218`: an explore draw for a daily strategy in the currency market. Its suggestions put first the pairs that few strategies use: USDCHF, USDCAD, GBPUSD, USDJPY and NZDUSD, from `yahoo-finance`. This thesis was written before any test.

## In brief

- **Claim:** When crude oil and USDCAD moved the same way over a month, the Canadian dollar catches up with oil.
- **Rule:** Each day, hold USDCAD against oil's 21-day move while USDCAD moved with oil over those 21 days, else bills.
- **Result:** Sharpe -0.30 against USDCAD's +0.03 from 2003 to 2026, with a drawdown of 27% against 29%; rejected.

## The claim

When crude oil and the US dollar's price in Canadian dollars (USDCAD) moved the same way over the last month, the Canadian dollar hasn't followed oil yet, and it catches up. So each day, when both crude oil and USDCAD rose over the last 21 daily bars, hold USDCAD short (the Canadian dollar long). When both fell, hold USDCAD long. When they moved in opposite directions, as they usually do, hold bills. The rule's excess return over bills is above 0.

## The mechanism

Oil is Canada's largest export, so a higher oil price raises Canada's terms of trade and the Canadian dollar's value. Ferraro, Rogoff and Rossi find that the daily oil price change explains the day's change in the Canadian dollar against the US dollar. Usually USDCAD falls when oil rises. A month in which both rose, or both fell, is a month in which other news (US rates, risk appetite, the dollar's own trend) pushed the currency against oil. If currency traders take time to put an oil shock into the price, or if the other news fades faster than the oil price does, the Canadian dollar returns to oil's side. The ones who lose to the rule are traders who extrapolate the currency's own recent trend against the commodity.

Two things cut against the rule. First, Ferraro, Rogoff and Rossi find that the relation is mostly contemporaneous: lagged oil changes forecast the currency much less well than same-day changes. Second, two commodity-currency rules in this registry were rejected: `aud-copper-trend` and `aud-copper-own-trend` held the Australian dollar while copper rose, and `commodity-currencies-lead-commodities` went the other way. This rule differs from them: it trades only the gap between the currency and the commodity, never the commodity's trend alone, and it holds both sides.

## The sources

- Ferraro, Rogoff and Rossi (2015), "Can oil prices forecast exchange rates? An empirical analysis of the relationship between commodity prices and exchange rates", *Journal of International Money and Finance*. Volume 54, June 2015 (doi:10.1016/j.jimonfin.2015.03.001; Crossref lists no retraction). Its text couldn't be read for this unit: the NBER site was down and the publisher refused the fetch. So this thesis gives neither its sample end nor its publication day, and the spec has no `source`. Its findings are stated here as they are commonly cited, not as read.
- Chen and Rogoff (2003) and Chen, Rogoff and Rossi (2010): commodity currencies follow the prices of their exports, and move before them at a quarterly horizon. These are the sources of `aud-copper-trend`.
- `aud-copper-trend`, `aud-copper-own-trend` and `commodity-currencies-lead-commodities` in this registry.

## What the dependency graph says

Nothing direct. `docs/tickers/` has no page for USDCAD or CL, and `registry/graphs/all.json` lists `yahoo-finance/USDCAD=X` as a member but commits no edges. The rule reads crude oil as a signal because of the papers above, not because of a graph edge, so the thesis uses no edge and the spec has no `edges`.

## The exact rule

- Ticker: USDCAD (Yahoo Finance `USDCAD=X`). It earns the US less the Canadian short rate as carry (#1081) and pays the issuer's spread.
- Signal: crude oil's front-month close (Yahoo Finance `CL=F`), read only as a series, at its last value visible at each USDCAD bar.
- Each day: let `o` be oil's return over its last 21 closes, and `u` USDCAD's return over its last 21 bars.
  - `o > 0` and `u > 0`: hold USDCAD short.
  - `o < 0` and `u < 0`: hold USDCAD long.
  - Otherwise: bills.
- Score: `0 − o`, with `side: sign`, so the side is always against oil's move.
- Parameters: `window: 21`, `zero: 0`. They are chosen before the test. No other value is run.
- Benchmark: the harness's benchmark for the pair.

## The result expected, and what refutes it

Expected: the Sharpe ratio is above 0, and above the benchmark's, and the verdict is not rejected.

Refuted: the Sharpe ratio is 0 or less, or the verdict is rejected. If the rule earns only in the span before the source's sample end and not after it, the edge was already gone when it was published.

## The result

Rejected. Run on 2003-10-20 to 2026-12-09, 6,020 daily bars, as one trial (`backtests/cad-oil-catch-up.json`).

| Measure | The rule | USDCAD bought and held |
| --- | --- | --- |
| Return a year, net | +0.3% | +1.6% |
| Volatility | 4.8% | 8.5% |
| Sharpe ratio | -0.29 | +0.02 |
| Maximum drawdown | -23.4% | -28.8% |

- The rule was in the market 37% of the days, so the gap between oil and the currency is common, not rare. Turnover was 0.17 a day.
- On its days in the market, its mean return was -0.005% a day (null p = 0.96 against random days in the market): the Canadian dollar didn't catch up with oil. The return a year is below bills, so the Sharpe ratio is below 0.
- The deflated Sharpe ratio is 0.08, StepM doesn't reject a zero alpha, and the mean excess over the benchmark is below 0.
- The look-ahead oracle passed.

The thesis didn't hold. A month in which USDCAD moved with oil, against its usual relation, isn't followed by a return to that relation on the next days. This agrees with what Ferraro, Rogoff and Rossi are cited as finding: the relation between oil and the Canadian dollar is contemporaneous, and past oil moves forecast little. With `aud-copper-trend`, `aud-copper-own-trend` and `commodity-currencies-lead-commodities`, it is the fourth commodity-currency rule here at a monthly or quarterly window to be rejected. The spec has no `source`, so there is no after-the-source check.

## What the unit had to do without

- The source's own text: its sample end, its publication day, and its exact lagged-oil results weren't read (see the sources).
- Western Canadian Select: Canada exports heavy crude priced at a discount to WTI, and the discount moves. WTI is a proxy for the price Canada earns.
- Only one window, 21 days, was run. A shorter window, nearer to the daily relation, may behave differently, but it would be a new trial in this family.

## Literature issues

- Issue #2585, for Ferraro, Rogoff and Rossi (2015), whose text this unit couldn't read.

## Rerun with a spread in every month (2026-12-27, #1358)

Yahoo's daily bars of a currency pair have no high or low after 2010-08-03, so the harness can't estimate a spread from them. The registry's quoted spreads held only from 2024. So each fill of a pair from 2010-09 to 2023-12 paid no spread. The quoted spreads now hold from 2010-09-01 (`registry/README.md`, `spread`). Only a fill before that date still pays an estimate from the bars' ranges, so an older remark here on estimated spreads up to 2024 holds only up to 2010-08. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +0.28% | +0.04% |
| Sharpe ratio, net | -0.298 | -0.349 |
| Maximum drawdown | -27.0% | -28.7% |
| Costs, of capital | 44.0% | 48.5% |
| Deflated Sharpe ratio | 0.076 | 0.047 |

The verdict does not change.
