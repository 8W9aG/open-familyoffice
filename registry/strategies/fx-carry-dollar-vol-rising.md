# G10 currency carry, out only while the dollar's volatility is high and rising

Draw `draw-1216101451`: a revise draw for a monthly strategy in the fx market. It revises `fx-carry-calm-dollar`, as a new trial in its family. This thesis was written before any test.

## The claim

Carry loses when FX volatility *rises*, not while it is merely high. So hold the carry book except while the broad dollar index's volatility is both above its median of the last year and above its own value a month ago. This gated book has a higher net Sharpe ratio than `fx-carry-calm-dollar`, which stepped out whenever volatility was above its median, over the same span.

## What failed in the unit that it revises

`fx-carry-calm-dollar` held the two highest-carry dollar pairs long and the two lowest short only while the 21-day volatility of DTWEXBGS was below its 252-day median. It was rejected: Sharpe +0.17 against the seven pairs' +0.14 from 2007 to 2026, DSR 0.78. Its write-up found that the gate cut the 2008 crash (-4.7% against the ungated book's -18.2%), but that it also missed most of the 2009 recovery (+3.0% against +16.4%). Volatility stays above its year's median for months after a crash, while it falls, and that is when carry recovers. The level gate can't tell a rise from a fall.

## The mechanism

Menkhoff, Sarno, Schmeling and Schrimpf (2012) price *innovations* in global FX volatility: high-rate currencies lose in the months when volatility rises unexpectedly, as leveraged carry traders cut their positions. When volatility is high but falls, the unwinding is done, the funding currencies (JPY, CHF) stop gaining, and the high-rate currencies recover with a larger premium, because few traders still hold the trade. So a gate that steps out only while volatility is high and still rising should keep most of the crash protection of the level gate and earn the recovery. Who loses: the carry traders who are forced to unwind in the rising months, and the ones who stay out after the peak.

## The sources

- Menkhoff, Sarno, Schmeling and Schrimpf (2012), "Carry trades and global foreign exchange volatility", *Journal of Finance* 67(2), pp. 681–718 (`docs/literature/carry-fx-volatility.md`). Sample end: August 2009. Published: April 2012.
- `fx-carry-calm-dollar`: the level gate, rejected, with the loss of the 2009 recovery that this revision addresses.
- `g10-fx-carry-high-vix`: held carry only while the VIX was high. Rejected, with its main loss in 2008. So a gate on the level alone failed from both sides.

## What the dependency graph says

No ticker report covers the seven pairs or DTWEXBGS, and the draw gives no suggested edges. The thesis uses no edge of the graph.

## The exact rule

- Tickers: AUDUSD, EURUSD, GBPUSD, NZDUSD, USDCAD, USDCHF, USDJPY, each with its quoted spread, its two short rates and IBKR's FX commission, as in `fx-carry-calm-dollar`.
- Horizon: monthly, on daily bars.
- Score: `carry`.
- Gate: `volatility(v, short) < median(volatility(v, short), long) or volatility(v, short) < lag(volatility(v, short), short)`, where `v` is `series(fred.DTWEXBGS)`, `short: 21` and `long: 252`. So the book is out only while the 21-day volatility is at or above its 252-day median and at or above its value 21 values earlier.
- Sizing: `side: long_short`, `top: 2`, equal weights.
- Family: `fx-carry-calm-dollar`. Source: the same paper, sample end 2009-08-31.

## The result expected, and what refutes it

Expected: the book is in the market more often than the level gate's 52% of days, about two thirds. Its 2008 loss is larger than the level gate's 4.7% but well below the ungated book's 18.2%, and its 2009 return is well above the level gate's 3.0%. Its net Sharpe ratio is above +0.17.

Refuted if the net Sharpe ratio is at or below `fx-carry-calm-dollar`'s +0.17, or if its 2009 return is not above the level gate's.
