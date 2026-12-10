# Quarterly variance-managed BTC and ETH

Draw `draw-1210055751`: a revise draw for a quarterly strategy in the crypto market, on `crypto-vol-managed`. This thesis is committed before any test.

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
