# Time-series momentum in commodity funds, long and short, in fixed risk slots

A revision of `time-series-momentum-etf` in the `time-series-momentum` family, drawn as `draw-1225183318` (commodities, monthly, revise). This thesis was written before any test.

## What failed in `time-series-momentum-etf`

It is rejected. Its net Sharpe ratio is +0.31 against buy and hold's +0.53, and its DSR is 0.112 over 38 trials. Its write-up and later trials of the family give these causes:

1. **It shorts assets that pay their holder.** It sells SPY and TLT after a bad year, though stocks and long bonds have a positive mean return. `time-series-momentum-long-trend` is the same rule without the shorts, and its Sharpe ratio is higher, +0.42.
2. **The held assets share the whole book.** From 1994 to 2002, SPY was the only asset, long or short, at a gross of 1.
3. **The signal is a price return against zero.** Moskowitz, Ooi and Pedersen use the return over bills.
4. **Its worst loss came after a turn.** The trends of 2008 reversed from early 2009.

The family has tested long and short trend in bonds, in currencies and in crypto. Its five trials in commodities alone are all long only. So no trial has tested the short side in the one market where a short has a cost of its own to collect.

## The claim

In commodity funds, trend earns more over bills when it is held on both sides than it earned in the family's mixed book, and the short positions earn a positive return of their own.

## The mechanism

A fund that holds commodity futures doesn't earn the change in the spot price. When the curve is in contango, it sells a cheap near contract and buys a dear later one at each roll. Bhardwaj, Gorton and Rouwenhorst (2015) find that spot prices rose 9.42% a year from 2005 to 2014, while the futures returned 5.09%. A fund's rolls are also known in advance, and traders ahead of them earned 3.71% a year on a calendar spread (`goldman-roll.md`). The holder of the fund pays both costs. A short seller of the fund collects them.

Contango comes with full stocks and weak demand, which is also when prices fall for long. So a fund with a bad year is probably one that pays a roll cost, and the cost goes on while the stocks last. That gives the short side a reason to earn that a short in SPY or TLT lacks. The loser is the investor who holds the fund as an inflation hedge and doesn't watch the curve.

GLD and SLV hold metal, not futures, so they have no roll cost. They stay in the book because the sources trade them, and because leaving them out now would be a choice made with knowledge of gold's rise.

## The sources

- Moskowitz, Ooi and Pedersen (2012), reviewed in `docs/literature/time-series-momentum.md`: the sign of the past 12 months' excess return, with each position scaled to its own volatility, in 24 commodities among 58 contracts. Its sample ends in 2009, and it was published in 2012. The backtest is split at the sample end.
- Huang, Li, Wang and Zhou (2020), reviewed in `docs/literature/time-series-momentum-is-it-there.md`: the short legs of the rule earn nothing significant across 55 assets. That is evidence against this thesis. The review asks that a trend test report its long and short legs apart, so this one does.
- Gorton and Rouwenhorst (2006) and its follow-up, reviewed in `docs/literature/commodity-futures-facts.md`: the gap between spot and futures returns.

**What was known before the test.** The family's long-only trials in these funds have Sharpe ratios from +0.14 to +0.26. `commodity-etf-mom-tom` held five of these six funds long and short for three days a month, and lost 7.4% a year. It paid for a full entry and exit each month, which this rule doesn't. `commodity-momentum` ranked four futures against each other, and lost heavily.

## What the dependency graph says

The thesis uses no graph edge. The latest build has no usable edge into `GLD` (`docs/tickers/GLD.md`, section 4, `data_through: 2026-12-10`). The other five funds have no report.

## The exact rule

At the start of each month, for each of GLD, SLV, USO, DBA, DBB and DBE:

- The signal is the total return over the last 252 weekday bars, with dividends reinvested, less the mean of the three-month bill rate (FRED `DTB3`) over its last 252 values, divided by 100.
- The position is long if the signal is above zero, and short if it is below.
- Its size is `0.15 / σ / 6`, where σ is the fund's annual volatility over the last 252 bars, capped at a sixth. Six is the number of funds, whether they are listed yet or not. The rest is in bills.

Parameters: `lookback: 252`, `vol_window: 252`, `percent: 100`, `zero: 0`, `target_vol: 0.15`, `one: 1`, `sixth: 0.1667`. The windows are the family's. The target of 15% is near the volatility of the calmest of the funds. So the book needs no leverage, and each fund carries about the same risk. Moskowitz, Ooi and Pedersen's 40% would put almost every fund at the cap, so oil and silver would carry most of the risk. No other value was tried. The benchmark is the default: buy and hold of the same six, and 1/N of them.

## The result expected, and what refutes it

Expected: a net Sharpe ratio above +0.31, a drawdown shallower than 29%, and a gain on the short positions taken together. A pass of the deflated Sharpe ratio is unlikely after 38 trials, so the likely verdict is rejected.

Refuted if the net Sharpe ratio is at or below +0.31, or if the short positions together lost money before costs.
