# G10 currency carry, out only while the dollar's volatility is high and rising

Draw `draw-1216101451`: a revise draw for a monthly strategy in the fx market. It revises `fx-carry-calm-dollar`, as a new trial in its family. This thesis was written before any test.

## In brief

- **Claim:** Carry loses while FX volatility rises, so step out of the carry book only while the dollar's volatility is high and still rising.
- **Rule:** Each month, hold the two highest-carry dollar pairs long and the two lowest short, else bills while the dollar index's 21-day volatility is above its 252-day median and above its value a month ago.
- **Result:** Sharpe +0.15 against the seven pairs' +0.13 from 2007 to 2026, with a drawdown of 23% against 14%; rejected.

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

## The result

The harness says **rejected**. Run on 2007-02-02 to 2026-12-15, 5,173 daily periods, with each pair's carry, quoted spread and IBKR's FX commission.

| Metric | Strategy, net | Buy and hold |
| --- | --- | --- |
| A year | +2.3% | +2.1% |
| Volatility | 5.8% | 4.1% |
| Sharpe ratio | +0.15 | +0.13 |
| Max drawdown | -23.7% | -13.9% |

- The deflated Sharpe ratio is 0.73, against the level 0.95, over the family's 2 trials. The FF5 and momentum alpha is not significant. The in-market periods don't pass the pool test: the null's p-value is 0.12 against 0.05.
- The book was in the market 69% of the days, against the level gate's 52%, near the two thirds that the thesis expected.
- **Against `fx-carry-calm-dollar`,** rerun on the same span with this revision in its family: Sharpe +0.18, +2.3% a year, drawdown -20.4%. The revision's Sharpe ratio is 0.03 lower, with more volatility and a deeper drawdown.
- **2008 and 2009.** The revision lost 6.9% in 2008, against the level gate's 4.7% and the ungated book's 18.2%. It made 7.7% in 2009, against the level gate's 3.0%, and 11.6% in 2010, against 7.8%. So the part of the thesis about the crash and the recovery held.
- **The months it adds back cost it after 2010.** The revision holds the book in every month that the level gate does, and also in the months when volatility is above its median but lower than a month before. So the gap between the two books comes from those added months. It lost 4.4% in 2015, where the level gate made 1.1%, lost 1.0% in 2020 against +2.8%, and made 2.9% in 2025 against +9.4%.
- **After the source**, whose sample ends in August 2009: before the split, 666 periods have a Sharpe ratio of -0.06, against the benchmark's +0.33. After it, 4,507 periods have +0.51, against the benchmark's +0.63, with a mean excess just above 0. The level gate had +0.62 after the split. So after the paper's sample the revision did worse than both the level gate and the seven pairs bought and held.
- Costs are 4.4% of capital over the run, against the level gate's 2.9%, from 47 spells in the market against 28.

**The thesis is refuted.** Its net Sharpe ratio, +0.15, is below the level gate's +0.18, which was the test it set. Its 2009 return is above the level gate's, as it expected, so stepping back in once volatility falls did earn the recovery after 2008. But it also held carry in high-volatility months after 2009 when carry kept losing, and those months cost more than the recovery earned. On this sample, a fall in the dollar's volatility from a high level is not a sign that carry is safe again.

## What it had to do without

- **Global FX volatility.** As in `fx-carry-calm-dollar`, the rule reads the volatility of one dollar index, not the average absolute return across currencies that the paper uses.
- **Innovations.** The paper prices AR(1) residuals fitted on the full sample. The rule reads the change in the 21-day volatility over 21 values, a crude stand-in for an unexpected rise that no rule can fit without looking ahead.
- **Seven pairs.** One pair is a quarter of the book.

The `wanted` dataset of `fx-carry-calm-dollar`, the H.10 daily spot rates, would serve this unit too.

## Literature

The source has a page, `docs/literature/carry-fx-volatility.md`, so no literature issue was opened.

## Rerun with a spread in every month (2026-12-27, #1358)

Yahoo's daily bars of a currency pair have no high or low after 2010-08-03, so the harness can't estimate a spread from them. The registry's quoted spreads held only from 2024. So each fill of a pair from 2010-09 to 2023-12 paid no spread. The quoted spreads now hold from 2010-09-01 (`registry/README.md`, `spread`). Only a fill before that date still pays an estimate from the bars' ranges, so an older remark here on estimated spreads up to 2024 holds only up to 2010-08. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +2.30% | +2.27% |
| Sharpe ratio, net | +0.149 | +0.144 |
| Maximum drawdown | -23.7% | -23.8% |
| Costs, of capital | 4.4% | 5.0% |
| Deflated Sharpe ratio | 0.730 | 0.722 |

The verdict does not change.
