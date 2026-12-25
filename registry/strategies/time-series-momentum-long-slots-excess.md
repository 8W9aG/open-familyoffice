# Time-series momentum, long only, in fixed slots, on total return over bills

A revision of `time-series-momentum-long-only` in the `time-series-momentum` family, drawn as `draw-1225004634` (equities, monthly, revise). This thesis was written before any test.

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
