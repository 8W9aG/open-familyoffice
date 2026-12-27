# Long the dollar against the yen while the VIX is calm, on a smoothed VIX

Draw `draw-1202113423`: a revise draw for `yen-calm-filter` (daily, fx). `yen-calm-filter` stays published unchanged. This thesis was written before any test.

## In brief

- **Claim:** A smoothed VIX gives a steadier calm signal for holding USDJPY.
- **Rule:** Each day, hold USDJPY while the 20-day mean VIX is below its 252-day median, else bills.
- **Result:** Sharpe +0.04 against USDJPY's +0.28 from 1996 to 2026, with a drawdown of 22% against 34%; rejected.

## What failed in `yen-calm-filter`

It holds USDJPY long each day while the VIX is below its median of the last 252 daily values, and bills otherwise. It is rejected: +0.2% a year net, a Sharpe ratio of 0.07 against USDJPY's 0.54, and a DSR of 0.643. Its turnover was 7.4% a day, because the day's VIX crosses its median back and forth. Costs took 85% of a small positive Sharpe ratio before costs. Its FX fills also pay the stock venue's per-share fee (#1189), which inflates every trade.

## The claim

Most of those crossings are noise: a one-day VIX spike that reverses the next day. A 20-day average of the VIX crosses its yearly median far less often, but still marks the spells of stress in which the yen gains. So holding USDJPY while the smoothed VIX is below its median keeps the signal, cuts the trading, and lifts the net Sharpe ratio well above 0.07.

## The mechanism

As in `yen-calm-filter`: the yen is a safe haven, rising against the dollar when risk and volatility rise (Ranaldo and Söderlind 2010), as carry trades funded in yen unwind and Japanese investors bring money home. Those spells last weeks, not days, so a signal that moves on a weekly scale fits them better than the day's VIX.

## The sources

- Ranaldo and Söderlind (2010), *Review of Finance* 14(3). #1082 holds its review.
- `yen-calm-filter`'s run.

## The exact rule

`yen-calm-filter`'s rule with the VIX smoothed: hold USDJPY while `mean(series(fred.VIXCLS), smooth) < median(series(fred.VIXCLS), window)`, with `smooth: 20` and `window: 252` daily VIX values, and bills otherwise. USDJPY earns its carry (#1081). Benchmark: USDJPY bought and held. `family: yen-calm-filter`.

## The result expected, and what refutes it

Expected: turnover well under 7.4% a day, costs a smaller share of the Sharpe ratio, and a net Sharpe ratio well above 0.07.

Refuted if the net Sharpe ratio is at or below USDJPY's 0.54, or the deflated Sharpe ratio, over its family's trials, is below the harness's level. With FX costs inflated (#1189), a fair net result may be out of reach either way.

## The result

The test: `scripts/backtest.py yen-calm-filter-smoothed`, on Yahoo's daily USDJPY from 1996 to 2026, with the VIX from FRED's vintages, the pair's carry, idle cash at the three-month bill rate and UK tax. The root, `yen-calm-filter`, was rerun so its DSR counts the family's 2 trials: still rejected, DSR 0.435.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.899 against the level 0.95, over 2 trials (#1217).

| Metric | This revision, net | `yen-calm-filter`, net | USDJPY bought and held |
| --- | --- | --- | --- |
| A year | +2.1% | +0.2% | +3.8% |
| Volatility | 7.2% | 7.1% | 7.5% |
| Sharpe ratio | +0.33 | +0.07 | +0.54 |
| Max drawdown | −25.8% | −46.8% | −23.5% |
| Turnover a day | 1.5% | 7.4% | |
| Costs' share of the Sharpe ratio | 26% | 85% | |

Mean gross exposure was 52.5%.

**The thesis held on costs and failed on its test.** Smoothing the VIX cut turnover by four-fifths, brought costs within the limit of a third, and lifted the net Sharpe ratio from 0.07 to 0.33, with half the drawdown. So most of the old rule's trading was noise, as claimed. But the thesis named a Sharpe ratio at or below USDJPY's 0.54 as a refutation, and 0.33 is below it, so the yen filter still earned less than holding the pair with its carry. FX fills still pay the stock venue's per-share fee (#1189), so the costs are overstated, but they are now only a quarter of the gross Sharpe ratio, and removing them wouldn't close the gap.

## What it did without

- **An FX cost model.** See #1189.
- **The paper.** Only summaries of Ranaldo and Söderlind (2010) were read (#1082).

## Literature issues opened

None new. #1082 holds the review of Ranaldo and Söderlind (2010).

## Rerun with a spread in every month (2026-12-27, #1358)

Yahoo's daily bars of a currency pair have no high or low after 2010-08-03, so the harness can't estimate a spread from them. The registry's quoted spreads held only from 2024. So each fill of a pair from 2010-09 to 2023-12 paid no spread. The quoted spreads now hold from 2010-09-01 (`registry/README.md`, `spread`). Only a fill before that date still pays an estimate from the bars' ranges, so an older remark here on estimated spreads up to 2024 holds only up to 2010-08. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +2.32% | +2.31% |
| Sharpe ratio, net | +0.037 | +0.035 |
| Maximum drawdown | -21.6% | -21.7% |
| Costs, of capital | 16.1% | 16.4% |
| Deflated Sharpe ratio | 0.322 | 0.317 |

The verdict does not change.
