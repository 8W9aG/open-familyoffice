# The Australian dollar while copper and the dollar itself both rise

Draw `draw-1210095817`: a revise draw for a daily strategy in the fx market, of `aud-copper-trend`. This thesis was written before any test.

## In brief

- **Claim:** Hold AUDUSD only while both copper and the Australian dollar rose over a quarter, and it beats holding AUDUSD.
- **Rule:** Each day, hold AUDUSD long while copper's front-month close and AUDUSD both rose over the last 63 days, else bills.
- **Result:** Sharpe +0.03 against AUDUSD's +0.07 from 2006 to 2026, with a drawdown of 24% against 39%; rejected.

## The claim

Hold AUDUSD long only while copper's price and AUDUSD's own price both rose over the last 63 daily bars, and bills otherwise. This rule has a higher Sharpe ratio than AUDUSD bought and held.

## What failed in `aud-copper-trend`

`aud-copper-trend` held AUDUSD while copper's 63-day return was above zero. It was rejected: Sharpe ratio -0.16 against AUDUSD's +0.08, with a drawdown of 52% against 39%. Its write-up found two faults:

1. **The signal came late.** The rule helped in 2008 and 2009, but trailed AUDUSD in 11 of the 16 years from 2011 to 2026. The likely reason is that the Australian dollar moves before copper does (Chen, Rogoff and Rossi 2010), so copper's past trend still says "hold" after the currency has turned.
2. **Costs took 89% of its Sharpe ratio before costs.** The signal switched often around a 63-day return of zero.

This revision keeps copper's trend and adds the currency's own 63-day trend as a second condition. When the Australian dollar turns down first, as Chen, Rogoff and Rossi found, the second condition takes the book out at once and does not wait for copper. The rule holds AUDUSD on fewer days, so it should switch less often than the copper rule alone, though not certainly: a switch now happens when either condition changes. The rest stays: one pair, long or bills, a daily check, the same 63-day window.

## The mechanism

Metals are a large part of Australia's exports. When their prices rise, Australia's terms of trade improve and the Australian dollar rises (Chen and Rogoff 2003). Commodity futures and currencies both trend (Moskowitz, Ooi and Pedersen 2012). The currency carries news of commodity demand before the commodity price does (Chen, Rogoff and Rossi 2010). So the currency's own trend tells when the move has ended, and copper's trend tells whether the move has a cause in the terms of trade. Holding only when both agree keeps the trend that has both a cause and momentum. The ones who lose are holders of the Australian dollar who stay in after it turns down, and trend followers who sell on a currency move with no move in copper behind it.

## The sources

- Chen and Rogoff (2003), "Commodity currencies", Journal of International Economics 60(1). It finds a contemporaneous link of commodity prices and the exchange rate. Its sample ends before the backtest starts in 2006. It has literature issue #2059.
- Chen, Rogoff and Rossi (2010), "Can exchange rates forecast commodity prices?", Quarterly Journal of Economics 125(3). It finds that commodity currencies forecast commodity prices. Its sample ends before the backtest starts in 2006. It has literature issue #1587.
- Moskowitz, Ooi and Pedersen (2012), reviewed in `docs/literature/time-series-momentum.md`: futures and currencies trend.
- `aud-copper-trend`, the unit that this revises, and `aud-calm-filter`, the family's first trial.

The rule is not any paper's rule, so the spec gives no `source`.

## What the dependency graph says

There is no research report on AUDUSD in `docs/tickers/`, and the graph's edges are on the Modal Volume, not in this checkout. The thesis uses no edge from the graph.

## The exact rule

- Ticker: AUDUSD, with its quoted spread and its two short rates (#1081).
- Condition 1: copper's front-month close (`yahoo-finance` `HG=F`, read as a series, not held) rose over the last `lookback: 63` daily bars.
- Condition 2: AUDUSD's own price rose over the last `lookback: 63` daily bars.
- Sizing: the whole book long AUDUSD while both conditions hold, else bills.
- The window is 63 bars, as in `aud-copper-trend` and `commodity-currencies-lead-commodities`. It is not tuned here.
- Benchmark: the default, AUDUSD bought and held.
- Family: `aud-calm-filter`. This is the family's third trial.

## The result expected, and what refutes it

Expected: a net Sharpe ratio above AUDUSD's, with a smaller drawdown than both AUDUSD and `aud-copper-trend`, and a smaller share of the Sharpe ratio taken by costs than 89%.

Refuted if the net Sharpe ratio is at or below AUDUSD's, or the deflated Sharpe ratio over the family's three trials is below the harness's level.

## The result

Rejected. Run on 2006-08-15 to 2026-12-09, 5,286 daily periods, with IBKR's FX commission (#1189) and each pair's carry (#1081). The Sharpe ratios are of the return over bills.

| Metric | Strategy, net | AUDUSD bought and held | `aud-copper-trend`, rerun today |
| --- | --- | --- | --- |
| A year | +1.7% | +1.9% | +3.0% |
| Volatility | 6.7% | 12.5% | |
| Sharpe ratio | +0.03 | +0.08 | +0.20 |
| Max drawdown | -23.0% | -39.4% | -30.5% |

- The deflated Sharpe ratio is 0.30 over the family's 3 trials, against the level of 0.95. StepM does not reject it, and its mean excess over AUDUSD held is negative.
- It held AUDUSD on 38% of the days, against 54% for `aud-copper-trend`. Its costs take 25% of its Sharpe ratio before costs, within Carver's limit of a third.
- Its drawdown is the smallest of the family, and it lost little in the falls of 2008 (+8.0% against AUDUSD's -15.1%) and 2013 to 2015. But it also missed most of the rises: it trailed AUDUSD in 2009, 2010, 2017, 2020 and 2025, and it trailed `aud-copper-trend` in 11 of the 16 years from 2011 to 2026.

Refuted: the net Sharpe ratio is below AUDUSD's. The drawdown is smaller, as expected, but the second condition cut more return than risk.

### The diagnosis that this revision answered was out of date

This revision answered two faults that the write-up of `aud-copper-trend` gave: copper's signal came late, and costs took 89% of its Sharpe ratio. Those numbers came from a run before #2391, which moved Yahoo's daily FX bars before 2010-08-04 to their correct day. The committed record of `aud-copper-trend` was rerun after #2391, and its write-up was not changed. On today's harness, `aud-copper-trend` has a Sharpe ratio of +0.20 against AUDUSD's +0.08, a drawdown of 30.5% against 39.4%, and costs that take 13% of its Sharpe ratio. It is still rejected, on its deflated Sharpe ratio (0.60 over 3 trials).

So the copper rule alone did not have the faults that this revision tried to fix, and the added condition made it worse: a Sharpe ratio of +0.03 in place of +0.20. The thesis written before the test still fails on its own terms. This PR adds a dated note to the write-up of `aud-copper-trend`.

The family's other trials were rerun so that their records count 3 trials. Both verdicts stay rejected: `aud-calm-filter` at a Sharpe ratio of -0.14, and `aud-copper-trend` at +0.20.

## What it had to do without

- Iron ore, Australia's largest export, has no registered daily price, so copper stands in for it. The spec lists it under `wanted`.
- Copper is Yahoo's continuous front month (`HG=F`), with roll jumps that a 63-day return reads as price moves (#464).

## Literature

All the sources already have a page or an open issue: Chen and Rogoff (2003) has #2059, Chen, Rogoff and Rossi (2010) has #1587, and Moskowitz, Ooi and Pedersen (2012) has `docs/literature/time-series-momentum.md`. This PR opens no new literature issue.

## Rerun with a spread in every month (2026-12-27, #1358)

Yahoo's daily bars of a currency pair have no high or low after 2010-08-03, so the harness can't estimate a spread from them. The registry's quoted spreads held only from 2024. So each fill of a pair from 2010-09 to 2023-12 paid no spread. The quoted spreads now hold from 2010-09-01 (`registry/README.md`, `spread`). Only a fill before that date still pays an estimate from the bars' ranges, so an older remark here on estimated spreads up to 2024 holds only up to 2010-08. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +1.72% | +1.62% |
| Sharpe ratio, net | +0.040 | +0.025 |
| Maximum drawdown | -22.7% | -23.9% |
| Costs, of capital | 17.5% | 20.2% |
| Deflated Sharpe ratio | 0.268 | 0.250 |

The verdict does not change.
