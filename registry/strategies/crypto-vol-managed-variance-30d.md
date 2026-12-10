# Quarterly variance-managed BTC and ETH, on a month's variance

Draw `draw-1210110015`: a revise draw for a quarterly strategy in the crypto market, on `crypto-vol-managed-variance`. This thesis is committed before any test.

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
