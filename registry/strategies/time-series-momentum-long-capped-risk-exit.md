# Time-series momentum, long only and capped, with a risk target for each asset and a one-month exit

A revision of `time-series-momentum-long-capped-risk` in the `time-series-momentum` family, drawn as `draw-1218233234` (bonds, monthly, revise).

## In brief

- **Claim:** Leaving an asset when its one-month return turns negative cuts `time-series-momentum-long-capped-risk`'s 2008 drawdown and keeps its Sharpe ratio.
- **Rule:** Each month, hold each of six assets whose 252-day and 21-day returns are both positive at 0.40 / σ / 6, capped at a third, gross at most 1, else bills.
- **Result:** Sharpe +0.48 against buy and hold's +0.53 from 1994 to 2026, with a drawdown of 16% against 78%; rejected.

## What failed in `time-series-momentum-long-capped-risk`

Its risk target for each asset raised the net Sharpe ratio from the parent's +0.53 to +0.61, and to +0.82 after 2009. But its drawdown was −24.1%, deeper than the −20.7% that its thesis named as a refutation, and its deflated Sharpe ratio was 0.820, so it was rejected. Its worst loss ran from 2008-07-14 to 2008-11-13. Its write-up blamed the slow 252-day volatility estimate. The revision `time-series-momentum-long-capped-risk-fast` tested that, with a 63-day estimate, and the loss fell only to −22.4%, at a lower Sharpe ratio (+0.56). Its write-up concluded: "Its 2008 loss comes from holding the quiet assets at their cap of a third when the crisis began, and a shorter window moves that by little."

So the size of the shares is not the cause. The cause is that the book still holds an asset whose trend has already turned. In July 2008 oil, the euro and gold peaked. Their 252-day returns stayed above zero for months after the peak, so a 12-month signal kept them in the book through the fall. The bond in the book, TLT, rose in that crisis. A book that leaves the reversing assets sooner keeps more of its weight in the asset that hedges the crisis, and in bills.

## The claim

Adding a one-month exit to `time-series-momentum-long-capped-risk` gives a drawdown no deeper than the parent family's −20.7%, at a net Sharpe ratio no lower than `time-series-momentum-long-capped-risk`'s +0.61.

## The mechanism

A 12-month return is positive for many months after a peak, because it still includes the rise. A 21-day return turns negative within a month of a reversal. Requiring both to be positive keeps the 12-month signal as the trend, and uses the one-month return only to leave. Moskowitz, Ooi and Pedersen find that returns persist at horizons from 1 to 12 months, so a positive one-month return is itself a weak trend signal, not noise. The cost is whipsaw: in a long trend with a dip of a month, the book leaves and comes back, and pays to trade twice. The trend premium is the same as in the parent: slow reaction to news, then overreaction, and the overreaction is what a fast exit avoids.

## The sources

- Moskowitz, Ooi and Pedersen (2012), reviewed in `docs/literature/time-series-momentum.md`: the risk target of 40% for each asset, the average over all N, and persistence at horizons from 1 to 12 months. Its sample ends in 2009, and it was published in 2012. The backtest is split at that date.
- Huang, Li, Wang and Zhou (2020), reviewed in `docs/literature/time-series-momentum-is-it-there.md`, for dropping the shorts, as the parent did.
- The runs of `time-series-momentum-long-capped-risk` and `time-series-momentum-long-capped-risk-fast`, and their notes on the 2008 loss.

## What the dependency graph says

The thesis uses no graph edge. The latest build has no usable edge into `GLD` (`docs/tickers/GLD.md`, section 4), and there is no report for the other five tickers. The rule reads only each asset's own past price.

## The exact rule

At the start of each month, for each of SPY, TLT, GLD, USO, EURUSD and BTC-USD:

- The asset is held when its return over the last 252 weekday bars is above zero (`zero: 0`) **and** its return over the last 21 weekday bars (`exit: 21`) is above zero. Otherwise it is in bills.
- A held asset holds `target_vol / σ / 6`, where `target_vol` is 0.40 and σ is its annual volatility over the last 252 bars (`vol_window: 252`). Six is the number of assets, whether they are held or not.
- Each share is capped at a third (`third: 0.3333`), and the book's gross is capped at 1. The rest is in bills.

In the grammar, the score is the parent's binary 252-day score, and `when` is the `and` of the 252-day and the 21-day tests. The sizing is the parent's: `weights: forecast`, `forecast_cap: 1`, `target_volatility: 0.40`, `cap: a third`. `family: time-series-momentum`. Benchmark: 1/N of the six, as in the parent.

The 21-day window is the shortest horizon in Moskowitz, Ooi and Pedersen's range and the `fast` window of the family's vote members. It was chosen before the test. No other value was tried.

## The result expected, and what refutes it

Expected: a 2008 loss shallower than the parent's −24.1%, a drawdown no deeper than −20.7%, a lower time in market and mean gross exposure than the parent's 91.5% and 68.5%, higher costs than its 48.1% of capital, and a net Sharpe ratio at or above +0.61.

Refuted if the drawdown is deeper than −20.7%, or the net Sharpe ratio is below +0.61.

## The result

The test: `uv run python scripts/backtest.py time-series-momentum-long-capped-risk-exit --family`, on Yahoo's prices (Coinbase Exchange's for BTC-USD) from 1994-02-02 to 2026-12-18 (9,931 periods), with idle cash at the three-month bill rate, FX carry and UK tax. The family now counts 33 trials, and every member was rerun to count them. No member's verdict changed.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.505 against the level 0.95, over the family's 33 trials. StepM does not reject a zero alpha at a family-wise error of 10%. The first run of this unit, before the family was rerun, counted one trial and gave the label candidate. The label above is the one after the whole family was counted. The mean excess over the benchmark after costs and tax is −0.000533 a period, so the check of excess after costs fails.

| Metric | This trial, net | `time-series-momentum-long-capped-risk`, net | Buy and hold (each at its listing, an equal share, #1422) | 1/N |
| --- | --- | --- | --- | --- |
| Total | +541.6% | +1,016.4% | +11,632.0% | |
| A year | +5.8% | +7.6% | +15.5% | +8.9% |
| Volatility | 7.1% | 8.6% | 34.7% | |
| Sharpe ratio | +0.48 | +0.61 | +0.54 | +0.50 |
| Max drawdown | −15.6% | −24.1% | −78.1% | −46.7% |

Time in market was 77.2%, against the parent's 91.5%, and the mean gross exposure was 45.6%, against 68.4%. Costs came to 69.3% of capital, against 48.1%, and took 11% of the Sharpe ratio before costs. Capital efficiency was 0.074, against 0.076.

**Where the drawdown came from.** The exit did what the mechanism said in 2008. From 2008-07-14 to 2008-11-13, the span of the parent's worst loss, this trial lost 10.2% against the parent's 23.8%. It also lost less from 2020-02-15 to 2020-04-30 (−1.0% against −3.5%) and made +3.0% in 2022 against −0.8%. Its worst loss is now the crypto fall from 2018-01-28 to 2018-12-24: −15.6%, against the parent's −16.9% over that span. So a one-month exit helped little in the crypto fall, which this test does not break down further.

**After the source.** Moskowitz, Ooi and Pedersen's sample ends in 2009. Before 2010 the net Sharpe ratio was +1.19 against the benchmark's +0.67. After it, +0.67 against +0.66, over 5,867 periods, where the parent had +0.82. The mean excess over the benchmark after 2009 was −0.073% a period. So the edge in Sharpe ratio after the source shrank to almost nothing, and the edge in return did not hold.

**The thesis did not hold.** It named a drawdown deeper than −20.7% or a net Sharpe ratio below +0.61 as refutations. The drawdown was −15.6%, the shallowest in this branch of the family, but the net Sharpe ratio fell to +0.48, so the second refutation applies. The exit took the book out of the market 14 points more of the time and cut its mean gross exposure by a third. The volatility fell from 8.6% to 7.1%, but the return a year fell further, from +7.6% to +5.8%, so the return per unit of risk fell too. Part of that is whipsaw: costs rose by 21 points of capital. A one-month exit trades return for a shallower drawdown. It is not a better trend signal here.

## What it did without

- **A smaller exit than the whole share.** The rule leaves an asset in full when its one-month return turns negative. A blend, such as half the share on the 12-month signal and half on both, would cut the share more gently and trade less. It is a further trial in this family.
- **Leverage.** Crypto's venue margin caps the book's gross at 1, so the book can't scale its lower risk back up to the parent's 8.6% volatility. At the parent's volatility, this book's return per unit of risk would be the comparison that matters.
- **A rebalance inside the month.** The book trades monthly, so a reversal inside the month changes no share until the next rebalance.

## Literature issues opened

None. Both sources are reviewed in `docs/literature/`.

## Rerun with a spread in every month (2026-12-27, #1358)

Yahoo's daily bars of a currency pair have no high or low after 2010-08-03, so the harness can't estimate a spread from them. The registry's quoted spreads held only from 2024. So each fill of a pair from 2010-09 to 2023-12 paid no spread. The quoted spreads now hold from 2010-09-01 (`registry/README.md`, `spread`). Only a fill before that date still pays an estimate from the bars' ranges, so an older remark here on estimated spreads up to 2024 holds only up to 2010-08. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +5.80% | +5.79% |
| Sharpe ratio, net | +0.478 | +0.478 |
| Maximum drawdown | -15.7% | -15.7% |
| Costs, of capital | 70.7% | 70.9% |
| Deflated Sharpe ratio | 0.408 | 0.405 |

The verdict does not change.

## Rerun with a registered spread (2026-12-27, #4485)

This strategy holds `USO`, which had no registered spread. So each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2024-01-01 it now pays 9.13 bp. The figure for `USO` is a stand-in, and probably too high, because no readable page states its spread. Before that date the estimate stays (`registry/README.md`, `spread`). Both runs end on the same bar. The earlier run is of 2026-12-19, before the harness charged price impact (#3492). So the difference also holds that and other later changes to the harness.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +5.79% | +5.82% |
| Sharpe ratio, net | +0.478 | +0.481 |
| Maximum drawdown | -15.7% | -15.7% |
| Costs, of capital | 70.9% | 66.4% |
| Deflated Sharpe ratio | 0.405 | 0.414 |

The verdict does not change.
