# Time-series momentum in fixed slots, with a cut when an asset's volatility jumps

A revision of `time-series-momentum-long-capped-risk-jump` in the `time-series-momentum` family, drawn as `draw-1226223633` (crypto, monthly, revise). This thesis was written before any test.

## In brief

- **Claim:** Cutting a fixed trend slot when its asset's volatility jumps makes the worst loss shallower, at no cost to the Sharpe ratio.
- **Rule:** Each month, hold each of five assets whose 252-day total return beats bills at 0.40 / σ / 5, capped at a fifth, times its 252-day over 63-day volatility, clipped at 1, else bills.
- **Result:** Sharpe +0.73 against buy and hold's +0.57 from 1994 to 2026, with a drawdown of 15% against 79%; rejected.

## What failed in `time-series-momentum-long-capped-risk-jump`

It is rejected. Its drawdown passed its own test, at −19.8%, but its Sharpe ratio of +0.596 was below the +0.61 that its thesis named. Its write-up gives two causes that a monthly rule can address:

1. **The Sharpe ratio was lost while SPY was alone.** Until July 2002, SPY was the only one of the six assets that traded, and it held up to a third of the book. A cut there only times one stock index, and it lowered the Sharpe ratio.
2. **The book was still 82% invested in the crisis of 2008.** Each asset could hold a third, so the cut started from a full book.

It also kept the family's hurdle of a zero price return. `time-series-momentum-long-slots-excess` was tested in parallel with it, and changed that. It fills fixed slots of a fifth, only with assets whose total return beat bills. Its Sharpe ratio is +0.75, the highest in the family. It is rejected too, and its write-up says what it did not fix: its worst loss is still that of 2008, −18.2%, when the assets that had trended up fell together.

So each trial left open what the other one treats. This revision puts the volatility cut on the fixed slots. It differs from `time-series-momentum-long-slots-excess` by the cut alone, so the pair measures what the cut is worth.

## The claim

In a long-only trend book of fixed slots, cutting a slot in proportion to the rise of its asset's 63-day volatility over its 252-day volatility makes the worst loss shallower than −18.2%, at a net Sharpe ratio no lower than +0.75.

## The mechanism

Volatility clusters, so an asset that has just become more volatile than its own past year is likely to stay so next month. Its expected return does not rise in step (Moreira and Muir). So a unit of risk earns less in those months, and the slot should hold less.

A slot of a fifth changes where the cut acts:

- **Quiet assets sit at the cap.** The risk target asks for `0.40 / σ / 5`, which is over a fifth whenever σ is below 40%. So SPY, TLT and GLD are nearly always at the cap, and their shares don't react to volatility at all. The cut is their only reaction to risk.
- **Bitcoin and oil are below it.** Bitcoin's volatility is mostly above 40%, so its slow risk target already moves its share. The cut makes it react within a quarter in place of a year.
- **One asset can't fill the book.** While SPY is alone it holds at most a fifth, so a badly timed cut costs less.

Nobody pays the rule for the cut. The trend part earns from investors who react slowly to news. The rule loses to a holder who stays in full when a shock reverses at once, as in April 2020, because the 63-day volatility stays high for a quarter.

There are two reasons to doubt it. Cederburg, O'Doherty, Wang and Yan find that scaling by past volatility helped about as many of 103 equity strategies as it hurt, though it helped momentum in 9 of 9. And the cut reads volatility in both directions. Bitcoin's volatility also jumps when it rallies, so the cut can sell a trend that is working.

## The sources

- Moskowitz, Ooi and Pedersen (2012), reviewed in `docs/literature/time-series-momentum.md`: the signal is the past 12 months' excess return, and each position has a risk target of 40% a year over all N assets. Its sample ends in 2009, and it was published in 2012. The backtest is split at the sample end.
- Moreira and Muir (2017), reviewed in `docs/literature/volatility-managed-portfolios.md`: less risk after volatile months. Their factor is an inverse variance, and it can lever up. This one is a ratio of volatilities, and it cannot.
- Cederburg, O'Doherty, Wang and Yan (2020), reviewed in `docs/literature/volatility-managed-portfolios-reply.md`: the doubt above, and the exception for momentum.

**Hindsight.** Both parts were chosen after their results were known: the slots because they gave the family's highest Sharpe ratio, and the cut because it made the loss of 2008 shallower. So the level of the Sharpe ratio is in sample, and so is the drawdown test. Only the gap to `time-series-momentum-long-slots-excess` is new. BTC-USD is in the universe because it rose. The deflated Sharpe ratio counts the family's trials, but it does not remove these choices.

## What the dependency graph says

The thesis uses no graph edge. The latest build has no usable edge into `TLT` (`docs/tickers/TLT.md`, `data_through: 2026-12-16`) or `GLD` (`docs/tickers/GLD.md`, `data_through: 2026-12-10`). There is no report for SPY, USO or BTC-USD. The rule reads only each asset's own past prices and the bill rate.

## The exact rule

At the start of each month, for each of SPY, TLT, GLD, USO and BTC-USD:

- The signal is the total return over the last 252 weekday bars, with dividends reinvested, less the mean of the three-month bill rate (FRED `DTB3`) over its last 252 values, divided by 100. An asset with a signal at or below zero is out, and its slot is in bills.
- An asset with a signal above zero holds `0.40 / σ252 / 5`, capped at a fifth, where σ252 is its annual volatility over the last 252 bars. This is `time-series-momentum-long-slots-excess`.
- Then the share is multiplied by σ252 / σ63, clipped at 1, where σ63 is the asset's volatility over its last 63 weekday bars. This is the cut of `time-series-momentum-long-capped-risk-jump`. The cut part is in bills.

Parameters: `lookback: 252`, `vol_window: 252`, `long: 252`, `short: 63`, `percent: 100`, `zero: 0`, `target_vol: 0.40`, `one: 1`, `fifth: 0.2`. Each value is one that the two trials used, and no other value was tried. `family: time-series-momentum`. The benchmark is the default: buy and hold of the same five, and 1/N of them.

## The result expected, and what refutes it

Expected: a drawdown of 14% to 17%, a net Sharpe ratio of +0.73 to +0.78, and a mean gross exposure near 40% against 43%. The likely verdict is rejected. The family has 38 trials before this one, and the excess check fails for the parent with a one-sided p of 0.50.

Refuted if the drawdown is −18.2% or deeper, or the net Sharpe ratio is below +0.75. If only the second applies, the cut buys a shallower loss by holding less, which more bills would also do.

## The result

The test: `uv run python scripts/backtest.py time-series-momentum-long-slots-excess-jump`, on Yahoo's prices (Coinbase Exchange's for BTC-USD) from 1994-02-02 to 2026-12-25 (9,579 periods), with idle cash at the three-month bill rate. The spec was run once, as the thesis states it. The family now counts 40 trials: 39 came before this one, not the 38 that the thesis says. Every other member was rerun to count them. No member's verdict changed, and no member's returns did.

**Verdict label: rejected.** Two gating checks fail:

- **Deflated Sharpe ratio:** 0.887 against the level 0.95, over the family's 40 trials.
- **Excess after costs and tax:** the monthly Sharpe ratio over the bills is below buy and hold's by 0.0041, with a one-sided p of 0.54, where the check needs at most 0.10. The mean excess over buy and hold is −0.000514 a period.

StepM rejects a zero alpha at a family-wise error of 10%.

The figures in this table are net of costs and before UK tax. The siblings' figures come from their own records, which end a day earlier.

| Metric | This trial, net | `time-series-momentum-long-slots-excess`, net | `time-series-momentum-long-capped-risk-jump`, net | Buy and hold (each at its listing, an equal share, #1422) | 1/N |
| --- | --- | --- | --- | --- | --- |
| A year | +7.4% | +7.9% | +7.1% | +16.9% | +10.2% |
| Volatility | 6.7% | 7.3% | 7.9% | 35.6% | |
| Sharpe ratio | +0.730 | +0.747 | +0.596 | +0.57 | +0.55 |
| Max drawdown | −14.8% | −18.2% | −19.8% | −79.2% | −46.7% |
| Mean gross exposure | 40.2% | 43.1% | 64.3% | | |
| Costs, of capital | 41.5% | 45.2% | 44.1% | | |

Time in market was 90.5%. In the Carhart model the alpha was 3.2% a year, with a standard error of 1.1%, a market loading of 0.13 and a momentum loading of 0.10.

**The thesis did not hold.** It named a drawdown of −18.2% or deeper, or a net Sharpe ratio below +0.75, as refutations. The drawdown passed, at −14.8%. The Sharpe ratio was +0.73, so the second refutation applies. The gap to `time-series-momentum-long-slots-excess` is small. On monthly returns over the bills to 2026-12-18 it is −0.013, with a standard error of 0.024 from a block bootstrap. So the test finds no gain in Sharpe ratio from the cut, and can't show a loss either. The thesis set the line, and the unit is below it.

**Is it only a smaller book?** The thesis said that a shallower loss at a lower Sharpe ratio is what more bills would also give. The book is 7% smaller than its sibling's on average. A constant cut of that size would bring the sibling's −18.2% to about −17%. The rule reached −14.8%. So about two points of the 3.4 came from when it cut, not from how much. That rests on one crisis, which was known when the cut was chosen.

**What the cut did.** Each line comes from the records' daily series, up to 2026-12-18. The Sharpe ratios are over the bills.

| Span | This trial | `time-series-momentum-long-slots-excess` | `time-series-momentum-long-capped-risk-jump` |
| --- | --- | --- | --- |
| Return, 2008-07-14 to 2008-11-13 | −14.5% | −18.0% | −19.5% |
| Mean gross exposure in that span | 49% | 55% | 83% |
| Return, 2020-02-15 to 2020-04-30 | −4.1% | −3.4% | −4.2% |
| Worst loss inside that span | −13.1% | −13.7% | −15.6% |
| Return, 2020-05-01 to 2020-12-31 | +21.3% | +22.8% | +17.2% |
| Sharpe ratio, 1994 to July 2002 | +0.49 | +0.56 | +0.45 |
| Sharpe ratio, August 2002 to 2026 | +0.80 | +0.81 | +0.63 |
| Sharpe ratio, 2005 to 2014 | +0.51 | +0.48 | +0.42 |
| Sharpe ratio, 2015 to 2026 | +1.00 | +1.03 | +0.79 |

- **The Sharpe ratio was lost while SPY was alone, again.** Until July 2002 the cut took 0.07 from it. After that the two books are level. The smaller slot did not remove the cost of timing one stock index, as cause 1 hoped. It only made it matter less to capital.
- **In 2008 it worked.** It cut slots that sat at their cap, which nothing else in the rule does.
- **In 2020 the shock was too fast.** The worst loss was half a point shallower, and the book then held less in the rebound. The mechanism named this cost.
- **Almost all the gain over `time-series-momentum-long-capped-risk-jump` came from the slots and the hurdle,** not from the cut, because `time-series-momentum-long-slots-excess` has it too.

The same cut has now been tried on two books of the family, with the same outcome: a shallower loss in 2008, and a Sharpe ratio no higher. That agrees with Cederburg, O'Doherty, Wang and Yan's result for most strategies, and not with their exception for momentum. Their momentum strategies are long-short books of stocks, so this is not a test of that exception.

**After the source.** Moskowitz, Ooi and Pedersen's sample ends in 2009. The harness's split gives raw Sharpe ratios, not over the bills: +1.53 against the benchmark's +0.66 before 2010, and +1.01 against +0.70 after it, over 5,571 periods. So the edge in Sharpe ratio held after the source, and it was smaller. The mean excess over the benchmark after 2009 was −0.075% a period, so the edge in return did not hold. The book holds 40% of capital on average, and buy and hold holds all of it, with bitcoin in it.

## What it did without

- **A rebalance inside the month.** The shocks of late 2008 and March 2020 grew within weeks, and a monthly rule reads them late.
- **A long sample for most of the assets.** SPY is the only asset until July 2002, so the book is at most a fifth invested for eight years. The spec's `wanted` names bond indices that would add a second asset.
- **A cut that tells a rally from a fall.** The factor reads volatility in both directions. This test doesn't separate the cuts in rising markets from those in falling ones.
- **A universe chosen without hindsight.** BTC-USD is here because it rose.

## Literature issues opened

None. Its sources are reviewed already in `docs/literature/`.

## Rerun with a registered spread (2026-12-27, #4485)

This strategy holds `USO`, which had no registered spread. So each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2024-01-01 it now pays 9.13 bp. The figure for `USO` is a stand-in, and probably too high, because no readable page states its spread. Before that date the estimate stays (`registry/README.md`, `spread`). Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +7.42% | +7.44% |
| Sharpe ratio, net | +0.730 | +0.733 |
| Maximum drawdown | -14.8% | -14.8% |
| Costs, of capital | 41.5% | 34.9% |
| Deflated Sharpe ratio | 0.886 | 0.889 |

The verdict does not change.
