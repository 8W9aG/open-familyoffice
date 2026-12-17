# Time-series momentum, long only and capped, with a risk target for each asset

A revision of `time-series-momentum-long-capped-trend` in the `time-series-momentum` family, drawn as `draw-1217031001` (crypto, monthly, revise).

## What failed in `time-series-momentum-long-capped-trend`

Its trend filter worked as its thesis said: the net Sharpe ratio rose from +0.51 to +0.54 and the drawdown fell from −22.7% to −20.7%. But it was rejected. The deflated Sharpe ratio was 0.882 over the family's trials, its mean excess over the benchmark after costs was negative, and after 2009, the end of Moskowitz, Ooi and Pedersen's sample, its net Sharpe ratio was 0.75 against the benchmark's 0.79. Its write-up names what it did without: **equal risk per asset**. Its sizing weights the trending assets inverse to their volatility and then scales them to a gross of 1. So when few assets trend, the budget that the others free goes to the assets that remain, each up to a third. When only BTC-USD and one quiet asset trend, BTC-USD holds a third of the book, at a volatility of 60% to 80% a year. That is the time at which a crypto trend is most likely to be late and to reverse.

## The claim

Sizing each trending asset to its own risk target, as Moskowitz, Ooi and Pedersen do, in place of scaling the trending assets to a gross of 1, gives a higher net Sharpe ratio than `time-series-momentum-long-capped-trend`, with a drawdown no deeper.

## The mechanism

Moskowitz, Ooi and Pedersen size each position to an ex-ante volatility of 40% a year and average the positions over all N assets, whether they trend or not. So an asset's share of risk doesn't depend on how many other assets trend, and the risk budget of an asset that doesn't trend stays in bills. The parent's normalisation does the opposite: it adds risk to the book when the cross-section of trends is thin, which is when the trends are weakest. With a risk target per asset, BTC-USD's share is about 0.40 / 0.70 / 6, near 10%, in every month that it trends, against up to a third in the parent. The low-volatility assets (TLT, EURUSD, SPY, GLD) reach the cap of a third, as in the parent. The book loses to no one in particular: it earns the trend premium, which Moskowitz, Ooi and Pedersen tie to slow reaction to news and then overreaction, and it gives up a little of it when a thin trend continues.

## The sources

- Moskowitz, Ooi and Pedersen (2012), reviewed in `docs/literature/time-series-momentum.md`: the risk target of 40% for each asset and the average over all N. Its sample ends in 2009, and it was published in 2012. The backtest is split at that date.
- Huang, Li, Wang and Zhou (2020), reviewed in `docs/literature/time-series-momentum-is-it-there.md`, for dropping the shorts, as the parent did.
- `time-series-momentum-long-capped-trend`'s run, and its note on equal risk per asset.

## What the dependency graph says

The thesis uses no graph edge. The latest build has no usable edge into `GLD` (`docs/tickers/GLD.md`, section 4, `data_through: 2026-12-10`), and there is no report for the other five tickers. The rule reads only each asset's own past price.

## The exact rule

At the start of each month, for each of SPY, TLT, GLD, USO, EURUSD and BTC-USD:

- The score is 1 when its return over the last 252 weekday bars is above zero (`zero: 0`), else 0. An asset with a score of 0 is in bills.
- An asset with a score of 1 holds `target_vol / σ / 6`, where `target_vol` is 0.40 and σ is its annual volatility over the last 252 bars (`vol_window: 252`). Six is the number of assets, whether they trend or not.
- Each share is capped at a third (`third: 0.3333`), and the book's gross is capped at 1, scaled down in proportion when it is over 1. The rest is in bills.

In the grammar, this is `weights: forecast` with the binary score and `forecast_cap: 1`. A forecast cap of 1 makes each held asset's forecast exactly 1, because its score is 1 and its trailing mean absolute score is at most 1. So the forecast weights reduce to the risk unit `target_vol / σ / 6`. `family: time-series-momentum`. Benchmark: 1/N of the six, as in the parent.

The parameters 0.40, 252 and a third are the source's and the parent's. No value was tried before the test.

## The result expected, and what refutes it

Expected: a mean gross exposure below the parent's 64.9%, a lower share of risk in BTC-USD, a net Sharpe ratio above the parent's +0.54, and a drawdown no deeper than its −20.7%.

Refuted if the net Sharpe ratio is at or below +0.54, or the drawdown is deeper than −20.7%.
