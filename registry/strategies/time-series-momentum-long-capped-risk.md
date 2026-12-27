# Time-series momentum, long only and capped, with a risk target for each asset

A revision of `time-series-momentum-long-capped-trend` in the `time-series-momentum` family, drawn as `draw-1217031001` (crypto, monthly, revise).

## In brief

- **Claim:** Sizing each trending asset to its own 40% risk target over six slots beats `time-series-momentum-long-capped-trend`, which scales the trending assets to a gross of 1.
- **Rule:** Each month, hold each of six assets with a positive 252-day return at 0.40 / σ / 6, capped at a third, gross at most 1, else bills.
- **Result:** Sharpe +0.61 against buy and hold's +0.53 from 1994 to 2026, with a drawdown of 24% against 78%; rejected.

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

## The result

The test: `uv run python scripts/backtest.py time-series-momentum-long-capped-risk --family`, on Yahoo's prices (Coinbase Exchange's for BTC-USD) from 1994-02-02 to 2026-12-16 (9,929 periods), with idle cash at the three-month bill rate, FX carry and UK tax. The family rerun changed no member's verdict.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.820 against the level 0.95, over the family's 29 trials. StepM does not reject a zero alpha at a family-wise error of 10%. The mean excess over the benchmark after costs and tax is −0.000460 a period. The first run of this unit, before the family was rerun, counted one trial and gave the label candidate. The label above is the one after the whole family was counted.

| Metric | This trial, net | `time-series-momentum-long-capped-trend`, net, rerun | Buy and hold (each at its listing, an equal share, #1422) | 1/N |
| --- | --- | --- | --- | --- |
| Total | +996.0% | +722.0% | +11,206.3% | |
| A year | +7.6% | +6.6% | +15.5% | +8.8% |
| Volatility | 8.6% | 8.0% | 34.7% | |
| Sharpe ratio | +0.61 | +0.53 | +0.54 | +0.49 |
| Max drawdown | −24.1% | −18.7% | −78.1% | −46.7% |

Time in market was 91.5%, as for the parent, and the mean gross exposure was 68.5%, against 65.4%. Costs came to 48.1% of capital, 4% of the Sharpe ratio before costs. Capital efficiency was 0.075, against 0.064.

**Where the drawdown came from.** The parent's worst loss, −18.7%, ran from 2018-01-28 to 2018-12-24, the year after BTC-USD's peak. Over that span this trial lost 17.0%, so the smaller share of BTC-USD helped a little, as the mechanism said. But this trial's worst loss, −24.1%, ran from 2008-07-14 to 2008-11-13, and over that span the parent lost 18.3%. In mid-2008 the trailing 252-day volatilities of the quiet assets were low, so the risk target gave them large shares. When their volatility rose in the crisis, those shares were too large until the next month's rebalance. A trailing year of volatility is slow, and Moskowitz, Ooi and Pedersen use a faster, exponentially weighted estimate.

**After the source.** Moskowitz, Ooi and Pedersen's sample ends in 2009. Before 2010 the net Sharpe ratio was +1.06 against the benchmark's +0.67. After it, +0.82 against +0.66, over 5,865 periods, where the parent had +0.70. So the Sharpe ratio stayed above the benchmark's after the source, but the mean excess over the benchmark was −0.065% a period. The edge in Sharpe ratio held. The edge in return did not.

**The thesis did not hold.** It named a net Sharpe ratio at or below +0.54, or a drawdown deeper than −20.7%, as refutations. The Sharpe ratio rose to +0.61, but the drawdown was −24.1%, deeper than −20.7%. So the second refutation applies. The risk target per asset improved the Sharpe ratio and the result after the source, but moved the worst loss from the 2018 crypto fall to the 2008 crisis and made it deeper.

## What it did without

- **A fast volatility estimate.** The grammar's `window` is one trailing window for the risk target and for the trailing mean of the score. Here it is 252 bars, as in the parent. Moskowitz, Ooi and Pedersen use an exponentially weighted estimate with a centre of mass near 60 days. A shorter window is a further trial in this family.
- **Leverage.** Crypto's venue margin caps the book's gross at 1, so the book can't scale up to the source's risk when few assets trend.
- **A benchmark of the same assets from 1994.** Five of the six list after SPY (#1184).

## Literature issues opened

None. Its sources are reviewed already in `docs/literature/`.

## Rerun with a spread in every month (2026-12-27, #1358)

Yahoo's daily bars of a currency pair have no high or low after 2010-08-03, so the harness can't estimate a spread from them. The registry's quoted spreads held only from 2024. So each fill of a pair from 2010-09 to 2023-12 paid no spread. The quoted spreads now hold from 2010-09-01 (`registry/README.md`, `spread`). Only a fill before that date still pays an estimate from the bars' ranges, so an older remark here on estimated spreads up to 2024 holds only up to 2010-08. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +7.61% | +7.61% |
| Sharpe ratio, net | +0.610 | +0.610 |
| Maximum drawdown | -24.1% | -24.1% |
| Costs, of capital | 49.1% | 49.2% |
| Deflated Sharpe ratio | 0.695 | 0.693 |

The verdict does not change.

## Rerun with a registered spread (2026-12-27, #4485)

This strategy holds `USO`, which had no registered spread. So each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2024-01-01 it now pays 9.13 bp. The figure for `USO` is a stand-in, and probably too high, because no readable page states its spread. Before that date the estimate stays (`registry/README.md`, `spread`). Both runs end on the same bar. The earlier run is of 2026-12-19, before the harness charged price impact (#3492). So the difference also holds that and other later changes to the harness.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +7.61% | +7.63% |
| Sharpe ratio, net | +0.610 | +0.613 |
| Maximum drawdown | -24.1% | -24.1% |
| Costs, of capital | 49.2% | 42.2% |
| Deflated Sharpe ratio | 0.693 | 0.698 |

The verdict does not change.
