# High-yield bonds, out only when they have not yet followed a fall in stocks

Draw `draw-1211223851`: a revise draw of `hyg-equity-crash-exit`, a weekly strategy. This thesis was written before any test. It is a new trial in the family `hyg-equity-lead`, the family of `hyg-equity-crash-exit`.

## In brief

- **Claim:** Stock returns lead high-yield bond returns only while the bonds have not yet followed the stocks.
- **Rule:** Hold HYG, except hold bills when SPY fell over 2% in 5 days and HYG fell under 1%.
- **Result:** Sharpe +0.18 against HYG's +0.25 from 2007 to 2026, with a drawdown of 38% against 35%; rejected.

## What failed in hyg-equity-crash-exit

`hyg-equity-crash-exit` held HYG at all times, except in a week after SPY's 5-day return fell below -2%. It was rejected: its net Sharpe ratio was -0.08 against HYG's +0.25. Trading less than `hyg-equity-lead` cut the costs from 171% to 66% of its Sharpe ratio before costs, but the edge before costs shrank with them. Its write-up left one question open: did the weeks out also miss the rebounds?

That rule left HYG after every large fall in SPY, also when HYG had already fallen with it. Then the bonds' price already held the news, and the rule sold near the low and paid twice for a switch that carried no lead. The lead that the sources describe is a lag: the bonds' price is stale. So the rule must leave HYG only while HYG's price is still stale, not after each fall in stocks. This revision adds that condition. It trades less again, and each switch that remains is one where the lead can still pay.

## The claim

Stock returns lead the returns of high-yield corporate bonds, and the lead pays only while the bonds have not yet followed the stocks. So hold HYG at all times, except at the start of a week when SPY's return over the last 5 daily bars is below -2% and HYG's return over the same 5 bars is above -1%. Then hold three-month bills. The rule earns more per unit of risk than HYG bought and held, after costs.

## The mechanism

A high-yield bond is close to equity: its value moves with the issuer's assets, as the stock does. News reaches the stock market first, because stocks trade more, at lower cost, on exchanges. High-yield bonds trade over the counter, seldom, at wide spreads, so their prices take days to catch up. HYG's own price follows the bonds' stale quotes partly. When SPY falls more than 2% in a week and HYG has fallen less than 1%, HYG has not yet priced the news, and its price should fall in the next week. When HYG has already fallen 1% or more, the news is in its price, and to sell then is to sell at the low. The ones who lose are holders who sell high-yield bonds late, after the stock market has already fallen, and the dealers who quote stale prices to them.

## The sources

- Kwan (1996), "Firm-specific information and the correlation between individual stocks and bonds", Journal of Financial Economics 40(1), 63–80. It reports that a firm's stock returns lead its bond returns. Its sample end was not read (see `hyg-equity-lead`), so the split for the out-of-sample check is at its publication year, 1996, before HYG's listing in 2007. Issue 1483 asks for its review.
- Downing, Underwood and Xing (2009), "The relative informational efficiency of stocks and bonds: an intraday analysis", Journal of Financial and Quantitative Analysis 44(5). It reports that stocks lead high-yield bonds more than investment-grade ones. It was not read. Issue 1484 asks for its review.
- `hyg-equity-crash-exit` and `hyg-equity-lead`: the units this revises, and the reason to leave HYG on fewer, better-chosen weeks.

## What the dependency graph says

The graph's members include HYG and SPY, but there is no research report for HYG in `docs/tickers/`. The edges suggested from the build as of 2020-01-01 (`registry/graphs/suggested-edges.json`) give no edge from SPY to HYG. They give HYG's monthly edges from UK and euro-area short rates (sign −1) and a daily edge from VWEHX, another high-yield fund (lag 5, sign +1). This thesis uses none of those edges.

## The exact rule

- Ticker traded: HYG.
- Signal ticker: SPY, read with `ticker()`. It is listed in `tickers` only so that the rule can read it: a `when` that is true only on HYG keeps it out of the book (#1411).
- Horizon: weekly, on daily bars.
- Signal: hold HYG while `return(ticker(SPY), lookback) >= drop` or `return(price, lookback) <= caught`, with `lookback: 5` daily bars, `drop: -0.02` and `caught: -0.01`. The lookback and the drop are those of `hyg-equity-crash-exit`. The level `caught` of -1% is my choice, not the sources'. HYG's weekly beta to SPY is about one half, so a fall of 2% in SPY implies a fall of about 1% in HYG, if HYG has caught up. It was chosen before the test and was not searched.
- HYG's return reads its close without dividends. Over 5 days, a monthly coupon of about 0.4% can move it, so the condition is a little looser in the week of an ex-date.
- Sizing: the whole book long HYG while the signal holds, else bills.
- Benchmark: HYG bought and held, set with `benchmark: HYG`.

## The result expected, and what refutes it

Expected: a net Sharpe ratio above HYG's, and above `hyg-equity-crash-exit`'s -0.08. The rule is out of HYG fewer weeks than `hyg-equity-crash-exit`'s 15%, so costs should take less than a third of its Sharpe ratio before costs.

Refuted if the net Sharpe ratio over HYG's listed span is at or below HYG's, or the deflated Sharpe ratio (over the family's trials) is below the harness's level, or costs take more than a third of its Sharpe ratio before costs.

## The result

**Rejected.** Run on 2007-04-17 to 2026-12-10, 4,946 daily periods, from HYG's first bar. Five trials in the family `hyg-equity-lead`.

| Metric | Strategy, net | HYG bought and held |
| --- | --- | --- |
| A year | +2.9% | +3.7% |
| Volatility | 10.3% | 10.8% |
| Sharpe ratio | +0.18 | +0.25 |
| Max drawdown | -38.1% | -35.2% |

- The deflated Sharpe ratio is 0.000 over 5 trials, below the level of 0.95. StepM does not reject zero alpha. Its mean excess over HYG held is -0.000030 a period after costs and UK tax.
- It is in HYG 93% of the time, against 85% for `hyg-equity-crash-exit`, with a turnover of 2.6% a rebalance, against 5%.
- **Costs did not kill it.** Costs summed to 17% of capital, against 34% for `hyg-equity-crash-exit`, and took 19% of its Sharpe ratio before costs, within Carver's limit of a third. So the revision fixed the costs.
- **The timing has no edge.** Its Sharpe ratio before costs, about +0.22, is still below HYG's +0.25. Against weeks out chosen at random with the same exposure, its excess is at the 11th percentile (p = 0.89). So the weeks in which HYG had not followed a fall in SPY were not followed by a fall in HYG.
- The drawdown is deeper than HYG's, -38.1% against -35.2%, and deeper than `hyg-equity-crash-exit`'s -27.2%. The rule stays in HYG after the weeks when HYG had already fallen with SPY. The weeks were not broken down, but the deeper drawdown suggests that those falls went on.
- **After the source** (Kwan 1996, split at 1996-12-31): the whole run is after it. On the harness's out-of-sample measure, its Sharpe ratio there is +0.33 against HYG's +0.39, and its mean excess is below 0.
- The rerun of the family gives each earlier member 5 trials. Each verdict stays rejected. `hyg-equity-crash-exit` now runs to 2026-12-10, with a Sharpe ratio of -0.09 in place of -0.08.

The thesis is refuted: the net Sharpe ratio is below HYG's, and the deflated Sharpe ratio is below the level. Costs took less than a third of the Sharpe ratio before costs, as expected, but the lead that the rule assumes was not there. Together with `hyg-equity-crash-exit`, this suggests that after a large fall in stocks, a fall in HYG already made tends to go on, and HYG's lack of a fall does not predict one. At the weekly horizon, HYG's price is not stale enough to trade on.

## What it had to do without

- Neither source was read, so the size of the lag after a fall in stocks, which this revision assumes, was not checked against them. The levels of -2% and -1% are my choice.
- HYG's return without dividends: a coupon's ex-date in the 5 days moves the condition by about 0.4%.
- HYG's quoted spread before 2024. The `wanted` entry asks for it.

## Literature issues opened

None. Kwan (1996) and Downing, Underwood and Xing (2009) already have open issues, 1483 and 1484.
