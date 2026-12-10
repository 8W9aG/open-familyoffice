# Weekly reversal in metal futures after speculators sold

Draw `draw-1210020603`: a revise draw for `metals-weekly-reversal` (weekly strategy in the futures market). This revision is trial 3 of the family `metals-weekly-reversal`. It keeps the two earlier members published unchanged. This thesis is committed before any test.

## In brief

- **Claim:** A metal that fell last week, while speculators sold it, recovers in the next week.
- **Rule:** Each week, hold the worst of GC, SI and HG by 5-day return if it fell and speculators cut their net long, else bills.
- **Result:** Sharpe -0.42 and -7.9% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 95%; rejected.

## What failed in the family

- `metals-weekly-reversal` (#1106) bought the metal of GC, SI and HG with the lowest 5-day return, when that return was below zero. It was rejected: −10.0% a year against +5.8% for 1/N metals, a drawdown of 97%. The gross spread of losers over winners was +8.10 bps a week (t = +0.75). The rule held a metal in 68% of weeks and rotated almost every week, so costs took all of the return.
- `metals-weekly-reversal-shock` held only the metal with a 5-day drop below −1.5 standard deviations. It was rejected: −0.7% a year against bills' +1.5%. Turnover fell to 5.6% a rebalance, but the gross bounce after a shock was only +13.67 bps a week (t = +0.49).
- Both write-ups name the same gap. A price drop alone does not show that impatient speculators sold. Kang, Rouwenhorst and Tang (2020) measure that liquidity demand from the CFTC's Commitments of Traders (COT) reports, which the repo did not have then. The `cftc-cot` dataset is now registered.

## The claim

A metal future that fell over the last week, in a week when the latest COT report shows that the speculators (the non-commercial traders) cut their net long position, earns more in the next week than bills. Of GC, SI and HG, the rule holds the one with the lowest 5-day return, but only when that return is below zero and the speculators' net position in that metal fell from the report before. It holds bills in all other weeks.

## The mechanism

Kang, Rouwenhorst and Tang (2020) separate two premiums in commodity futures. The short-term premium goes to the traders who take the other side of impatient trades. When speculators sell in a week, they push the price below its value. The traders who buy from them, often the commercial hedgers, are paid when the price recovers in the next weeks. A price drop with no speculative selling can be news, which does not reverse. A price drop with speculative selling is more probably a demand for liquidity, which reverses. So the COT condition must remove the weeks in which the drop was news. Those weeks are the noise that made the gross spread of the first member small.

Who loses to it: the speculators who sell a falling metal to cut risk or to stop losses, and pay for immediacy.

## The sources

- Kang, W., Rouwenhorst, K. G. and Tang, K. (2020). A tale of two premiums: The role of hedgers and speculators in commodity futures markets. *The Journal of Finance* 75(1), 377–417. Open literature issue #1107 covers it. `commodity-hedgers-weekly-trades` gives its sample end as 2014-11-01 and its publication as 2020. This spec uses those dates.
- Lehmann, B. N. (1990). Fads, martingales, and market efficiency (`docs/literature/weekly-reversal-lehmann.md`), for weekly reversal of prices.
- The two earlier members of this family, and `commodity-hedgers-weekly-trades` and `silver-hedgers-weekly-trades`, which test the COT signal alone, without a price drop. Both are rejected. In the paper's sample, `commodity-hedgers-weekly-trades` found the opposite sign to the paper. That is a warning that this thesis may fail too.

## What the dependency graph says

No ticker report (`docs/tickers/<TICKER>.md`) exists for GC, SI or HG. The COT series are not members of the graph (build of 2026-12-08). The thesis uses no edge of the graph, and the spec names none.

## The exact rule

- Tickers: GC, SI and HG, Yahoo Finance continuous front-month futures. CL stays out because of its negative close on 2020-04-20 (#1069).
- Horizon: weekly. The rule acts once a week and holds to the next rebalance.
- Parameters: `lookback: 5` bars, `week: 1` report, `zero: 0`, `holdings: 1`. All are the earlier members' values or one report. None is tuned.
- Score: `0 − return(price, lookback)`, so the largest drop ranks first.
- Condition: `return(price, lookback) < 0` and `cot(legacy, noncomm_net) − lag(cot(legacy, noncomm_net), week) < 0`. Each COT report is read only from its release, which is usually Friday at 15:30 ET, for positions of the Tuesday before.
- Sizing: equal weights, long only, top 1. The rule holds bills when no metal meets the condition.
- Benchmark: cash (FRED `DTB3`), as for `metals-weekly-reversal-shock`.
- `family: metals-weekly-reversal`. `source` cites Kang, Rouwenhorst and Tang (2020), with `sample_end: 2014-11-01` and `published: 2020`.

## The result expected, and what refutes it

Expected: the metal is held in fewer weeks than in the first member, about 30% to 45% of weeks, and the gross return a week when held is larger than the first member's +30.82 bps. Net of costs, the return a year is above bills.

Refuted if the return after costs and UK tax is at or below bills, if the DSR does not pass 0.95, or if the gross return a week when held is not larger than the first member's. If the gross return beats the first member's but costs take it, the COT condition holds as a signal but not as a strategy on Yahoo's futures with their range-estimated spreads. The costs of those spreads are the most probable cause of a failure.

## The result

The test: `scripts/backtest.py metals-weekly-reversal-speculators`, on Yahoo Finance continuous front-month bars for GC, SI and HG and their legacy COT reports, from 2000-09-12 to 2026-12-09 (6,595 daily bars), rebalanced once a week (`backtests/metals-weekly-reversal-speculators.json`). Idle cash earns FRED's three-month bill rate (`DTB3`), and UK tax applies. `--family` reran the two other members. Both stay rejected. There are 3 trials in the family.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.002 against the level 0.95. StepM does not reject zero alpha at a family-wise error of 10%.

| Metric | This member, net | Bills (`DTB3`) |
| --- | --- | --- |
| Total | −88.4% | +63.9% |
| A year | −7.9% | +1.9% |
| Volatility | 19.6% | 0.2% |
| Sharpe ratio | −0.42 | — |
| Max drawdown | −95.1% | 0.0% |

The rule held a metal in 48.8% of days, a little above the 30% to 45% expected. Turnover was 14.8% a rebalance, against 21.1% for the first member in the same rerun. Costs summed to 145% of capital. The `trading speed` check says that costs take 214% of the Sharpe ratio before costs.

**After the source.** On the 3,045 bars after the sample end of Kang, Rouwenhorst and Tang (2020), 2014-11-01, the Sharpe ratio is −0.05, against −0.52 before it. Both are below bills.

**The signal before costs.** An independent check outside the harness used the same cached data. It decides at each Monday close, with the latest COT report released before it, and holds to the next Monday close (1,235 weeks, because Monday holidays drop out).

| Weeks (gross, close to close) | Weeks | Mean (bps a week) | SD | t | Hit rate |
| --- | --- | --- | --- | --- | --- |
| Worst metal, return below zero (first member) | 878 | +32.10 | 391.6 | +2.43 | 54.3% |
| Of those, speculators sold (this member) | 483 | +35.17 | 402.9 | +1.92 | 55.5% |
| Of those, speculators bought | 395 | +28.35 | 377.7 | +1.49 | 52.9% |
| 1/N metals, every week | 1,235 | +25.22 | 302.6 | +2.93 | 54.2% |
| This member, to 2014-11-01 | 253 | +16.69 | 443.3 | +0.60 | 51.4% |
| This member, after 2014-11-01 | 230 | +55.50 | 353.0 | +2.38 | 60.0% |
| Speculators bought, to 2014-11-01 | 215 | +47.82 | 378.6 | +1.85 | 51.2% |

**Did the thesis hold?** No. The gross return a week when held, +35.17 bps, is above the first member's +32.10 bps, so that one test passed. But the difference between weeks when speculators sold and weeks when they bought is +6.8 bps a week, with a t of +0.26. That is noise. Most of the gross return is the drift of the metals: 1/N metals earned +25.22 bps a week. Inside the paper's sample, to 2014-11-01, the sign is the opposite of the thesis: drops when speculators bought recovered more (+47.82 bps) than drops when they sold (+16.69 bps). `commodity-hedgers-weekly-trades` found the same reversal of sign. After the sample the sign agrees with the thesis, but one split of 230 weeks after a reversal inside the sample is not evidence. Net, the costs of Yahoo's range-estimated spreads at weekly turnover took all of the return, as in the first member. Across three trials, a weekly reversal in GC, SI and HG does not survive costs, with a price filter or with the COT filter.

## What it did without

- **The paper's cross-section.** Kang, Rouwenhorst and Tang (2020) sort about 26 commodities. Three correlated metals give one pick a week and little power.
- **The days before the release.** The COT report is for Tuesday's positions and comes out on Friday. The paper's largest spread is in the days before the release, which no rule can trade.
- **Quoted futures spreads and back-adjusted prices.** The harness estimates each future's spread from its daily range, which overstates a front-month COMEX spread (#1659). Yahoo's front months also carry roll jumps. Recorded under `wanted`.

## Literature issues opened

- None. Kang, Rouwenhorst and Tang (2020) has open issue #1107, and Lehmann (1990) is reviewed in `docs/literature/weekly-reversal-lehmann.md`.
