# Quarterly variance-managed BTC and ETH

Draw `draw-1210055751`: a revise draw for a quarterly strategy in the crypto market, on `crypto-vol-managed`. This thesis is committed before any test.

## In brief

- **Claim:** Scaling a BTC and ETH book by the inverse of its trailing variance, not its volatility, raises its Sharpe ratio and cuts its drawdown.
- **Rule:** Each quarter, hold BTC-USD and ETH-USD by inverse 90-day volatility, scaled by min(1, 0.16 / variance), and bills for the rest.
- **Result:** Sharpe +1.10 and +40.9% a year, against bills' +2.4% a year, from 2016 to 2026, with a drawdown of 53%; candidate.

## What failed in `crypto-vol-managed`

`crypto-vol-managed` holds BTC-USD and ETH-USD at inverse-volatility weights over 90 daily bars, and scales the book down to a 40% annual volatility, never up. Its record (Coinbase prices, 2016 to 2026) is a paper trade with a Sharpe ratio of +1.10, but two things failed:

- **The drawdown stayed deep.** It lost 61% from peak to trough. The scale is `0.40 / σ`, so a book with a trailing volatility of 90% still holds 44% in crypto.
- **It earned less than BTC-USD held** (the market competitor check), with a mean gross exposure of 66%.

Its own write-up sorts the quarters by trailing volatility. The quarters with the highest trailing volatility (mean 91%) had a quarterly Sharpe ratio of +0.50, against +0.85 and +1.30 in the other two thirds. So the high-volatility quarters pay least for their risk, and a scale of `0.40 / σ` cuts them too little.

The three revisions so far did not fix this. A trend condition over 90 bars (`crypto-vol-managed-trend`, +0.79) and over 365 bars (`crypto-vol-managed-trend-12m`, +0.72) missed recoveries. Hourly measurement (`crypto-vol-managed-hourly`, +0.78) paid more costs and kept a 73% drawdown.

## The claim

Scaling the book by the inverse of its trailing variance, as Moreira and Muir (2017) do, in place of the inverse of its volatility, raises the Sharpe ratio of the quarterly BTC-USD and ETH-USD book and cuts its drawdown.

## The mechanism

Moreira and Muir's weight is `c / σ²`. Volatility clusters over quarters, and the expected return does not rise with it. The mean-variance weight is then proportional to `μ / σ²`, not `μ / σ`. With a constant `μ`, a scale by variance is the efficient one, and a scale by volatility under-reacts to a change in risk.

For this book, the variance scale holds more crypto when the trailing volatility is low (up to the cap of 1) and much less when it is high. At `c = 0.40² = 0.16`:

| Trailing volatility | Volatility scale `0.40 / σ` | Variance scale `0.16 / σ²` |
| --- | --- | --- |
| 40% or less | 1.00 | 1.00 |
| 47% (the low third's mean) | 0.85 | 0.72 |
| 64% (the middle third's mean) | 0.63 | 0.39 |
| 91% (the high third's mean) | 0.44 | 0.19 |

So the variance scale moves the book's risk from the high-volatility quarters, which paid least, to the calm ones. Who loses: holders who keep full crypto exposure through the high-volatility quarters, such as leveraged holders who are forced to sell into the falls.

## The sources

- Moreira, A. and Muir, T. (2017). Volatility-managed portfolios. *Journal of Finance* 72(4), 1611–1644 (`docs/literature/volatility-managed-portfolios.md`). The rule is `(c / σ²_t) f_{t+1}`. The page gives the sample end as 2015 and the publication as 2017.
- Cederburg, O'Doherty, Wang and Yan (2020), the reply (`docs/literature/volatility-managed-portfolios-reply.md`): the gain mostly fails in real time. This test is real time: `c` is fixed before the test, and the harness reads only past bars.
- Harvey et al. (2018), `docs/literature/impact-of-volatility-targeting.md`: the gain of a volatility scale comes from the leverage effect, which BTC and ETH do not show (`docs/literature/asymmetric-volatility-cryptocurrencies.md`). So any gain here must come from the low pay of high-volatility quarters, not from momentum.
- `crypto-vol-managed`'s own tertile table (above). That table is in-sample hindsight from this family's earlier trial, so this revision counts as one more trial of the family.

## What the dependency graph says

No ticker report exists for BTC-USD or ETH-USD in `docs/tickers/`. The rule reads only each coin's own past prices. It uses no edge of the dependency graph.

## The exact rule

- Tickers: `[BTC-USD, ETH-USD]`, Coinbase Exchange daily bars. Horizon: `quarterly`. Benchmark: `cash` (`DTB3`), as for the family. Family: `crypto-vol-managed`.
- Score: `price`. Sizing: `weights: inverse_volatility`, `side: long`, `window: 90`, and `target_variance: 0.16` in place of `target_volatility: 0.40`. The scale is `min(1, 0.16 / σ²)`, with `σ` the annual volatility of the weighted book over the last 90 daily bars. The rest earns `DTB3`.
- Parameters: `vol_window: 90`, `target_var: 0.16`. Both are set by the root (90 bars, and 0.40 squared), not tuned.

## The result expected, and what refutes it

Expected: a mean gross exposure below the root's 66%, a net Sharpe ratio above the root's +1.10, and a drawdown shallower than its 61%. Costs stay within Carver's one-third.

Refuted if the net Sharpe ratio is at or below `crypto-vol-managed`'s +1.10, or if the drawdown is not shallower than 61%. If the Sharpe ratio is lower and the drawdown shallower, the variance scale only took less risk, and did not take it more efficiently, so the thesis fails.

## The result

The test: `scripts/backtest.py crypto-vol-managed-variance`, on Coinbase Exchange daily bars of BTC-USD and ETH-USD at the `quarterly` horizon, from 2016-01-02 to 2026-12-09 (3,995 periods). Idle cash earns `DTB3`, which is also the benchmark. Fills pay Coinbase costs with range-estimated spreads. The returns are before UK tax. The family rerun (`--family`) ran `crypto-vol-managed` on the same bars on the same day.

**Verdict label: paper trade.** Every hard gate passed: the look-ahead oracle, the DSR (0.998 against 0.95, over 5 trials of the family), StepM, the excess after costs and tax (+0.000899 a period over bills), and the position (mean gross exposure 46.9%). Costs took 3% of the Sharpe ratio before costs. It is not a pool candidate (exposure null p = 0.103 against 0.05). Warnings: the market competitor (mean excess over BTC-USD of −0.000839 a period), the lower tail exponent (2.47 ± 0.17), the crisis windows, and bad ticks.

| Metric, net of costs and before UK tax | `crypto-vol-managed-variance` | `crypto-vol-managed` (rerun) |
| --- | --- | --- |
| A year | +40.9% | +53.9% |
| Volatility | 34.5% | 46.6% |
| Sharpe ratio | +1.10 | +1.11 |
| Sortino ratio | +1.67 | +1.65 |
| Max drawdown | −53.1% | −61.0% |
| Mean gross exposure | 46.9% | 66.3% |
| Exposure null percentile | 0.898 | 0.963 |

**The thesis is refuted.** The thesis set two conditions: a Sharpe ratio above the root's, and a shallower drawdown. The drawdown is shallower, by 8 points. The Sharpe ratio is not higher: +1.10 against +1.11. This is the case that the thesis named in advance: the variance scale took less risk, but it did not take it more efficiently. A root book scaled to the same 34.5% volatility would have about the same Sharpe ratio and a similar drawdown. The timing also got weaker: the share of random exposure paths with the same mean exposure that the book beats fell from 0.963 to 0.898.

**After the source.** All 3,995 periods are after Moreira and Muir's sample end (2015-12-31). The Sharpe ratio after it is +1.17, so the gate holds, but it is the same span as the whole test, and it says nothing about the variance scale against the volatility scale.

**Why it failed.** The root's tertile table (in-sample, on Yahoo prices) gave the high-volatility quarters the lowest quarterly Sharpe ratio, +0.50. But the low-volatility third (+0.85) also paid less than the middle third (+1.30). The variance scale moves risk from the high third to the low and middle thirds, and the low third does not pay more than the average. So the reweighting across quarters roughly cancels. With two coins and about 44 quarters, a difference of 0.01 in the Sharpe ratio is noise.

## What it did without

- **Leverage.** A crypto book's gross is capped at 1 (`MARKET_MARGIN`), so the variance scale can only cut risk. Moreira and Muir's rule levers up in calm months. In this book the cap binds whenever the trailing volatility is under 40%, which is rare for crypto. So the test is of the cut, not of the full rule.
- **A month's variance.** Moreira and Muir use the last 22 daily returns. This revision keeps the root's 90 bars, to change one thing at a time.
- **Survivors.** BTC-USD and ETH-USD are the two largest survivors. The `wanted` entry of `crypto-vol-managed` (a survivorship-free order-book dataset) applies here too.

## Literature issues opened

None. Moreira and Muir (2017), Cederburg et al. (2020), Harvey et al. (2018) and Baur and Dimpfl (2018) are reviewed in `docs/literature/`.
