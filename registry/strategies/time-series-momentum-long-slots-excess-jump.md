# Time-series momentum in fixed slots, with a cut when an asset's volatility jumps

A revision of `time-series-momentum-long-capped-risk-jump` in the `time-series-momentum` family, drawn as `draw-1226223633` (crypto, monthly, revise). This thesis was written before any test.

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
