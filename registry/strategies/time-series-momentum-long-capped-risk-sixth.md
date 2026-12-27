# Time-series momentum, long only, with a risk target for each asset capped at a sixth

A revision of `time-series-momentum-long-capped-risk` in the `time-series-momentum` family, drawn as `draw-1219114812` (equities, monthly, revise).

## In brief

- **Claim:** Capping each asset at a sixth in place of a third cuts `time-series-momentum-long-capped-risk`'s 2008 drawdown and keeps its Sharpe ratio.
- **Rule:** Each month, hold each of six assets with a positive 252-day return at 0.40 / σ / 6, capped at a sixth, else bills.
- **Result:** Sharpe +0.64 against buy and hold's +0.53 from 1994 to 2026, with a drawdown of 19% against 78%; rejected.

## What failed in `time-series-momentum-long-capped-risk`

It was rejected. Its deflated Sharpe ratio was 0.820 over the family's 29 trials, and its mean excess over the benchmark after costs was negative. Its thesis named a drawdown deeper than −20.7% as a refutation, and its worst loss was −24.1%, from 2008-07-14 to 2008-11-13. Its write-up gives the cause. In mid-2008 the trailing volatilities of the quiet assets were low, so the risk target `0.40 / σ / 6` gave them shares far above a sixth, up to the cap of a third. With EURUSD at a volatility near 9% and TLT near 14%, the uncapped target is 0.74 and 0.47. So two or three quiet assets could fill the whole gross of 1.

Two revisions tried to fix this, and both were rejected:

- `time-series-momentum-long-capped-risk-fast` estimated volatility over 63 bars in place of 252. The 2008 loss fell only to −22.4%, and the net Sharpe ratio fell to +0.56. Its write-up says: "Its 2008 loss comes from holding the quiet assets at their cap of a third when the crisis began, and a shorter window moves that by little."
- `time-series-momentum-long-capped-risk-exit` also left an asset when its one-month return turned negative. The drawdown fell to −15.6%, but the net Sharpe ratio fell to +0.48, because the book left the market more often and paid more in costs.

Neither revision changed the cap of a third, which the first write-up names as the cause.

## The claim

When each asset's share is capped at a sixth, its equal share of the six, in place of a third, the risk target can only scale an asset down from an equal share, never up. This cuts the 2008 drawdown of `time-series-momentum-long-capped-risk` and keeps its net Sharpe ratio.

## The mechanism

Moskowitz, Ooi and Pedersen size each position to an ex-ante volatility of 40% a year and use leverage to do so. A book with a gross of at most 1 can't do this, so in the parent the risk target worked only as a tilt: it moved weight from the volatile assets (BTC-USD, USO) to the quiet ones (EURUSD, TLT, SPY, GLD), up to a third each. A risk estimate from a calm trailing year is lowest just before a shock, so the tilt was largest when it was most wrong. In 2008 the quiet assets that trended were the euro and gold, both the other side of one dollar move (the `EURUSD` report gives their correlation as 0.353). So the book held one bet at nearly its full gross.

With a cap of a sixth, each quiet asset holds at most a sixth, as in the 1/N benchmark. The risk target still cuts BTC-USD to about `0.40 / 0.70 / 6`, near 10%, and USO when its volatility is above 40%. So no single trend, and no two correlated trends, can hold more than a third of the book. The book gives up the tilt toward the quiet assets. In the parent that tilt raised the return of the low-volatility trends, but it also concentrated the book in them. The book loses to no one in particular: it earns the trend premium that Moskowitz, Ooi and Pedersen tie to slow reaction to news and then overreaction.

## The sources

- Moskowitz, Ooi and Pedersen (2012), reviewed in `docs/literature/time-series-momentum.md`: the risk target of 40% for each asset and the average over all N. Its sample ends in 2009, and it was published in 2012. The backtest is split at that date.
- Huang, Li, Wang and Zhou (2020), reviewed in `docs/literature/time-series-momentum-is-it-there.md`, for dropping the shorts, as the parent did.
- The write-ups of `time-series-momentum-long-capped-risk`, `time-series-momentum-long-capped-risk-fast` and `time-series-momentum-long-capped-risk-exit`, for where the 2008 loss came from.

## What the dependency graph says

The thesis uses no graph edge. The latest build has no usable edge into `EURUSD` (`docs/tickers/EURUSD.md`, section 4, `data_through: 2026-12-17`), `GLD` (`docs/tickers/GLD.md`, `data_through: 2026-12-10`) or `TLT` (`docs/tickers/TLT.md`, `data_through: 2026-12-16`). There is no report for SPY, USO or BTC-USD. The rule reads only each asset's own past price. The correlation of the euro with gold comes from the `EURUSD` report's profile, which reads the full history. The thesis uses it only to explain the parent's loss, not to set a parameter.

## The exact rule

At the start of each month, for each of SPY, TLT, GLD, USO, EURUSD and BTC-USD:

- The score is 1 when its return over the last 252 weekday bars is above zero (`zero: 0`), else 0. An asset with a score of 0 is in bills.
- An asset with a score of 1 holds `target_vol / σ / 6`, where `target_vol` is 0.40 and σ is its annual volatility over the last 252 bars (`vol_window: 252`). Six is the number of assets, whether they trend or not.
- Each share is capped at a sixth (`sixth: 0.1667`), in place of the parent's third. The book's gross is capped at 1, as in the parent, but with six shares of at most a sixth it can't pass 1. The rest is in bills.

In the grammar, this is the parent's spec with `cap: sixth`. Benchmark: 1/N of the six, as in the parent. `family: time-series-momentum`.

The cap of a sixth is 1/N for six assets, the benchmark's share. No other value was tried before the test.

## The result expected, and what refutes it

Expected: a lower mean gross exposure than the parent's 68.5%, a lower volatility than its 8.6%, a worst loss in 2008 shallower than its −24.1%, a drawdown no deeper than −20.7%, and a net Sharpe ratio at or above +0.61.

Refuted if the drawdown is deeper than −20.7%, or the net Sharpe ratio is below +0.61, the same bar as the two earlier revisions.

## The result

The test: `uv run python scripts/backtest.py time-series-momentum-long-capped-risk-sixth --family`, on Yahoo's prices (Coinbase Exchange's for BTC-USD) from 1994-02-02 to 2026-12-18 (9,931 periods), with idle cash at the three-month bill rate, FX carry and UK tax. The family now counts 35 trials, and every member was rerun to count them. No member's verdict changed.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.808 against the level 0.95, over the family's 35 trials. StepM does not reject a zero alpha at a family-wise error of 10%. The mean excess over the benchmark after costs and tax is −0.000479 a period, so the check of excess after costs fails. The first run of this unit, before the family was rerun, counted one trial and gave the label candidate. The label above is the one after the whole family was counted.

| Metric | This trial, net | `time-series-momentum-long-capped-risk`, net | Buy and hold (each at its listing, an equal share, #1422) | 1/N |
| --- | --- | --- | --- | --- |
| Total | +699.3% | +1,016.4% | +11,632.0% | |
| A year | +6.5% | +7.6% | +15.6% | +8.9% |
| Volatility | 6.3% | 8.6% | 34.7% | |
| Sharpe ratio | +0.64 | +0.61 | +0.54 | +0.50 |
| Max drawdown | −18.6% | −24.1% | −78.1% | −46.7% |

Time in market was 91.5%, as for the parent. The mean gross exposure was 42.1%, against 68.4%. Costs came to 28.4% of capital, against 48.1%, and took 3% of the Sharpe ratio before costs. Capital efficiency was 0.095, against 0.076, the highest in this branch of the family.

**Where the drawdown came from.** The worst loss still ran over the parent's span, from 2008-07-14 to 2008-11-13, but it was −18.6% against −24.1%. Over the other falls of the parent's branch, the cap helped too: from 2018-01-28 to 2018-12-24 the book lost 10.9% against the parent's 16.9%, from 2020-02-15 to 2020-04-30 it lost 2.8% against 3.5%, and in 2022 it made +1.4% against −0.8%. These figures come from the daily series in the two records. The 2008 loss is still the largest. At a sixth each, the assets that trended in mid-2008 held about two thirds of the book, and they fell together. So the cap cut the concentration, but it did not remove the common dollar move. The record does not split the loss by asset, so this test does not say which assets lost most.

**After the source.** Moskowitz, Ooi and Pedersen's sample ends in 2009. Before 2010 the net Sharpe ratio was +1.39 against the benchmark's +0.67. After it, +0.94 against +0.66, over 5,867 periods, where the parent had +0.82. So the edge in Sharpe ratio held after the source, and it is the largest in this branch. The mean excess over the benchmark after 2009 was −0.068% a period, so the edge in return did not hold: the book holds 42% of capital on average, and the benchmark holds all of it.

**The thesis held, but the unit is rejected.** The thesis named a drawdown deeper than −20.7% or a net Sharpe ratio below +0.61 as refutations. The drawdown was −18.6% and the net Sharpe ratio +0.64, so neither applies. Each expected change came: a lower gross exposure, a lower volatility, and a shallower 2008 loss. The tilt of the parent toward the quiet assets added return, but it added more risk. The verdict is still rejected, for two reasons that the thesis did not address. First, after 35 trials in the family, a Sharpe ratio of +0.64 does not pass the deflated Sharpe ratio. Second, at 42% gross exposure, the book's return is below the fully invested benchmark's, so its mean excess after costs is negative.

## What it did without

- **Leverage.** The book holds 42% of capital on average. With leverage up to the equity venues' margin of 2, the same weights scaled to the parent's 8.6% volatility would show whether the higher return per unit of risk survives in return. Crypto's venue margin caps the gross at 1 while BTC-USD is in the book. A version without BTC-USD, scaled up, is a further trial in this family.
- **A split of the 2008 loss by asset.** The record keeps the book's gross exposure, not each asset's share, so the write-up can't say which of the trending assets lost most.
- **A benchmark of the same assets from 1994.** Five of the six list after SPY (#1184).

## Literature issues opened

None. Its sources are reviewed already in `docs/literature/`.

## Rerun with a spread in every month (2026-12-27, #1358)

Yahoo's daily bars of a currency pair have no high or low after 2010-08-03, so the harness can't estimate a spread from them. The registry's quoted spreads held only from 2024. So each fill of a pair from 2010-09 to 2023-12 paid no spread. The quoted spreads now hold from 2010-09-01 (`registry/README.md`, `spread`). Only a fill before that date still pays an estimate from the bars' ranges, so an older remark here on estimated spreads up to 2024 holds only up to 2010-08. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +6.52% | +6.52% |
| Sharpe ratio, net | +0.640 | +0.640 |
| Maximum drawdown | -18.6% | -18.6% |
| Costs, of capital | 28.8% | 28.9% |
| Deflated Sharpe ratio | 0.753 | 0.751 |

The verdict does not change.

## Rerun with a registered spread (2026-12-27, #4485)

This strategy holds `USO`, which had no registered spread. So each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2024-01-01 it now pays 9.13 bp. The figure for `USO` is a stand-in, and probably too high, because no readable page states its spread. Before that date the estimate stays (`registry/README.md`, `spread`). Both runs end on the same bar. The earlier run is of 2026-12-19, before the harness charged price impact (#3492). So the difference also holds that and other later changes to the harness.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +6.52% | +6.54% |
| Sharpe ratio, net | +0.640 | +0.644 |
| Maximum drawdown | -18.6% | -18.6% |
| Costs, of capital | 28.9% | 24.5% |
| Deflated Sharpe ratio | 0.751 | 0.757 |

The verdict does not change.
