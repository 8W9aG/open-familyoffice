# The yen and the franc carry on after US CPI and payrolls

Draw `draw-1223004201`: an explore draw for a daily strategy in the FX market. This thesis was written before any test.

## In brief

- **Claim:** The yen's and the franc's moves on US CPI and payroll days carry on for a week.
- **Rule:** Hold each currency for five days in the direction of its release-day move, else bills.
- **Result:** Return -3.9% a year against bills' +2.3% from 1996 to 2026, with a Sharpe of -0.89 and a drawdown of 76%; rejected.

## The claim

On the day of a US CPI or Employment Situation release, the yen and the franc move against the dollar with the news. That move carries on over the next week. So a rule that holds each currency for five days in the direction of its own release-day move earns more than bills, after spreads and carry.

## The mechanism

- **The news is about US rates.** CPI and payrolls are the two monthly releases that say most about the Fed's next steps. The yen and the franc have low short rates of their own, so their price in dollars moves with the expected US rate.
- **Some of the flow is slow.** Brooks, Katz and Lustig (2018) find that US Treasury yields drift in the direction of the surprise for days after an FOMC decision. They explain it by bond-fund investors who act late and dealers with little capital to absorb the flow. If yields also drift after CPI and payrolls, the two currencies follow. Hedgers who change their hedge ratios at set dates, and carry traders who close only at a stop-loss, add to the slow flow.
- **Who loses.** The investors and hedgers who trade in the days after the release, at prices that already moved.
- **The case against.** Spot FX is one of the most liquid markets, and scheduled news can be priced in minutes. Then the release-day move holds all of the news, and nothing is left for a rule that enters a day later. Andersen, Bollerslev, Diebold and Vega (2003) study that speed (open issue #1375). Also, `haven-fx-weekly-continuation` followed every week's move in the same two currencies and was rejected. This thesis says only that a move made by scheduled news continues, not every move.

## The sources

- **Brooks, Katz and Lustig (2018), "Post-FOMC announcement drift in U.S. bond markets"**, NBER Working Paper 25127, is the main source, for the mechanism only. `metals-post-fomc-drift` records its baseline sample end, 2008-10-29, and its publication year, 2018. #1139 holds its review. It studies Treasury yields after FOMC decisions. It does not test currencies, CPI or payrolls.
- **Event studies** ([review](../../docs/literature/event-studies.md)). An event-driven rule may class an event only by what is known before the trade. Here the sign is the pair's own release-day return, known at that day's close, before the order.
- No source gives this rule. The step from yields after the FOMC to currencies after CPI and payrolls is this thesis's own.

This was an unattended run, so no web page was read. The dates above come from the write-up of `metals-post-fomc-drift`.

## What the dependency graph says

No ticker report covers `JPYUSD` or `CHFUSD`, so there is no section 4 to read. The draw suggested edges from the build of 2020-01-01. Two of them, `fred/DEXJPUS -> JPYUSD=X` (lag 5, sign −1) and `USDCHF=X -> CHFUSD=X` (lag 4, sign −1), say that each currency's own move continues four or five days later. The thesis agrees with their signs. It doesn't rest on them: `haven-fx-weekly-continuation` tested them and was rejected. So the spec names no edge.

## The exact rule

- **Tickers:** `JPYUSD` and `CHFUSD`, daily. **Benchmark:** bills (`cash`).
- **Events:** `macro-calendar`'s `release.10` (CPI) and `release.50` (the Employment Situation), at 08:30 ET.
- **The release bar** is the daily bar that closes at 00:00 UTC after the release: a release came in the 24 hours before its close.
- **Score:** over the last 5 bars, the count of release bars on which the pair rose, less the count of those on which it fell.
- **Side:** long when the score is above zero, short when it is below, and bills when it is zero. When two releases fall within 5 bars and the pair moved opposite ways, they cancel.
- **Timing:** the rule acts after the release day's close, fills at the next day's close, and holds for 5 bars. So it doesn't earn the release day or the day after it.
- **Sizing:** equal shares of the pairs held, so one pair alone gets the whole book.
- **Parameters:** `day_hours: 24` and `hold: 5`, one trading week. They were set before the test, and no other value is tried.

## The result expected, and what refutes it

Expected: a small positive Sharpe ratio over bills, about +0.1 to +0.3, with a position on about half of the days.

Refuted if the net Sharpe ratio over bills isn't above zero over the whole sample, or if the mean excess over bills after 2008-10-29 isn't above zero. Also refuted if random exposure of the same size does as well (the harness's exposure test).

## The test

`uv run python scripts/backtest.py haven-fx-cpi-payroll-drift`, on daily bars from 1996-11-12 to 2026-12-22 (7,827 bars). CHFUSD joins when its Yahoo series starts, in 2003.

**The spec was run twice, because the first one didn't say the thesis.** The first spec marked the release bar with `after(release, 24 hours)`. At an earlier bar, that operator counts from the start of the bar's day, not from its close. So it paired a release with the return of the day after. It also missed every Friday payroll release, because the next decision comes after the weekend. Its time in the market gave the fault away: 17%, not the half that this thesis expected. That run was rejected too, with a Sharpe ratio of -0.64. The new `during` operator (#3864) marks the bar whose return holds the event. The rule and its parameters are as the thesis gives them, and only the operator changed. The record counts one trial. With the faulty run it is two, and the verdict is the same.

## The result

**Verdict: `rejected`.** The deflated Sharpe ratio is 0.000, against the level of 0.95. StepM doesn't reject a zero alpha. The drawdown is over the cap of 50%.

| | The rule, net | Bills |
| --- | --- | --- |
| Total return | -69.5% | +99.4% |
| Return a year | -3.9% | +2.3% |
| Volatility | 6.9% | 0.2% |
| Sharpe ratio over bills | -0.89 | |
| Largest drawdown | 76.3% | 0.0% |

- **Time in the market: 43.9%,** 3,439 days, near the half that the thesis expected.
- **The exposure test.** On its held days the rule lost 0.039% a day against bills. Random exposure of the same size did better on every draw (null p 1.000).
- **Costs** came to 68% of capital over the 30 years, about 2.3% a year.
- **After the source** (2008-10-29), the Sharpe ratio is -0.23 and the mean excess over bills is -0.011% a day. Before it, they are -0.94 and -0.042%.

**There is no drift before costs either.** A separate calculation from the stored closes, without the interpreter, gives the spot return on the held days, before costs and carry. It holds each pair on 43% of its days, as the record does.

| Spot return a held day | All | To 2008-10-29 | After it |
| --- | --- | --- | --- |
| JPYUSD | -0.024% (t = -1.8) | -0.040% (t = -1.8) | -0.013% (t = -0.8) |
| CHFUSD | -0.001% (t = -0.1) | -0.041% (t = -1.5) | +0.011% (t = +0.6) |

**Did the thesis hold?** No. The net Sharpe ratio is below zero over the whole sample, the mean excess after 2008-10-29 is below zero, and random exposure does better. All three conditions that refute it are met. The release-day move doesn't carry on. The yen's sign leans the other way, to a partial reversal, but no t-statistic reaches 2. A fade chosen from this table would be a rule found after the test. It would also have to beat costs of the same size. The result fits the case against the thesis: a liquid market prices scheduled news on the day. It also agrees with `haven-fx-weekly-continuation`, which found no continuation after ordinary weeks.

## What it had to do without

- **The surprise.** The rule reads the news from the pair's own move that day, which also holds other news. The release less its forecast would separate them. `release-forecasts` has it only from Kalshi's short history.
- **Intraday bars.** The rule can't act before the close of the day after the release. A drift of some hours after 08:30 ET would be missed.
- **Quoted spreads before 2010-09.** The registry's quotes for both pairs start on 2010-09-01 (#1358).
- **Some short rates.** The yen earned no carry on 651 of its 3,399 held days, because a rate wasn't known yet.

## Literature

No new issue was opened. #1139 holds the review of Brooks, Katz and Lustig (2018), and #1375 that of Andersen, Bollerslev, Diebold and Vega (2003).

## Rerun with a spread in every month (2026-12-27, #1358)

Yahoo's daily bars of a currency pair have no high or low after 2010-08-03, so the harness can't estimate a spread from them. The registry's quoted spreads held only from 2024. So each fill of a pair from 2010-09 to 2023-12 paid no spread. The quoted spreads now hold from 2010-09-01 (`registry/README.md`, `spread`). Only a fill before that date still pays an estimate from the bars' ranges, so an older remark here on estimated spreads up to 2024 holds only up to 2010-08. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | -3.87% | -4.04% |
| Sharpe ratio, net | -0.891 | -0.918 |
| Maximum drawdown | -76.3% | -77.3% |
| Costs, of capital | 68.2% | 69.4% |
| Deflated Sharpe ratio | 0.000 | 0.000 |

The verdict does not change.
