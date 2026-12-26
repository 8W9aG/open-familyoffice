# Bitcoin and ether while a month's volume trades in rising hours

Draw `draw-1226113647`: an explore draw (`strategies`, `crypto`, `hourly`). This thesis is committed before any test.

## In brief

- **Claim:** While more of a month's volume trades in rising hours, large buyers are at work, so holding bitcoin and ether only then beats holding both.
- **Rule:** Each coin holds a half sleeve from when its 30-day signed volume balance is above 5% until it is at or below zero, else bills.
- **Result:** Sharpe +0.94 against buy and hold's +0.96 from 2015 to 2026, with a drawdown of 58% against 91%; candidate.

## The claim

When clearly more of a month's volume trades in rising hours than in falling hours, large buyers are still at work, and the coin goes on rising. So a rule that holds bitcoin or ether only from then until the balance turns beats holding both coins, after costs.

## The mechanism

- **The balance.** Each hour's volume counts as bought when the hour's return is above zero, and as sold when it is below zero. The balance is the bought volume less the sold volume of the last 720 hours, over all their volume. It lies between −1 and +1.
- **Why it should predict a rise.** A large buyer splits an order over days or weeks to hide it and to limit its price impact. So buying pressure persists, and a balance above zero forecasts more buying. Market makers who take the other side don't fully price what is still to come.
- **Why hourly bars.** A daily bar gives one sign to a whole day's volume. The hours of one day can hold both a sale and a larger purchase.
- **Who loses.** Holders who sell to the large buyer early, and market makers who quote before they see the whole order.

## The sources

- **Chordia, T. and Subrahmanyam, A. (2004).** Order imbalance and individual stock returns: theory and evidence. *Journal of Financial Economics* 72(3), 485–518. The main source. It links autocorrelated order imbalances, from traders who split orders, to later returns of US stocks over a day. This run is unattended and reads no web page, so the citation and this account of it come from memory and were not checked. The spec gives the year of publication, and no sample end.
- **Moskowitz, T., Ooi, Y. H. and Pedersen, L. H. (2012).** Time series momentum (`docs/literature/time-series-momentum.md`). The rival explanation: the balance may only repeat the coin's past return.
- **Gârleanu, N. and Pedersen, L. H. (2013).** Dynamic trading with predictable returns and transaction costs (`docs/literature/dynamic-trading-transaction-costs.md`). A trader who pays costs must trade more slowly than the signal moves. So the rule opens at one line and closes at another.
- **Crypto wash trading** (`docs/literature/crypto-wash-trading.md`). Most volume on unregulated exchanges in 2019 was fake. So the rule reads only Coinbase's own volume.

**What is already known here.** `crypto-efficiency-band-hourly`, `crypto-holders-gain-hourly` and `crypto-new-york-session-votes-hourly` are slow, long-only rules on the same two coins. Each cut the drawdown of buy and hold, and none beat its Sharpe ratio. I knew those results when I wrote this. No crypto strategy in the registry reads the direction of volume.

## What the dependency graph says

`docs/tickers/` has no report on BTC-USD or ETH-USD, and the draw suggested no edge. The graph has no series of signed hourly volume. The rule uses no graph edge.

## The exact rule

- **Tickers:** BTC-USD and ETH-USD, Coinbase Exchange's hourly bars. Horizon: hourly. The draw's suggested coins are left out: a list of coins chosen today beyond these two favours survivors (#3684).
- **The signal:** over the last `month: 720` hours, the volume of the hours with a return above zero, less the volume of the hours with a return below zero, over the volume of all the hours.
- **How the spec writes it:** the grammar has no product, so the spec divides each hour's volume by 1 or −1. The sum of volume with falling hours made negative, less the sum with rising hours made negative, is twice the balance above. An hour with no trades or no change counts as neither bought nor sold.
- **Band:** a coin opens long when the signal is above `open: 0.05`, and closes when it is at or below `close: 0`. It also closes when no hour of the last `hold: 720` was above the opening line.
- **Sizing:** each coin has its own half of the book, long only. The rest earns three-month Treasury bills.
- **Benchmark:** the default, the two coins held long.
- **Where the values come from:** none is tuned. The window is 30 days. If each hour's sign were a coin toss and all volumes were equal, the balance would have a standard deviation of 1/√720, or 0.037. Unequal volumes make it larger. So 0.05 is about one standard deviation. The closing line is an even balance.

## The result expected, and what refutes it

**Expected:** fewer than 12 round trips a year for each coin, costs under one third of the Sharpe ratio before costs, and a net Sharpe ratio above the benchmark's.

**Refuted if any of these is true:**

- The mean excess over the benchmark after costs is at or below zero.
- The deflated Sharpe ratio is below the harness's level.

**A check on the mechanism, fixed now.** The write-up runs the same band before costs with each hour counted once in place of its volume, on the same bars. If the volume-weighted Sharpe ratio is not above the unweighted one, volume adds nothing to the count of rising hours. The unweighted rule is a comparison and does not become a unit from this check.

## The result

The test: `scripts/backtest.py crypto-signed-volume-band-hourly`, on Coinbase Exchange's hourly bars from 2015-01-31 to 2026-12-26 (104,338 periods; ETH-USD from 2016-05-23). Fills pay Coinbase Advanced's fees and a spread estimated from each bar's range (#1175). Idle cash earns three-month bills. The returns are net of costs and before UK tax. Only the excess check is after UK tax.

**Verdict label: candidate.** The label is not a sign that the rule beats its benchmark. It doesn't.

| Check | Result |
| --- | --- |
| Deflated Sharpe ratio | passes: 0.999 against the level 0.95, over 1 trial |
| StepM | passes: it rejects a zero alpha at a family-wise error of 10% |
| Excess after costs and tax | fails: the monthly Sharpe ratio is 0.05 below the benchmark's (one-sided p 0.87), and the mean excess is −0.000044 a period |
| Maximum drawdown | fails: 58.3%, over the cap of 50% |
| Trading speed | passes: costs take 31% of the Sharpe ratio before costs, close to the limit of a third |

| Metric | Strategy, net | Buy and hold | 1/N, reset hourly |
| --- | --- | --- | --- |
| Total | +3,974.2% | +18,783.4% | +4,358.6% |
| A year | +36.5% | +55.3% | +37.6% |
| Volatility | 41.7% | 77.7% | |
| Sharpe ratio | +0.94 | +0.96 | +0.80 |
| Max drawdown | −58.3% | −90.7% | −90.4% |

The book held a coin in 46.7% of the hours, with a mean gross exposure of 32.4%.

**The deflated Sharpe ratio flatters the rule.** It tests the Sharpe ratio against zero, and any long position in these coins did well from 2015. It also counts one trial, because the unit starts a family. The registry had already tested several slow long-only rules on the same two coins, and I had read their results.

**After the source.** The source is from 2004, so every period comes after it, and there is no earlier side to compare. The mean excess over the benchmark is −0.004% a period.

**In the market.** Over its 48,739 hours in the market, the rule earned +0.009% an hour over bills. A random exposure of the same size does as well 7% of the time (p 0.068), so the unit is not a candidate for the shared pool.

**Thin hours.** The harness's volume cap cut bitcoin fills in 2,504 periods. Many bitcoin hours in early 2015 have no trades. Such an hour adds nothing to the balance.

**By year.** The rule lost less than buy and hold in the falls of 2018 (−22% against −79%) and 2022 (−30% against −67%), and it gained in 2025 and 2026 while buy and hold lost. It gave up most of the large rallies, such as 2017 (+689% against +3,059%) and 2020 (+127% against +370%).

### The trades, before costs

This reads the same bars outside the harness. It is a check on the same rule, not a new trial.

| Coin | Trades | Median hold | Mean gain | Median gain | Winners | Mean gain to 2019 | Mean gain from 2020 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| BTC-USD | 58 | 29 days | +10.8% | +5.7% | 66% | +12.0% (27) | +9.7% (31) |
| ETH-USD | 45 | 25 days | +20.9% | −0.6% | 49% | +34.1% (15) | +14.3% (30) |

### Does volume add anything?

The thesis fixed this check before the test: the same band, before costs, with each hour counted once in place of its volume. The Sharpe ratios here come from daily returns.

| Balance | 2015 to 2026 | To 2019 | From 2020 | From 2023 |
| --- | --- | --- | --- | --- |
| **Volume (the rule)** | 1.50 | 1.59 | 1.44 | 1.57 |
| Count of hours | 1.28 | 1.59 | 1.03 | 0.55 |
| Both coins held | 1.03 | 1.27 | 0.85 | 0.62 |

The volume is ahead by 0.22, so it passes the check as I wrote it. A paired bootstrap in blocks of 30 days puts the 90% interval of that gap from −0.06 to +0.52. So the gap isn't clear of chance.

The two balances are not the same signal. Their correlation is 0.23 for bitcoin and 0.76 for ether. The volume balance is also not only the past return: its correlation with the coin's 720-hour return is 0.36 for bitcoin and 0.69 for ether.

But the balance's level says little about the next month. Over months that don't overlap, its correlation with the next 720 hours' return is 0.01 for bitcoin (144 months) and 0.12 for ether (128 months).

## Did the thesis hold?

**No.** The first refutation applies: the mean excess after costs is below zero. The second doesn't, because the deflated Sharpe ratio passes.

Two of the three expectations held. Each coin made about four or five round trips a year, and costs stayed just under a third of the Sharpe ratio before costs. The third, a net Sharpe ratio above the benchmark's, failed by 0.02.

The rule gave about the benchmark's Sharpe ratio with just over half of its volatility. Before costs, it beat holding both coins in each span of the table, and the costs took that lead. The volume check leans the right way, but it can't show that large buyers are the cause.

## The change to the harness

The harness could not finish this rule at first. `band` read a volume-weighted sum one bar at a time, and two early runs were stopped in the first stage with no result. #4383 lets `band` read such sums in blocks, with the same values. The first of those runs also used a form of the spec that divided by volume, which has no value in an hour with no trades. The spec was rewritten before any result, to give the balance that the thesis states.

## What it did without

- **Signed trades.** The sign of the hour's return gives all of an hour's volume to one side. `coinbase-signed-trades` is under `wanted` in the YAML.
- **Quoted spreads (#1175).** The spread is estimated from each bar's range.
- **A check of the main source.** Its account here comes from memory.

## Literature issues opened

Chordia and Subrahmanyam (2004) is #4377. The other sources are reviewed in `docs/literature/`.
