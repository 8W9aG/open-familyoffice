# Time-series momentum, long only and capped, with a cut when an asset's volatility jumps

A revision of `time-series-momentum-long-capped-risk-fast` in the `time-series-momentum` family, drawn as `draw-1225083704` (commodities, monthly, revise). This thesis was written before any test.

## In brief

- **Claim:** Cutting a trend book's share when its asset's volatility jumps keeps the drawdown within 20.7%, at no cost to the Sharpe ratio.
- **Rule:** Each month, hold each of six assets with a positive 252-day return at 0.40 / σ / 6, capped at a third, times its 252-day over 63-day volatility, clipped at 1, else bills.
- **Result:** Sharpe +0.60 against buy and hold's +0.54 from 1994 to 2026, with a drawdown of 20% against 78%; rejected.

## What failed in `time-series-momentum-long-capped-risk-fast`

It estimated each asset's volatility over 63 weekday bars in place of 252. It was rejected. Its net Sharpe ratio was +0.56, below the +0.61 of `time-series-momentum-long-capped-risk`, and its drawdown was −22.4%, deeper than the −20.7% that its thesis named. Its write-up gives two causes:

1. **The cap hides the volatility.** The risk target asks for `0.40 / σ / 6`, which is over the cap of a third whenever σ is below 20%. So the share of a quiet asset does not move when its volatility goes from 8% to 16%. In 2008 the quiet assets stayed at their cap as the crisis began.
2. **A fast estimate also raises shares.** After a calm spell, a 63-day volatility is below a 252-day one, so the book held larger shares just before a shock. From 2020-02-15 to 2020-04-30 it lost 16.0%, against 15.2% with the slow estimate.

Two sibling trials cut the 2008 loss in other ways. `time-series-momentum-long-capped-risk-sixth` halved the cap (Sharpe ratio +0.64, drawdown −18.6%), and so held less in every month. `time-series-momentum-long-capped-risk-exit` added a one-month exit (+0.48, −15.6%), and paid for it in whipsaw.

## The claim

When each capped share is cut in proportion to the rise of the asset's 63-day volatility over its 252-day volatility, and is never raised, the book's drawdown is no deeper than −20.7%, at a net Sharpe ratio no lower than +0.61.

## The mechanism

Volatility clusters, so an asset that has just become more volatile than its own past year is likely to stay so for the next month. Its expected return does not rise in step (Moreira and Muir). So its share should fall when its volatility jumps. The cut comes after the cap, so it also reaches an asset that sits at the cap, which is cause 1. The factor is at most 1, so a calm spell never raises a share above what the slow estimate gives, which is cause 2.

Nobody pays the rule for the cut. It moves risk out of the months where a unit of risk earned least. The trend part earns from investors who react slowly to news, as in the parent. The rule loses to a holder who stays in full when a shock reverses at once, as in April 2020, because the 63-day volatility stays high for a quarter after the shock.

There is a reason to doubt it. Cederburg, O'Doherty, Wang and Yan find that scaling by past volatility helped about as many of 103 equity strategies as it hurt. Momentum strategies were the exception: the scaled version had the higher Sharpe ratio in 9 of 9. In this repo, `commodity-etf-vol-managed` applied the same kind of factor to six commodity funds with no trend filter, and its Sharpe ratio did not beat 1/N's.

## The sources

- Moskowitz, Ooi and Pedersen (2012), reviewed in `docs/literature/time-series-momentum.md`: the 12-month signal, and the risk target of 40% for each asset over all N. Its sample ends in 2009, and it was published in 2012. The backtest is split at the sample end.
- Moreira and Muir (2017), reviewed in `docs/literature/volatility-managed-portfolios.md`: less risk after volatile months. Their factor is an inverse variance, and it can lever up. This one is a ratio of volatilities, and it cannot.
- Cederburg, O'Doherty, Wang and Yan (2020), reviewed in `docs/literature/volatility-managed-portfolios-reply.md`: the doubt above, and the exception for momentum.

**Hindsight.** The cut was chosen after the family's losses in 2008 and 2020 were known, so the drawdown test is partly in sample. The deflated Sharpe ratio counts the family's trials, but it does not remove this choice.

## What the dependency graph says

The thesis uses no graph edge. The latest build has no usable edge into `TLT`, `GLD` or `EURUSD` (section 4 of each report in `docs/tickers/`). There is no report for SPY, USO or BTC-USD. The rule reads only each asset's own past price.

## The exact rule

At the start of each month, for each of SPY, TLT, GLD, USO, EURUSD and BTC-USD:

- An asset whose return over the last 252 weekday bars is at or below zero is in bills.
- Any other asset gets `target_vol / σ252 / 6`, where `target_vol` is 0.40 and σ252 is its annual volatility over the last 252 bars. The share is capped at a third, and the book's gross is capped at 1. This is `time-series-momentum-long-capped-risk`.
- Then the share is multiplied by σ252 / σ63, clipped at 1, where σ63 is the asset's volatility over its last 63 weekday bars. The cut part is in bills.

Parameters: `lookback: 252`, `vol_window: 252`, `long: 252`, `short: 63`, `third: 0.3333`, `zero: 0`, `target_vol: 0.40`, `one: 1`. The two windows are the two that the family has already used, and no other value was tried. `family: time-series-momentum`. The benchmark is the default, as in the parent.

## The result expected, and what refutes it

Expected: a drawdown of 17% to 20%, a net Sharpe ratio of about +0.62, a mean gross exposure near 60% against 68%, and a smaller loss than −15.2% from 2020-02-15 to 2020-04-30. After more than 35 trials, a pass of the deflated Sharpe ratio is unlikely, so the likely verdict is rejected.

Refuted if the drawdown is deeper than −20.7%, or the net Sharpe ratio is below +0.61. These are the two tests that the parent failed.

## The result

The test: `uv run python scripts/backtest.py time-series-momentum-long-capped-risk-jump`, on Yahoo's prices (Coinbase Exchange's for BTC-USD) from 1994-02-02 to 2026-12-24 (9,937 periods), with idle cash at the three-month bill rate and FX carry. The spec was run once, as the thesis states it. The family now counts 38 trials, and every other member was rerun to count them. No member's verdict changed.

**Verdict label: rejected.** Three gating checks fail:

- **Deflated Sharpe ratio:** 0.696 against the level 0.95, over the family's 38 trials.
- **StepM:** it does not reject a zero alpha at a family-wise error of 10%.
- **Excess after costs and tax:** the monthly Sharpe ratio over the bills is below buy and hold's by 0.0322, with a one-sided p of 0.75. The mean excess is −0.000481 a period.

The figures in this table are net of costs and before UK tax. The two siblings' figures come from their own records, which end on 2026-12-18.

| Metric | This trial, net | `time-series-momentum-long-capped-risk-fast`, net | `time-series-momentum-long-capped-risk`, net | Buy and hold (each at its listing, an equal share, #1422) | 1/N |
| --- | --- | --- | --- | --- | --- |
| A year | +7.1% | +7.3% | +7.6% | +15.7% | +8.9% |
| Volatility | 7.9% | 8.6% | 8.6% | 35.0% | |
| Sharpe ratio | +0.596 | +0.570 | +0.610 | +0.54 | +0.50 |
| Max drawdown | −19.8% | −22.4% | −24.1% | −78.1% | −46.7% |
| Mean gross exposure | 64.3% | 68.3% | 68.4% | | |
| Costs, of capital | 44.1% | 54.9% | 49.1% | | |

**The thesis did not hold.** It named a drawdown deeper than −20.7%, or a net Sharpe ratio below +0.61, as refutations. The drawdown passed, at −19.8%. The Sharpe ratio was +0.596, so the second refutation applies. The miss is 0.014, far inside the sampling error of a Sharpe ratio over 33 years, which is about 0.17. So the test can't tell the three versions apart by Sharpe ratio. The thesis set the line, and the unit is below it.

**What the cut did.** Each line comes from the records' daily series. The Sharpe ratios are over the bills.

| Span | This trial | `time-series-momentum-long-capped-risk-fast` | `time-series-momentum-long-capped-risk` |
| --- | --- | --- | --- |
| Return, 2008-07-14 to 2008-11-13 | −19.8% | −22.4% | −24.1% |
| Mean gross exposure in that span | 82% | 94% | 94% |
| Return, 2020-02-15 to 2020-04-30 | −4.2% | −5.5% | −3.5% |
| Worst loss inside that span | −15.6% | −17.3% | −16.7% |
| Return, 2020-05-01 to 2020-12-31 | +17.2% | +19.3% | +17.8% |
| Sharpe ratio, 1994 to July 2002 | +0.45 | +0.51 | +0.51 |
| Sharpe ratio, August 2002 to 2026-12-18 | +0.63 | +0.59 | +0.64 |

- **In 2008 it worked, but only in part.** The cut reached the assets at the cap, as the mechanism said, and saved four points against the slow estimate. The book still held 82% of capital through the crisis. A 63-day volatility read once a month sees the jump late.
- **In 2020 the shock was too fast.** The worst loss was a point shallower than with the slow estimate, but the return over the span was lower, because the cut book held less in the rebound. The mechanism named this cost.
- **The Sharpe ratio was lost while SPY was alone.** Until July 2002 SPY was the only one of the six that traded. There the rule is a volatility cut on one stock index, and it lowered the Sharpe ratio. With more than one asset, it was level with the slow estimate. That agrees with Cederburg, O'Doherty, Wang and Yan: scaling by past volatility moves the risk, and does not reliably raise the return per unit of risk.

The parent's write-up gives losses of 16.0% and 15.2% from 2020-02-15 to 2020-04-30, and the thesis above quotes them. The siblings' current records give the returns in this table. So those two figures are not returns over the span on today's records. They are nearer the worst loss inside it.

**After the source.** Moskowitz, Ooi and Pedersen's sample ends in 2009. The harness's split gives Sharpe ratios of +1.12 against the benchmark's +0.67 before 2010, and +0.82 against +0.66 after it, over 5,873 periods. So the edge in Sharpe ratio held after the source, and it was smaller. The mean excess over the benchmark after 2009 was −0.068% a period, so the edge in return did not hold. The book holds 64% of capital on average, and buy and hold holds all of it.

## What it did without

- **A rebalance inside the month.** The volatility of late 2008 and March 2020 rose within weeks. A monthly rule can't act on it before the next month starts.
- **A long sample for most of the assets.** SPY is the only asset until July 2002, and most of the shortfall in the Sharpe ratio comes from that span.
- **Leverage.** Crypto's venue margin caps the book's gross at 1, so its lower volatility can't be scaled back up to the parent's.

## Literature issues opened

None. Its sources are reviewed already in `docs/literature/`.

## Rerun with a spread in every month (2026-12-27, #1358)

Yahoo's daily bars of a currency pair have no high or low after 2010-08-03, so the harness can't estimate a spread from them. The registry's quoted spreads held only from 2024. So each fill of a pair from 2010-09 to 2023-12 paid no spread. The quoted spreads now hold from 2010-09-01 (`registry/README.md`, `spread`). Only a fill before that date still pays an estimate from the bars' ranges, so an older remark here on estimated spreads up to 2024 holds only up to 2010-08. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +7.13% | +7.12% |
| Sharpe ratio, net | +0.596 | +0.595 |
| Maximum drawdown | -19.8% | -19.8% |
| Costs, of capital | 44.1% | 44.2% |
| Deflated Sharpe ratio | 0.669 | 0.667 |

The verdict does not change.

## Rerun with a registered spread (2026-12-27, #4485)

This strategy holds `USO`, which had no registered spread. So each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2024-01-01 it now pays 9.13 bp. The figure for `USO` is a stand-in, and probably too high, because no readable page states its spread. Before that date the estimate stays (`registry/README.md`, `spread`). Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +7.12% | +7.15% |
| Sharpe ratio, net | +0.595 | +0.598 |
| Maximum drawdown | -19.8% | -19.8% |
| Costs, of capital | 44.2% | 38.0% |
| Deflated Sharpe ratio | 0.667 | 0.673 |

The verdict does not change.
