# Gold, or short only the falling currencies when gold falls and the dollar rises

Draw `draw-1223070027`: a revise draw for a weekly strategy in the currency market, revising `gold-dollar-trend-dollar-basket`. This thesis is committed before any test.

## In brief

- **Claim:** When the dollar rises and gold falls, shorting only the currencies in their own downtrend earns more than shorting all five.
- **Rule:** Each week, hold GLD, but in the dollar regime short equally each of five currencies at or below its own 126-day mean.
- **Result:** Sharpe +0.55 against GLD's +0.53 from 2005 to 2026, with a drawdown of 47% against 46%; candidate.

## What failed in `gold-dollar-trend-dollar-basket`

`gold-dollar-trend-dollar-basket` holds `GLD` each week, unless the ICE US Dollar Index is at or above its 126-bar mean and `GLD` is at or below its own. Then it is short five currencies of the index at equal shares. Its record (2005 to 2026) is a candidate with a DSR of 0.976 and a Sharpe ratio of +0.55, against +0.53 for `GLD`. Its thesis was refuted, and its write-up found these faults:

- **The basket's mean fell more than its variance.** In the dollar regime, the basket earned +0.78 bps a period, against +1.76 for short `EURUSD` alone. Its standard deviation was 47 bps, against 60. So the return per unit of risk fell.
- **It shorts every currency, whatever that currency does.** The regime reads the index, and the euro is 57.6% of the index. So the index can be above its mean while the yen, the franc or the Canadian dollar rises against the dollar. The basket is then short a currency in an uptrend. No trend evidence supports that position.
- **The mean excess over `GLD` was below 0,** at −0.000038 a period.

This revision changes only which currencies the dollar leg shorts. The regime, the window and the gold leg don't change.

## The claim

In the dollar regime, a currency that is at or below its own 126-bar mean falls more against the dollar than one above its mean. So a short position in only the falling currencies has a higher mean than a short position in all five. The whole strategy then has a higher Sharpe ratio than `gold-dollar-trend-dollar-basket`, than `gold-dollar-trend-long-dollar` and than `GLD` bought and held.

## The mechanism

- **Each position follows its own trend.** Time series momentum is a claim about an asset's own past return, not about the past return of an index that holds it. The basket applied the index's trend to each currency. This rule asks for both: a broad rise of the dollar, and a fall of the currency itself.
- **It leaves out the havens when they act as havens.** The yen and the franc often rise against the dollar in a crisis. In such a week they are often above their means, so the rule doesn't short them.
- **Who loses:** as in the parent, hedgers and holders of these currencies, who adjust late to a US tightening cycle or to weak news from their own economy.

**The evidence against it in this registry.** Trend rules on the currency majors mostly fail here: `fx-majors-tsmom`, `fx-majors-tsmom-confirmed` and `g10-fx-momentum-3m` are rejected, with Sharpe ratios below 0. The filter is such a rule, used inside a regime. It also has costs. The leg holds fewer pairs, so it loses some of the basket's diversification, and it trades when a pair crosses its mean. The gold leg holds most of the time and doesn't change, so the whole strategy can move only a little. The prior is weak.

**Hindsight.** The parent's write-up showed that the basket's four other currencies earned less than the euro in the dollar regime. It didn't show how a currency above its mean did, and I haven't looked. The dollar's broad rises of 2014 and 2015 and of 2022 are public knowledge. This is the family's sixth trial, and the DSR counts all six.

## The sources

- Moskowitz, T. J., Ooi, Y. H. and Pedersen, L. H. (2012). Time series momentum. *Journal of Financial Economics* 104(2), 228–250. Reviewed in `docs/literature/time-series-momentum.md`. It finds trends in currencies and commodities, each from the asset's own past return. Its sample ends in 2009, and it was published in 2012. It is the main source, as in the parent.
- `docs/literature/time-series-momentum-is-it-there.md` reviews the paper that disputes this evidence.
- Capie, Mills and Wood (2005), #1126, and Reboredo (2013), #1127, for the link between gold and the dollar, as in the parent.

No source tests this exact rule.

## What the dependency graph says

`GLD`, `EURUSD` and `CADUSD` have reports in `docs/tickers/`. The other pairs have none. Section 4 of each report says that the latest build has no usable edge into its ticker. The rule rests on no edge from the dependency graph, and sets no `edges`. It takes no idea from those reports.

## The exact rule

- **Tickers:** `GLD`, `EURUSD`, `GBPUSD`, `JPYUSD`, `CHFUSD` and `CADUSD`, from Yahoo Finance. Each pair gives the foreign currency in US dollars, so a short position in it is long the dollar.
- **Series:** the ICE US Dollar Index (`DX-Y.NYB`, daily closes).
- **Horizon:** weekly, on daily bars.
- **The dollar regime:** the dollar index is at or above its 126-bar mean, and `GLD` is at or below its 126-bar mean, as in the parent.
- **Position:** in the dollar regime, short each pair whose price is at or below its own 126-bar mean, at equal shares that sum to 100% gross. When no pair is, hold cash. Outside the regime, 100% long `GLD`. Nothing is borrowed. The cash earns the bill rate, and each short pair earns its carry.
- **Parameters:** `window: 126`, the parent's value, for the index, `GLD` and each pair. It isn't tuned. `one` and `half` only identify `GLD` and give each ticker its side, as in the parent.
- **Benchmark:** `GLD` bought and held, as in the parent.

## The result expected, and what refutes it

The comparisons use each member's record from the same family run, not an older number. Expected: a Sharpe ratio above those of `GLD` and both earlier dollar legs, and a DSR of at least 0.95 over six trials.

The thesis is refuted if any of these is true:

- The net Sharpe ratio isn't above that of `GLD`.
- The net Sharpe ratio isn't above that of `gold-dollar-trend-dollar-basket`. Then the filter didn't help.
- The net Sharpe ratio isn't above that of `gold-dollar-trend-long-dollar`. Then the euro alone is still the better dollar leg.
- The mean excess over `GLD` is 0 or less.

## The result

The test: `scripts/backtest.py gold-dollar-trend-falling-currencies --family`, on Yahoo Finance's daily closes from 2005-05-17 to 2026-12-22 (6,464 periods), rebalanced weekly. The spec ran as the thesis states it, with no change.

**Verdict label: candidate.** The DSR is 0.976 against the level of 0.95, over six trials. The label says little here, because gold's own return earns most of that ratio. StepM doesn't reject zero alpha. The check `excess after costs and tax` fails: the monthly Sharpe ratio is above that of `GLD` by 0.009, with a one-sided p of 0.43.

| Metric | This strategy | `gold-dollar-trend-dollar-basket` | `gold-dollar-trend-long-dollar` | `GLD` bought and held |
| --- | --- | --- | --- | --- |
| A year | +9.4% | +9.4% | +10.2% | +10.0% |
| Volatility | 16.0% | 15.9% | 16.3% | 18.5% |
| Sharpe ratio | +0.551 | +0.548 | +0.587 | +0.527 |
| Max drawdown | −47.2% | −46.5% | −43.4% | −45.6% |
| Costs, summed, of capital | 43.9% | 43.3% | 43.8% | none |
| DSR, over six trials | 0.976 | 0.975 | 0.984 | none |

The harness has no tax rules for short positions, so the three strategies are before tax. All the columns come from the same family run.

**The dollar leg, period by period.** This is a separate calculation on the three records' daily series. It uses the 1,780 periods in which the basket's return differs from that of `GLD` by more than 1 bp. The returns are in bps a period, with the standard deviation in brackets.

| Span | Periods | Falling currencies | All five | Short `EURUSD` | Falling less all five |
| --- | --- | --- | --- | --- | --- |
| 2005 to 2009 | 181 | +4.24 (83) | +1.85 (78) | +5.46 (105) | +2.39 (t = +0.73) |
| 2010 to 2015 | 677 | −0.24 (48) | −0.09 (45) | +1.11 (59) | −0.15 (t = −0.34) |
| 2016 to 2021 | 534 | −0.20 (39) | −0.09 (37) | +0.36 (45) | −0.11 (t = −0.28) |
| 2022 to 2026 | 388 | +2.67 (43) | +3.02 (42) | +3.22 (49) | −0.35 (t = −1.47) |
| 2005 to 2026 | 1,780 | +0.86 (49) | +0.78 (47) | +1.78 (60) | +0.08 (t = +0.20) |

- **The filter changed the book often.** The two legs differ in 756 of the 1,780 periods, so this is a real test of the filter.
- **It didn't raise the leg's mean.** The gain is +0.08 bps a period, with a t-statistic of +0.20. All of it comes from before 2010. In each later span, the filter lost a little.
- **It is still behind the euro.** The whole strategy less `gold-dollar-trend-long-dollar` is −0.24 bps a period, with a t-statistic of −1.12.

**After the source.** After the end of the sample of Moskowitz, Ooi and Pedersen (2009-12-31), the Sharpe ratio is +0.490 against +0.485 for `GLD`, and the mean excess is −0.003% a period. The basket has +0.501 there. So after that date the filter did worse than no filter.

**The thesis is refuted.** Two of its four conditions refute it. The Sharpe ratio is below that of `gold-dollar-trend-long-dollar`, and the mean excess over `GLD` is −0.000032 a period. The other two pass by margins too small to mean anything: +0.024 over `GLD` and +0.003 over the basket. The next section shows that the second margin is a data fault.

## False bars in the yen and the franc

The parent's write-up found eight false bars in `JPYUSD` and `CHFUSD`, and #3156, which asks for the fix, is still open. The largest is the yen's bar of 2008-12-08. On that day and the next, this strategy and the basket differ by −318 and then +366 bps.

After the result was known, I ran both specs once more on a copy of the code that leaves those eight bars out. These runs are not in the record:

| Run | This strategy | The basket | Gain of the filter |
| --- | --- | --- | --- |
| Recorded, with the false bars | +0.5507 | +0.5480 | +0.0027 |
| Diagnostic, without them | +0.5505 | +0.5507 | −0.0002 |

So without the false bars, the filter's small gain is gone, and the condition on the basket refutes the thesis too. The label stays candidate in both.

## The family

The family was rerun, because this run is its sixth trial. No verdict changed. `gold-dollar-trend` stays rejected (DSR 0.871), and so does `gold-dollar-trend-12m` (DSR 0.895). `gold-dollar-trend-dxy` (DSR 0.966), `gold-dollar-trend-long-dollar` (DSR 0.984) and `gold-dollar-trend-dollar-basket` (DSR 0.975) stay candidates.

Two revisions of the dollar leg have now failed to beat the euro alone. A further change to which currencies it holds is unlikely to help. The euro's own lead isn't significant either.

## What it did without

- **Clean yen and franc series,** as above.
- **The Swedish krona,** the sixth currency of the dollar index. No pair for it is registered.
- **Tax on the short positions.**
- **A long sample.** `GLD` starts in November 2004, so the dollar leg has 1,780 periods, in a few long episodes.

## Literature issues opened

None. Moskowitz, Ooi and Pedersen (2012) is reviewed in `docs/literature/`, and #1126 and #1127 cover the other two papers.

## Rerun with a spread in every month (2026-12-27, #1358)

Yahoo's daily bars of a currency pair have no high or low after 2010-08-03, so the harness can't estimate a spread from them. The registry's quoted spreads held only from 2024. So each fill of a pair from 2010-09 to 2023-12 paid no spread. The quoted spreads now hold from 2010-09-01 (`registry/README.md`, `spread`). Only a fill before that date still pays an estimate from the bars' ranges, so an older remark here on estimated spreads up to 2024 holds only up to 2010-08. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | candidate | candidate |
| Return a year, net | +9.41% | +9.38% |
| Sharpe ratio, net | +0.549 | +0.547 |
| Maximum drawdown | -47.3% | -47.5% |
| Costs, of capital | 45.5% | 47.3% |
| Deflated Sharpe ratio | 0.973 | 0.972 |

The verdict does not change.
