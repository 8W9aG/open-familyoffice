# Bitcoin and ether while their recent buyers hold a gain, hourly

Draw `draw-1223123155`: an explore draw (`strategies`, `crypto`, `hourly`). This thesis is committed before any test.

## In brief

- **Claim:** While the average buyer of the last 90 days has a gain, bitcoin and ether go on rising, so holding them only then beats holding both.
- **Rule:** Each coin holds a half sleeve from when its close is over 5% above its 90-day volume-weighted price until it is at or below it, else bills.
- **Result:** Sharpe +0.89 against buy and hold's +0.97 from 2015 to 2026, with a drawdown of 73% against 91%; candidate.

## The claim

When a coin trades above the average price that its buyers of the last 90 days paid, it goes on rising for weeks. So a rule that holds bitcoin or ether only while those buyers have a gain beats holding both coins, after costs.

## The mechanism

- **The buyers' average price.** The volume-weighted average price (VWAP) of the last 2,160 hours is what the average coin traded on Coinbase in that time cost. The close over that price, less 1, is the average gain of those buyers on paper. Hourly bars place each hour's volume at that hour's price, so a day with a crash and a rebound counts at the prices where the coins changed hands.
- **Why a gain predicts a rise.** Many investors sell winners early and keep losers: the disposition effect. While the average holder has a gain, those sales hold the price below its value. The price then drifts up as the sellers run out. While the average holder has a loss, holders who refuse to sell keep the price too high, and it drifts down.
- **Why volume matters.** A simple mean of the price counts a quiet hour as much as a busy one. If the mechanism is true, the price at which many coins changed hands says more than the price at which few did.
- **Who loses.** Holders who sell their winners early, and holders who wait to break even on their losers.

## The sources

- **Grinblatt, M. and Han, B. (2005).** Prospect theory, mental accounting, and momentum. *Journal of Financial Economics* 78(2), 311–339. The main source. It links the disposition effect to momentum through the gain of the average holder of a US stock, measured against a reference price weighted by turnover. This run is unattended and reads no web page, so the citation and this account of it come from memory and were not checked. The spec gives the year of publication, and no sample end.
- **Moskowitz, T., Ooi, Y. H. and Pedersen, L. H. (2012).** Time series momentum (`docs/literature/time-series-momentum.md`). An asset's own past return predicts its next months, in futures.
- **Gârleanu, N. and Pedersen, L. H. (2013).** Dynamic trading with predictable returns and transaction costs (`docs/literature/dynamic-trading-transaction-costs.md`). A trader who pays costs must trade more slowly than the signal moves. So the rule opens at one line and closes at another.
- **Crypto wash trading** (`docs/literature/crypto-wash-trading.md`). Most volume on unregulated exchanges in 2019 was fake. So the rule reads only Coinbase's own volume.

**What is already known here.** `crypto-efficiency-band-hourly` and `crypto-new-york-open-votes-hourly` are slow, long-only trend rules on the same two coins. Both cut the drawdown of buy and hold, and neither beat it. This rule is also a slow trend rule in its shape, and I knew those results when I wrote it. What is new is the volume. No crypto strategy in the registry reads the price that buyers paid.

## What the dependency graph says

`docs/tickers/` has no report on BTC-USD or ETH-USD, and the draw suggested no edge. The graph reads daily closes, so it says nothing on hourly volume. The rule uses no graph edge.

## The exact rule

- **Tickers:** BTC-USD and ETH-USD, Coinbase Exchange's hourly bars. Horizon: hourly. The draw's suggested coins are left out: a list of coins chosen today beyond these two favours survivors (#3684).
- **The buyers' price:** the sum of dollar volume over the last `window: 2160` hours, over the sum of coins traded in the same hours.
- **The signal:** the close over the buyers' price, less 1.
- **Band:** a coin opens long when the signal is above `open: 0.05`, and closes when it is at or below `close: 0`. It also closes when no hour of the last `hold: 2160` was above the opening line.
- **Sizing:** each coin has its own half of the book, long only. The rest earns three-month Treasury bills.
- **Benchmark:** the default, the two coins held long.
- **Where the values come from:** none is tuned. The window is one quarter. The opening line is about twice the cost of a round trip, whose fees alone are 1.8%. The closing line is the point where the average buyer breaks even.

## The result expected, and what refutes it

**Expected:** fewer than 15 round trips a year for each coin, costs under one third of the Sharpe ratio before costs, and a net Sharpe ratio above the benchmark's.

**Refuted if any of these is true:**

- The mean excess over the benchmark after costs is at or below zero.
- The deflated Sharpe ratio is below the harness's level.

**A check on the mechanism, fixed now.** The write-up runs the same band before costs with a simple mean of the close in place of the VWAP, on the same bars. If the VWAP's Sharpe ratio is not above the simple mean's, volume adds nothing, and the rule is only a moving-average trend rule. The mean is a comparison and does not become a unit from this check.

## The result

The test: `scripts/backtest.py crypto-holders-gain-hourly`, once, on Coinbase Exchange's hourly bars from 2015-04-01 to 2026-12-23 (102,826 periods; ETH-USD from 2016-05-23). Fills pay Coinbase Advanced's Intro tier and a spread estimated from each bar's range (#1175). Idle cash earns three-month bills, and the returns are before UK tax.

**Verdict label: candidate.** The label is not a sign that the rule beats its benchmark. It doesn't.

| Check | Result |
| --- | --- |
| Deflated Sharpe ratio | passes: 0.999 against the level 0.95, over 1 trial |
| StepM | fails: it doesn't reject a zero alpha at a family-wise error of 10% |
| Excess after costs and tax | fails: the monthly Sharpe ratio is 0.05 below the benchmark's (one-sided p 0.84), and the mean excess is −0.000037 a period |
| Maximum drawdown | fails: 72.0%, over the cap of 50% |
| Trading speed | passes: costs take 30% of the Sharpe ratio before costs |

| Metric | Strategy, net | Buy and hold | 1/N, reset hourly |
| --- | --- | --- | --- |
| Total | +6,116.7% | +19,756.4% | +5,286.2% |
| A year | +42.2% | +57.0% | +40.5% |
| Volatility | 49.7% | 77.8% | |
| Sharpe ratio | +0.94 | +0.97 | +0.82 |
| Max drawdown | −72.0% | −90.7% | −90.2% |

The book held a coin in 58.7% of the hours, with a mean gross exposure of 47.8%.

**The deflated Sharpe ratio flatters the rule.** It tests the Sharpe ratio against zero, and any long position in these coins did well from 2015. It also counts one trial, because the unit starts a family. The registry had already tested several slow trend rules on the same two coins, and I had read their results.

**After the source.** The source is from 2005, so every period comes after it, and there is no earlier side to compare. The check fails: the mean excess over the benchmark is −0.003% a period.

**In the market.** Over its 60,367 hours in the market, the rule earned +0.008% an hour against buy and hold's +0.013%. A random exposure of the same size does as well 23% of the time (p 0.230), so the unit is not a candidate for the shared pool.

### The trades, before costs

This reads the same cached bars outside the harness. It is a check on the same rule, not a new trial.

| Coin | Trades | Median hold | Mean gain | Median gain | Winners | Mean gain to 2019 | Mean gain from 2020 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| BTC-USD | 54 | 14 days | +19.3% | −3.6% | 43% | +26.9% (21) | +14.5% (33) |
| ETH-USD | 70 | 5 days | +37.2% | −5.6% | 23% | +73.4% (27) | +14.5% (43) |

Most trades lost money, and a few long ones made all of the gain. That is the usual pattern of a trend rule.

### Does volume add anything?

The thesis fixed this check before the test: the same band, before costs, with a simple mean of the close in place of the VWAP.

| Reference price | Sharpe | To 2019 | From 2020 | From 2023 |
| --- | --- | --- | --- | --- |
| **VWAP (the rule)** | 1.34 | 1.63 | 1.11 | 1.05 |
| Simple mean | 1.32 | 1.68 | 1.03 | 1.02 |
| Both coins held | 1.02 | 1.26 | 0.83 | 0.60 |

The VWAP is ahead by 0.02. A paired bootstrap in blocks of 30 days puts the 90% interval of that gap from −0.09 to +0.12, and the two books' daily returns have a correlation of 0.98. So the VWAP passes the check as I wrote it, but the gap is noise. The rule is in effect a 90-day moving-average rule.

## Did the thesis hold?

**No.** The first refutation applies: the mean excess after costs is below zero. The second doesn't, because the deflated Sharpe ratio passes.

Two of the three expectations held. Bitcoin made about five round trips a year and ether about seven, and costs stayed under a third of the Sharpe ratio before costs. The third, a net Sharpe ratio above the benchmark's, failed.

Before costs, the rule beat holding both coins in each span of the table. The fees, the spread and the tax took that lead. And the evidence for the mechanism is weak: the price that buyers paid says almost nothing that the mean price doesn't. The test can't show that the disposition effect is absent, only that this measure of it adds nothing to a trend.

## What it did without

- **The cost of coins that don't trade.** The VWAP counts a coin traded ten times as ten buyers, and sees only Coinbase. `bitcoin-realized-cap` is under `wanted` in the YAML: the price at which each coin last moved on the chain measures the holders' cost directly.
- **Quoted spreads (#1175).** The spread is estimated from each bar's range.
- **A check of the main source.** Its account here comes from memory.

## Literature issues opened

Grinblatt and Han (2005) is #3946. The other sources are reviewed in `docs/literature/`.
