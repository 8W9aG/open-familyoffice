# Quarterly variance-managed BTC and ETH, on a month's variance

Draw `draw-1210110015`: a revise draw for a quarterly strategy in the crypto market, on `crypto-vol-managed-variance`. This thesis is committed before any test.

## In brief

- **Claim:** A month's variance, not a quarter's, makes the variance-managed BTC and ETH book earn more per unit of risk.
- **Rule:** Each quarter, hold BTC-USD and ETH-USD by inverse 30-day volatility, scaled by min(1, 0.16 / variance), and bills for the rest.
- **Result:** Sharpe +1.15 and +47.9% a year, against bills' +2.3% a year, from 2015 to 2026, with a drawdown of 64%; candidate.

## What failed in `crypto-vol-managed-variance`

`crypto-vol-managed-variance` scales the BTC-USD and ETH-USD book by `min(1, 0.16 / σ²)`, with `σ` the book's annual volatility over the last 90 daily bars. It is a paper trade, but its thesis was refuted: its net Sharpe ratio was +1.10 against the root's +1.11 on the same bars. Its drawdown was shallower (53% against 61%), but only because it held less crypto (a mean gross exposure of 47% against 66%). It took less risk, not more efficient risk. Its share of random exposure paths beaten fell from 0.963 to 0.898, so its timing got weaker.

Its write-up names what it did without: Moreira and Muir measure the variance over the last month (22 trading days). The revision kept the root's 90 bars, to change one thing at a time. A 90-bar variance at the start of a quarter is mostly about the quarter before. So the scale reacts late: it cuts the book after a burst of volatility has mostly passed, and it holds the book small into the calm that follows.

## The claim

Measuring the variance over the last 30 daily bars (one month; crypto trades every day), in place of 90, raises the net Sharpe ratio of the quarterly variance-managed BTC-USD and ETH-USD book above both `crypto-vol-managed-variance` and the root `crypto-vol-managed`.

## The mechanism

Volatility clusters, and its persistence decays with the lag. A recent month's variance forecasts the next weeks' variance better than a quarter's, which carries older bursts that have ended. Moreira and Muir's gain depends on that forecast: the weight `c / σ²` only helps when `σ²` is a good forecast of the variance to come, while the expected return does not rise with it. With a better forecast, the scale cuts the quarters that will be volatile, not the quarters that were. Who loses: holders who keep full exposure into a volatile month, such as leveraged holders who are forced to sell into the falls.

Against it: the book holds the scale for a whole quarter, and a month's variance is a noisier estimate (30 returns, not 90). Crypto volatility mean-reverts within a quarter, so the gain from a fresher forecast may not last the quarter. The inverse-volatility weights between the two coins also use the same 30 bars, because the grammar has one `window` for the weights and the scale.

## The sources

- Moreira, A. and Muir, T. (2017). Volatility-managed portfolios. *Journal of Finance* 72(4), 1611–1644 (`docs/literature/volatility-managed-portfolios.md`). The rule is `(c / σ²_t) f_{t+1}`, with `σ²_t` the realised variance of the last month's daily returns. The page gives the sample end as 2015 and the publication as 2017.
- Cederburg, O'Doherty, Wang and Yan (2020), the reply (`docs/literature/volatility-managed-portfolios-reply.md`): the gain mostly fails in real time. This test is real time: `c` is fixed before the test and the harness reads only past bars.
- `crypto-vol-managed-variance`'s own write-up, which names the month's variance as what it did without. That is hindsight from this family's earlier trials, so this revision counts as one more trial of the family.

## What the dependency graph says

No ticker report exists for BTC-USD or ETH-USD in `docs/tickers/`. The rule reads only each coin's own past prices. It uses no edge of the dependency graph.

## The exact rule

- Tickers: `[BTC-USD, ETH-USD]`, Coinbase Exchange daily bars. Horizon: `quarterly`. Benchmark: `cash` (`DTB3`), as for the family. Family: `crypto-vol-managed`.
- Score: `price`. Sizing: `weights: inverse_volatility`, `side: long`, `window: 30`, `target_variance: 0.16`. The scale is `min(1, 0.16 / σ²)`, with `σ` the annual volatility of the weighted book over the last 30 daily bars. The rest earns `DTB3`.
- Parameters: `vol_window: 30` (Moreira and Muir's month, not tuned) and `target_var: 0.16` (the root's 40% squared, kept from `crypto-vol-managed-variance`).

## The result expected, and what refutes it

Expected: a net Sharpe ratio above +1.11 (the higher of `crypto-vol-managed` and `crypto-vol-managed-variance` in the last family rerun), a drawdown no deeper than `crypto-vol-managed-variance`'s 53%, and a share of random exposure paths beaten above its 0.898. Costs stay within Carver's one-third, though the scale moves more from quarter to quarter.

Refuted if the net Sharpe ratio is at or below the higher of the two in this run's family rerun. If the Sharpe ratio rises but the drawdown is deeper than 53%, the thesis holds only in part, and the write-up says so.

## The result

The test: `scripts/backtest.py crypto-vol-managed-variance-30d --family`, on Coinbase Exchange daily bars of BTC-USD and ETH-USD at the `quarterly` horizon, from 2015-10-02 to 2026-12-09 (4,087 periods). Idle cash earns `DTB3`, which is also the benchmark. Fills pay Coinbase costs with range-estimated spreads. The returns are before UK tax. The family rerun ran the five earlier members on the same day. No member's verdict changed.

**Verdict label: paper trade.** Every hard gate passed: the look-ahead oracle, the DSR (0.999 against 0.95, over 6 trials of the family), StepM, the excess after costs and tax (+0.001078 a period over bills), and the position (mean gross exposure 52.9%). Costs took 5% of the Sharpe ratio before costs. It is not a pool candidate (exposure null p = 0.112 against 0.05). Warnings: the market competitor (mean excess over BTC-USD of −0.000783 a period), the lower tail exponent (2.12 ± 0.15), the crisis windows, and bad ticks.

The 30-bar window starts the test one quarter earlier than the 90-bar members (2015-10-02, not 2016-01-02). That quarter's Sharpe ratio was +3.85, so the whole-span numbers are not comparable. The table gives both, and the second block is on the span that all three share, from the daily net returns in each record:

| Metric, net of costs and before UK tax | `-variance-30d` | `crypto-vol-managed-variance` (rerun) | `crypto-vol-managed` (rerun) |
| --- | --- | --- | --- |
| Whole span: Sharpe ratio | +1.15 (from 2015-10) | +1.10 (from 2016-01) | +1.11 (from 2016-01) |
| Whole span: max drawdown | −64.2% | −53.1% | −61.0% |
| 2016-01-02 to 2026-12-09: a year | +43.0% | +40.9% | +53.8% |
| 2016-01-02 to 2026-12-09: volatility | 39.1% | 34.5% | 46.6% |
| 2016-01-02 to 2026-12-09: Sharpe ratio | +1.11 | +1.17 | +1.16 |
| 2016-01-02 to 2026-12-09: Sharpe ratio over bills | +1.05 | +1.10 | +1.11 |
| 2016-01-02 to 2026-12-09: max drawdown | −64.2% | −53.1% | −61.0% |
| Mean gross exposure | 52.9% | 46.9% | 66.3% |
| Exposure null percentile | 0.889 | 0.898 | 0.963 |

**The thesis is refuted.** The thesis asked for a net Sharpe ratio above the higher of the two earlier members in this rerun. On the shared span, the 30-bar member has the lowest Sharpe ratio of the three (+1.11 against +1.17 and +1.16), and the deepest drawdown (64% against 53% and 61%). Its whole-span Sharpe ratio of +1.15 is higher only because of the extra quarter at the end of 2015, when BTC rose. That quarter is in no other member's test, so it is not evidence for the window. The share of random exposure paths beaten (0.889) is also below `crypto-vol-managed-variance`'s 0.898, so the timing did not get better.

**After the source.** 3,996 periods are after Moreira and Muir's sample end (2015-12-31). The Sharpe ratio after it is +1.12, so the gate holds. This is the shared span above, where the revision trails both earlier members.

**Why it failed.** A month's variance is a fresher forecast but a noisier one, and the book holds the scale for a whole quarter. Crypto volatility mean-reverts within the quarter. So a calm month before a quarter start let the book hold more crypto into a sell-off (the deeper drawdown), and a volatile month cut the book into a recovery. The mean gross exposure rose from 47% to 53%, but the extra exposure did not earn its risk. Moreira and Muir's monthly variance goes with a monthly rebalance, and this horizon is quarterly. With about 44 quarters, the differences in the Sharpe ratio between the three members are within noise.

## What it did without

- **A monthly rebalance.** The draw fixed the horizon at `quarterly`. Moreira and Muir measure a month and hold a month. A quarter's hold on a month's estimate is the mismatch that the result shows.
- **Separate windows.** The grammar has one `window` for the inverse-volatility weights and for the scale. So the weights between the two coins also moved to 30 bars. A test that changes only the scale's window needs a second window in the sizing grammar.
- **Leverage.** A crypto book's gross is capped at 1 (`MARKET_MARGIN`), so the variance scale can only cut risk, as in `crypto-vol-managed-variance`.
- **Survivors.** BTC-USD and ETH-USD are the two largest survivors. The `wanted` entry of `crypto-vol-managed` (a survivorship-free order-book dataset) applies here too.

## Literature issues opened

None. Moreira and Muir (2017) and Cederburg et al. (2020) are reviewed in `docs/literature/`.
