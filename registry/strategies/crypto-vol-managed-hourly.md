# Volatility-managed spot crypto, measured and rebalanced hourly

## The claim

If the volatility estimate comes from the last week of hourly bars, and not from 90 daily bars, the volatility-managed book of Bitcoin and Ether stays nearer to its 40% target. Its drawdown is then smaller, and its Sharpe ratio is above `crypto-vol-managed`'s.

## The mechanism

Moreira and Muir (2017) scale a factor by the inverse of its recent variance. The gain comes from this: variance persists and is predictable, and the return does not rise with it. The estimate that predicts next week's variance best is a recent one from many observations. A week of hourly returns has 168 observations. 90 daily returns have 90, and most of them are months old.

`crypto-vol-managed` measures 90 days of volatility once a quarter. Its realised volatility was 53.3% a year against its target of 40%, and its drawdown was 69%. So the quarterly scale was late: crypto's volatility changes within a quarter. An hourly estimate sees a volatility spike in hours, and cuts the book before most of it.

Who loses: holders with a fixed position, who keep their full size through each volatility spike, and who take the large losses that come in those spikes.

The risk is the cost. Each hourly unit in the registry so far lost from its fees (`crypto-efficiency-trend-hourly`, `crypto-funding-hour` and others). An hourly target moves each hour. So the rule keeps a held position while its target is within 25% of it (`buffer`, #1429), and trades only when the volatility moves by more than that.

## The sources

- Moreira and Muir (2017), "Volatility-managed portfolios", *Journal of Finance* 72(4). `docs/literature/volatility-managed-portfolios.md` reviews it. Its sample ends in 2015, and it was published in 2017. The backtest is split at the sample end.
- Patton (2011), `docs/literature/patton-volatility-forecast-comparison.md`: an estimate from more intraday intervals is a less noisy proxy of the true variance. That is the reason to use hourly bars.
- `crypto-vol-managed`'s run and write-up, and `crypto-vol-managed-trend`'s.

**Hindsight.** I read the records of `crypto-vol-managed` and `crypto-vol-managed-trend`, and of the hourly crypto units, before I wrote this. This is the third trial in the `crypto-vol-managed` family, and the spec names that family.

## The exact rule

`crypto-vol-managed`'s rule, with a shorter window on hourly bars, and a buffer.

- **Data:** Coinbase Exchange's hourly bars of BTC-USD and ETH-USD.
- **When it acts:** each hour.
- **Weights:** the two coins, weighted by the inverse of the volatility of their hourly returns over the last 168 bars (one week).
- **Volatility target:** scale the book down to 40% a year, on the same 168 bars, never up. The rest is in bills.
- **Buffer:** keep a held position while its target is within 25% of its drifted weight.
- **Parameters:** `vol_window: 168`, `target_vol: 0.40`, `buffer: 0.25`. The target is the family's. The window is one week, and the buffer is the value that `har-vol-managed-open` uses. Neither is tuned. This is the one trial of this rule.
- **Family:** `crypto-vol-managed`. **Benchmark:** `cash`, as for `crypto-vol-managed`, so that the records compare.

## The result expected, and what refutes it

Expected: a realised volatility nearer to 40% than `crypto-vol-managed`'s 53.3%, a drawdown under 60%, and a net Sharpe ratio above `crypto-vol-managed`'s +1.07 over the same span.

Refuted if the net Sharpe ratio is not above `crypto-vol-managed`'s, or if the drawdown is not smaller. A pass against bills alone doesn't support the claim, because any rule that held these two coins over this span beat bills.
