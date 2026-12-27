# Time-series momentum, long only, in fixed slots, on total return over bills

A revision of `time-series-momentum-long-only` in the `time-series-momentum` family, drawn as `draw-1225004634` (equities, monthly, revise). This thesis was written before any test.

## In brief

- **Claim:** A long-only trend book earns a higher Sharpe ratio when each fixed slot is filled only by an asset whose total return beat bills.
- **Rule:** Each month, hold each of SPY, TLT, GLD, USO and BTC-USD whose 252-day total return beats bills at 0.40 / σ / 5, capped at a fifth, else bills.
- **Result:** Sharpe +0.75 against buy and hold's +0.57 from 1994 to 2026, with a drawdown of 18% against 79%; rejected.

## What failed in `time-series-momentum-long-only`

It is rejected. Its net Sharpe ratio is +0.42 since BTC-USD's prices moved to Coinbase Exchange, and its worst loss is −47.8%. It fails the deflated Sharpe ratio, StepM and the excess over its benchmark. Its write-up and later trials of the family give the causes:

1. **It has no trend filter (#1870).** It held all six assets each month. `time-series-momentum-long-trend` added the filter, and the Sharpe ratio rose by less than 0.01.
2. **The held assets share the whole book.** From 2000 to 2002, SPY was the only one of the six that traded, so it was the whole book. `time-series-momentum-long-capped-risk-sixth` gave each asset a slot of at most a sixth. Its drawdown was −18.6% and its Sharpe ratio +0.64, the highest in this branch, but it is rejected too.
3. **The filter compares a price return with zero.** No trial of this mixed universe has changed that. An asset that is out leaves its slot in bills, so the hurdle is the bill rate, not zero. The price return also leaves out the coupons of TLT and the dividends of SPY.
4. **One slot belongs to a currency pair.** The family's three long-only tests in the major pairs have Sharpe ratios of −0.09, −0.10 and −0.22.

This revision keeps the fixed slots that fixed cause 2, and changes causes 3 and 4.

## The claim

A long-only trend book in fixed slots earns a higher Sharpe ratio when each slot is filled only by an asset whose 12-month total return beat bills, and when no slot goes to an asset with no risk premium.

## The mechanism

The Sharpe ratio here is over the bills. A slot adds to it only when its asset is expected to earn more than bills. With a hurdle of zero, the book holds an asset that rose 2% in a year when bills paid 5%. That asset has trailed the slot's alternative, so by the trend rule's own logic it should be out. The gap between the two hurdles is largest when bills pay most: 1994 to 2000, 2006 and 2007, and 2023 to 2026. For TLT, the price return errs the other way. It leaves out a coupon of 3% to 5% a year, so the old filter left the fund in years when its holders earned more than bills.

Huang, Li, Wang and Zhou (2020) find that the long legs earn the profit of time-series momentum, and that it comes mostly from differences in mean returns. So a long-only book needs assets whose mean return over bills is positive. Stocks, long bonds, gold, oil futures and bitcoin each pay their holder for a risk, or may do so. A euro-dollar position has a buyer and a seller with the same claim to a premium, so its long side has none by default.

The other side is a holder who keeps an asset through a long fall, and a seller who sells late. The book loses to them when a trend turns fast, because a 12-month return is slow.

## The sources

- Moskowitz, Ooi and Pedersen (2012), reviewed in `docs/literature/time-series-momentum.md`: the signal is the past 12 months' excess return, and each position has a risk target of 40% a year over all N assets. Its sample ends in 2009, and it was published in 2012. The backtest is split at the sample end.
- Huang, Li, Wang and Zhou (2020), reviewed in `docs/literature/time-series-momentum-is-it-there.md`: the long legs earn the profit.
- `time-series-momentum-equity-excess` used the same signal in five equity funds. Its Sharpe ratio, +0.466, was not above its parent's +0.472. That trial also narrowed the universe to stocks, so it can't say what the signal does in a mixed book.

**Hindsight.** The choice to drop EURUSD rests on the argument above, but the family's failed currency trials were known when it was made. The five other assets are the family's own, and they were chosen by earlier trials with knowledge of their past. BTC-USD in particular is in the universe because it rose. The deflated Sharpe ratio counts the family's trials, but it doesn't remove this choice.

## What the dependency graph says

The thesis uses no graph edge. The latest build has no usable edge into `TLT` (`docs/tickers/TLT.md`, section 4, `data_through: 2026-12-16`) or `GLD` (`docs/tickers/GLD.md`, `data_through: 2026-12-10`). There is no report for SPY, USO or BTC-USD. The rule reads only each asset's own past return and the bill rate.

## The exact rule

At the start of each month, for each of SPY, TLT, GLD, USO and BTC-USD:

- The signal is the total return over the last 252 weekday bars, with dividends reinvested, less the mean of the three-month bill rate (FRED `DTB3`) over its last 252 values, divided by 100.
- An asset with a signal at or below zero is out, and its slot is in bills.
- An asset with a signal above zero holds `0.40 / σ / 5`, where σ is its annual volatility over the last 252 bars, capped at a fifth. Five is the number of assets, whether they trend or not.
- There is no leverage: five slots of at most a fifth can't pass a gross of 1.

Parameters: `lookback: 252`, `vol_window: 252`, `percent: 100`, `zero: 0`, `target_vol: 0.40`, `one: 1`, `fifth: 0.2`. The risk target and the cap at 1/N are those of `time-series-momentum-long-capped-risk-sixth`, with five assets in place of six. No other value was tried. The benchmark is the default: buy and hold of the same five, and 1/N of them. `family: time-series-momentum`.

## The result expected, and what refutes it

Expected: a net Sharpe ratio above +0.64, a drawdown far shallower than −47.8%, and a time in market below `time-series-momentum-long-capped-risk-sixth`'s 91.5%. A pass of the deflated Sharpe ratio is unlikely after more than 35 trials, so the likely verdict is rejected.

Refuted if the net Sharpe ratio is at or below +0.64, or the drawdown is deeper than −25%. The slot grows from a sixth to a fifth, so a loss somewhat deeper than −18.6% is not a refutation.

## The result

The test: `uv run python scripts/backtest.py time-series-momentum-long-slots-excess`, on Yahoo's prices (Coinbase Exchange's for BTC-USD) from 1994-02-02 to 2026-12-24 (9,578 periods), with idle cash at the three-month bill rate. The spec was run once, as the thesis states it. The family now counts 37 trials, and every other member was rerun to count them. No member's verdict changed.

**Verdict label: rejected.** Two gating checks fail:

- **Deflated Sharpe ratio:** 0.920 against the level 0.95, over the family's 37 trials.
- **Excess after costs and tax:** the monthly Sharpe ratio over the bills beats buy and hold's by only 0.0006, with a one-sided p of 0.50, where the check needs at most 0.10. The mean excess over buy and hold is −0.000509 a period.

StepM rejects a zero alpha at a family-wise error of 10%, which it does not do for `time-series-momentum-long-only` or `time-series-momentum-long-capped-risk-sixth`.

The figures in this table are net of costs and before UK tax. The two siblings' figures come from their own records, whose spans end some days earlier.

| Metric | This trial, net | `time-series-momentum-long-capped-risk-sixth`, net | `time-series-momentum-long-only`, net | Buy and hold (each at its listing, an equal share, #1422) | 1/N |
| --- | --- | --- | --- | --- | --- |
| A year | +7.9% | +6.5% | +7.2% | +16.8% | +10.2% |
| Volatility | 7.3% | 6.3% | 12.5% | 35.6% | |
| Sharpe ratio | +0.75 | +0.64 | +0.43 | +0.57 | +0.55 |
| Max drawdown | −18.2% | −18.6% | −47.8% | −79.2% | −46.7% |

Time in market was 90.5%, and the mean gross exposure was 43.1%. Costs came to 45.2% of capital over the 33 years and took 3% of the Sharpe ratio before costs. In the Carhart model the alpha was 3.5% a year, with a standard error of 1.2%, a market loading of 0.15 and a momentum loading of 0.11.

**The thesis held, but the unit is rejected.** The thesis named a net Sharpe ratio at or below +0.64, or a drawdown deeper than −25%, as refutations. The Sharpe ratio was +0.75 and the drawdown −18.2%, so neither applies. The time in market fell below 91.5%, as expected, but only by one point. The gain over `time-series-momentum-long-capped-risk-sixth` has not been tested for significance, and it is small beside the sampling error of a Sharpe ratio over 33 years, which is about 0.17.

**Where the gain came from.** Each line gives the Sharpe ratio over the bills from the records' daily series, up to 2026-12-18:

| Span | This trial | `time-series-momentum-long-capped-risk-sixth` | `time-series-momentum-long-only` |
| --- | --- | --- | --- |
| 1994 to 2004 | +0.66 | +0.58 | +0.39 |
| 2005 to 2014 | +0.48 | +0.28 | +0.39 |
| 2015 to 2026 | +1.03 | +0.97 | +0.63 |

The gain was largest from 2005 to 2014, and smallest after 2015. The two changes, the hurdle and the universe, were made in one trial, so this test can't say how much each one gave. From 2023 to 2026, when bills paid most, the Sharpe ratio was +1.10 against +0.97.

**What did not change.** The worst loss is still the one from 2008-07-14 to 2008-11-13, −18.2% against −18.6%. So EURUSD's slot was not its main cause. In 2008 the assets that had trended up all fell together, and a 12-month return is too slow to leave in time. The fixed slot did fix the fall of 2000 to 2002: the book made +5.0% while `time-series-momentum-long-only` lost 47.5%.

**After the source.** Moskowitz, Ooi and Pedersen's sample ends in 2009. The harness's split gives raw Sharpe ratios, not over the bills: +1.40 against the benchmark's +0.66 before 2010, and +1.03 against +0.70 after it, over 5,570 periods. So the edge in Sharpe ratio held after the source, and it was smaller. The mean excess over the benchmark after 2009 was −0.073% a period, so the edge in return did not hold. The book holds 43% of capital on average, and buy and hold holds all of it, with bitcoin in it.

## What it did without

- **A test of each change alone.** A trial with the hurdle over bills and the six assets, or the old hurdle and the five, would split the gain. Each is one more trial in a family that already fails on its trial count.
- **A long sample for most of the assets.** SPY is the only asset until July 2002, so the book is at most 20% invested for eight years. TLT, GLD, USO and BTC-USD enter later.
- **A universe chosen without hindsight.** The thesis says why BTC-USD and the missing EURUSD are choices made with knowledge of the past.

## Literature issues opened

None. Its sources are reviewed already in `docs/literature/`.

## Rerun with a registered spread (2026-12-27, #4485)

This strategy holds `USO`, which had no registered spread. So each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2024-01-01 it now pays 9.13 bp. The figure for `USO` is a stand-in, and probably too high, because no readable page states its spread. Before that date the estimate stays (`registry/README.md`, `spread`). Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +7.91% | +7.94% |
| Sharpe ratio, net | +0.747 | +0.750 |
| Maximum drawdown | -18.2% | -18.2% |
| Costs, of capital | 45.2% | 37.7% |
| Deflated Sharpe ratio | 0.901 | 0.904 |

The verdict does not change.
