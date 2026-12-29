# Gold, or a basket of the dollar when gold falls and the dollar rises

Draw `draw-1215190933`: a revise draw for a weekly strategy in the currency market, revising `gold-dollar-trend-long-dollar`. This thesis is committed before any test.

## In brief

- **Claim:** When the dollar rises and gold falls, a short basket of the dollar index's currencies earns more per unit of risk than the euro alone.
- **Rule:** Each week, hold GLD, but short five dollar-index currencies equally when the index is at or above its 126-day mean and GLD is at or below its own.
- **Result:** Sharpe +0.55 against GLD's +0.53 from 2005 to 2026, with a drawdown of 47% against 46%; candidate.

## What failed in `gold-dollar-trend-long-dollar`

`gold-dollar-trend-long-dollar` holds `GLD` each week, unless the ICE US Dollar Index is at or above its 126-bar mean and `GLD` is at or below its own. Then it is 100% short `EURUSD`. Its record (2005 to 2026) is a candidate with a DSR of 0.957. Its Sharpe ratio is +0.48 against +0.52 for `GLD`, and its mean excess over `GLD` is −0.000072 a period. Its write-up found these faults:

- **The dollar leg only matched the gold that it replaced.** In the 292 weeks of the dollar regime, short `EURUSD` with bills beat `GLD` by +0.7 bps a week before costs (t = 0.03). The short euro position gained +10.3 bps a week, with a t-statistic of 1.21.
- **The signal and the position differ.** The rule reads the whole dollar index, but holds only the euro. The euro is 57.6% of the index. So in a week when the dollar rises against the yen, the pound or the Canadian dollar but not against the euro, the rule pays for a signal that it doesn't hold. The write-up names this under "What it did without", and its `wanted` entry asks for the index's futures for the same reason.
- **One currency has its own risk.** A single pair carries the news of one central bank. That adds variance that the dollar's trend doesn't pay for.
- **The costs doubled,** from 33% to 77% of capital summed, because each switch closes one position and opens another.

This revision changes only what the dollar leg holds: a basket of the index's currencies in place of the euro alone. The regime, the window and the gold leg don't change.

## The claim

In the weeks when the dollar index trends up and gold trends down, a short position in an equal-weighted basket of the five largest currencies of the dollar index earns more per unit of risk than the short euro position alone. So the whole strategy has a higher Sharpe ratio than `gold-dollar-trend-long-dollar` and than `GLD` bought and held.

## The mechanism

- **The position matches the signal more closely.** The rule reads the dollar index (`DX-Y.NYB`). Its six currencies are the euro (57.6%), the yen (13.6%), the pound (11.9%), the Canadian dollar (9.1%), the Swedish krona (4.2%) and the Swiss franc (3.6%). The basket holds five of them, all but the krona, which has no registered pair. A rise of the index is a rise of the dollar against these currencies, so the basket earns it more directly than the euro alone does.
- **Diversification lowers the leg's variance.** The five pairs against the dollar are positively correlated, but not perfectly. The common part is the dollar's own trend, which the rule is meant to earn. The rest is noise from each currency's own news. An equal-weighted basket keeps the common part and averages away some of the rest. If the mean of the leg stays near that of the euro leg, its Sharpe ratio rises.
- **Who loses:** as in the parent, holders of these currencies and hedgers, who adjust late to a US tightening cycle. The short position also earns the US short rate less each foreign short rate. That carry is positive against the yen and the Swiss franc for most of the sample, and mostly small against the euro, the pound and the Canadian dollar.

**The evidence against it in this registry.** Trend rules on the currency majors mostly fail here: `fx-majors-tsmom`, `fx-majors-tsmom-confirmed` and `g10-fx-momentum-3m` are rejected, with Sharpe ratios below 0. The parent's dollar leg had the right sign but a weak mean. A basket can lower the leg's variance, but it can't make its mean larger. The yen and the Swiss franc are havens. They often rise against the dollar in a crisis, so the basket can lose in the weeks when a crisis starts in the dollar regime, as in late 2008. The gold leg, which holds about three quarters of the time, doesn't change, so the whole strategy can move only a little. The prior is weak.

**Hindsight.** The parent's write-up showed that the dollar regime was weak for gold and mixed for the euro, in each span. The dollar's broad rises of 2014 and 2015 and of 2022 are public knowledge. This is the family's fifth trial (after `gold-dollar-trend`, `gold-dollar-trend-dxy`, `gold-dollar-trend-long-dollar` and `gold-dollar-trend-12m`), and the DSR counts all five.

## The sources

- Moskowitz, T. J., Ooi, Y. H. and Pedersen, L. H. (2012). Time series momentum. *Journal of Financial Economics* 104(2), 228–250. Reviewed in `docs/literature/time-series-momentum.md`. It finds trends in currencies and commodities. Its sample ends in 2009, and it was published in 2012. It is the main source, as in the parent, because both legs are trend positions.
- `docs/literature/time-series-momentum-is-it-there.md` reviews the paper that disputes this evidence.
- Capie, Mills and Wood (2005), #1126, and Reboredo (2013), #1127, for the link between gold and the dollar, as in the parent.
- The weights of the dollar index are ICE's published weights, which have been the same since the euro started in 1999.

No source tests this exact rule.

## What the dependency graph says

`GLD` and `CADUSD` have reports in `docs/tickers/`. The other pairs have none. Section 4 of each report says that the latest build has no usable edge into `GLD` or into `CADUSD`. The rule rests on no edge from the dependency graph. It reads the dollar index and the trend of `GLD`, as each earlier member of the family does. It uses no edge, and sets no `edges`.

## The exact rule

- **Tickers:** `GLD`, `EURUSD`, `GBPUSD`, `JPYUSD`, `CHFUSD` and `CADUSD`, from Yahoo Finance. Each pair gives the foreign currency in US dollars, so a short position in each is long the dollar.
- **Series:** the ICE US Dollar Index (`DX-Y.NYB`, daily closes).
- **Horizon:** weekly, on daily bars.
- **The dollar regime:** the dollar index is at or above its 126-bar mean, and `GLD` is at or below its 126-bar mean. Each ticker reads both on its own bars, as in the parent.
- **Position:** in the dollar regime, short each of the five pairs at an equal share, 20% each, 100% gross. Else, 100% long `GLD`. Nothing is borrowed. The cash earns the bill rate, and each short pair earns its carry.
- **Parameters:** `window: 126`, the parent's value, not tuned. `one` and `half` only identify `GLD` and give each ticker its side, as in the parent.
- **Benchmark:** `GLD` bought and held, as in the parent.

A pair has bars on some days when `GLD` has none, so in a week when two tickers read the regime differently, the book can hold a part of each leg.

## The result expected, and what refutes it

Expected: a Sharpe ratio above the +0.52 of `GLD` and the +0.48 of the parent, a mean excess over `GLD` above 0 after costs, and a DSR of at least 0.95 over five trials.

The thesis is refuted if any of these is true:

- The net Sharpe ratio isn't above that of `GLD`.
- The net Sharpe ratio isn't above the parent's +0.48. Then the basket was no better than the euro.
- The mean excess over `GLD` is 0 or less.

If the Sharpe ratio is above the parent's but not above that of `GLD`, the basket helped the dollar leg, but the leg still doesn't pay for the gold that it replaces.

## The result

The test: `scripts/backtest.py gold-dollar-trend-dollar-basket --family`, on Yahoo Finance's daily closes from 2005-05-17 to 2026-12-14 (6,456 periods), rebalanced weekly. Idle cash earns the three-month bill rate, and each short pair earns its carry.

**Verdict label: candidate.** The DSR is 0.976 against the level of 0.95, over five trials. StepM doesn't reject zero alpha. The mean excess over `GLD` is −0.000038 a period. The check `excess after costs and tax` passes, because it reads the Sharpe ratio over bills (#2948), which beats that of `GLD` by 0.000690 a period.

**A correction to the thesis.** The thesis gives the parent a Sharpe ratio of +0.48 and a DSR of 0.957, from the note in its write-up. That number is out of date. On 2026-12-09, #2314 moved Yahoo's currency bars before 2010-08-04 to their own day, and the parent's rerun then had a Sharpe ratio of +0.56. Its write-up has no note of that change. In this run, the parent has +0.59. So the comparison below is with the parent's record from this run, on the same data and harness, and not with the +0.48 of the thesis.

| Metric | This strategy | `gold-dollar-trend-long-dollar` | `GLD` bought and held |
| --- | --- | --- | --- |
| A year | +9.4% | +10.2% | +10.1% |
| Volatility | 15.9% | 16.3% | 18.5% |
| Sharpe ratio | +0.55 | +0.59 | +0.53 |
| Max drawdown | −46.5% | −43.4% | −45.6% |
| Mean excess over `GLD`, a period | −0.000038 | −0.000011 | none |
| Costs, summed, of capital | 43% | 44% | none |
| DSR, over five trials | 0.976 | 0.984 | none |
| Tax | before tax | before tax | none |

The harness has no tax rules for short positions, so both strategies are before tax.

**The dollar leg, period by period.** This is a separate calculation on the two records' daily series. A period is off `GLD` when this strategy's return differs from that of `GLD` by more than 1 bp. In those periods, it holds the basket, and the parent holds short `EURUSD`.

| Span | Periods off `GLD` | Basket, bps a period (sd) | Short `EURUSD`, bps a period (sd) | `GLD`, bps a period (sd) | This strategy less the parent, all periods |
| --- | --- | --- | --- | --- | --- |
| 2005 to 2009 | 181 | +1.85 (78) | +5.46 (105) | +6.61 (213) | −0.54 bps (t = −0.79) |
| 2010 to 2015 | 677 | −0.09 (45) | +1.11 (59) | +0.94 (100) | −0.45 bps (t = −0.92) |
| 2016 to 2021 | 534 | −0.09 (37) | +0.36 (45) | +6.15 (71) | −0.10 bps (t = −0.40) |
| 2022 to 2026 | 381 | +3.05 (42) | +3.14 (49) | −3.41 (117) | −0.02 bps (t = −0.06) |
| 2005 to 2026 | 1,773 | +0.78 (47) | +1.76 (60) | +2.15 (114) | −0.26 bps (t = −1.23) |

- **The basket lowered the leg's variance, as expected.** Its standard deviation is 47 bps a period, against 60 for the euro alone, about 22% lower.
- **The basket's mean fell more than its variance.** It earned +0.78 bps a period, against +1.76 for the euro alone. So the leg's return per unit of risk fell, from 0.029 to 0.017 a period. The yen, the pound, the franc and the Canadian dollar earned less against the dollar in these weeks than the euro did. The basket was below the euro in each span, and the gap is largest before 2016.
- **The gap isn't significant.** This strategy less the parent is −0.26 bps a period, with a t-statistic of −1.23. So the data can't tell the two dollar legs apart. They can say that the basket didn't help.

**After the source.** After the end of the sample of Moskowitz, Ooi and Pedersen (2009-12-31), the Sharpe ratio is +0.50 against +0.49 for `GLD`, and the mean excess is −0.003% a period. The parent has +0.53 there. So the rule has no clear edge over `GLD` after that date.

**The thesis is refuted.** The Sharpe ratio of +0.55 is above the +0.53 of `GLD`. It is also above the parent's +0.48 that the thesis names, but that number is out of date: on the same data, the parent has +0.59, so the basket was no better than the euro. The mean excess over `GLD` is below 0. Two of the three conditions refute it.

## False bars in the yen and the franc

`JPYUSD` has the fault that #2292 found in `USDJPY`: Yahoo filed its bars of 1 to 12 August 2008 with the day and the month swapped. So its bar of 2008-12-08 gives 109.24 yen to the dollar, FRED's rate of 12 August, between 92.82 and 92.30. `CHFUSD` has the mirror of the false close that the list has for `USDCHF` on 2009-02-06. `open_familyoffice/storage/false_bars.py` lists neither, so the harness pays these eight bars. Issue #3156 asks for the fix, and for a rerun of the eleven units that hold these pairs.

I ran the same spec once more, with those eight bars left out by a change to `false_bars.py` that I didn't commit:

| Run | Sharpe ratio | A year | DSR | Mean excess over `GLD` | Label |
| --- | --- | --- | --- | --- | --- |
| Recorded, with the false bars | +0.548 | +9.36% | 0.976 | −0.000038 | candidate |
| Diagnostic, without them | +0.551 | +9.41% | 0.977 | −0.000036 | candidate |

The false bars don't change the label or the conclusion.

## The family

The family was rerun, because this run is its fifth trial. No verdict changed. `gold-dollar-trend` stays rejected (DSR 0.873), and so does `gold-dollar-trend-12m` (DSR 0.898). `gold-dollar-trend-dxy` stays a candidate (DSR 0.967), and so does `gold-dollar-trend-long-dollar` (DSR 0.984). The parent's write-up gets a dated note for its rerun under #2314.

## What it did without

- **The Swedish krona,** the sixth currency of the dollar index, at 4.2%. No pair for it is registered.
- **The index's weights.** The basket is equal-weighted, so it holds far less euro (20%) than the index (57.6%). That was the design, for diversification, but it also moved the position further from the signal. A basket at the index's weights would sit between this strategy and the parent.
- **Clean yen and franc series,** as above.
- **Tax on the short positions.**
- **A long sample.** `GLD` starts in November 2004, so the dollar leg has 1,773 periods, in a few long episodes.

## Literature issues opened

None. Moskowitz, Ooi and Pedersen (2012) is reviewed in `docs/literature/`, and #1126 and #1127 cover the other two papers. The weights of the dollar index are ICE's published facts, not a study.

## Rerun with a spread in every month (2026-12-27, #1358)

Yahoo's daily bars of a currency pair have no high or low after 2010-08-03, so the harness can't estimate a spread from them. The registry's quoted spreads held only from 2024. So each fill of a pair from 2010-09 to 2023-12 paid no spread. The quoted spreads now hold from 2010-09-01 (`registry/README.md`, `spread`). Only a fill before that date still pays an estimate from the bars' ranges, so an older remark here on estimated spreads up to 2024 holds only up to 2010-08. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | candidate | candidate |
| Return a year, net | +9.33% | +9.30% |
| Sharpe ratio, net | +0.546 | +0.545 |
| Maximum drawdown | -46.6% | -46.7% |
| Costs, of capital | 44.8% | 46.0% |
| Deflated Sharpe ratio | 0.972 | 0.972 |

The verdict does not change.
