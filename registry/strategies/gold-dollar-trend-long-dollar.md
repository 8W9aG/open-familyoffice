# Gold, or the dollar when gold falls and the dollar rises

Draw `draw-1208220538`: a revise draw for a weekly strategy in the commodities market, revising `gold-dollar-trend-dxy`. This thesis is committed before any test.

## In brief

- **Claim:** When the dollar rises and gold falls, a long dollar position earns more than gold.
- **Rule:** Each week, hold GLD, but short EURUSD when the dollar index is at or above its 126-day mean and GLD is at or below its own.
- **Result:** Sharpe +0.59 against GLD's +0.53 from 2005 to 2026, with a drawdown of 43% against 46%; candidate.

## What failed in `gold-dollar-trend-dxy`

`gold-dollar-trend-dxy` holds `GLD` each week unless the dollar is above its 126-day mean and gold is at or below its own. Then it holds bills. Its record (2005 to 2026) is a candidate with a DSR of 0.973. Its Sharpe ratio is +0.50 against +0.53 for `GLD`, and its mean excess over `GLD` is −0.000132 a period.

- **The exit leg earns too little.** The rule is out of gold for about 26% of the time. Its write-up found that `GLD` still rose by 10.3 bps a week in those weeks, against 2.5 bps for bills. So each exit lost about 7.8 bps a week before costs and tax.
- **Leverage can't repair that.** Its Sharpe ratio is below that of `GLD`, so a larger position has more risk and still no edge. This revision therefore changes what the exit leg holds, not the size of the position.

## The claim

In the weeks when the dollar trends up and gold trends down, a long dollar position earns more than `GLD` does. So the rule holds the dollar in those weeks, through a short position in `EURUSD`, in place of bills alone. The gold leg doesn't change.

## The mechanism

- **The two trends confirm each other.** Gold is priced in dollars and pays no coupon. When the dollar rises and gold falls, two markets agree that US money is getting tighter relative to the rest of the world. Policy cycles last for quarters, and investors and reserve managers adjust slowly, so the dollar's trend can continue.
- **The position needs little capital.** The short euro position is a currency position, so the cash still earns the bill rate in the harness. The position also earns the US short rate less the euro short rate. That gap is often positive when US policy is tight.
- **Who loses:** holders of euros, and hedgers, who adjust late to a US tightening cycle.

**The evidence against it in this registry.** Trend rules on currencies mostly fail here: `fx-majors-tsmom`, `fx-majors-tsmom-confirmed` and `g10-fx-momentum-3m` are all rejected, with Sharpe ratios below 0. This rule differs in that it takes only the dollar's long side, and only when gold confirms it. That is a narrow difference, so the prior is weak.

**Hindsight.** The exit weeks were known to be weak for gold before this thesis, from the parent's write-up. It is also public knowledge that the dollar rose strongly in 2014, 2015 and 2022, and that gold was weak in much of that time. So the sample isn't a clean test. The family's DSR counts this run as its third trial.

## The sources

- Moskowitz, T. J., Ooi, Y. H. and Pedersen, L. H. (2012). Time series momentum. *Journal of Financial Economics* 104(2), 228–250. Reviewed in `docs/literature/time-series-momentum.md`. It finds trends in currencies and in commodities. Its sample ends in 2009, and it was published in 2012. It is the main source, because both legs are now trend positions.
- `docs/literature/time-series-momentum-is-it-there.md` reviews the paper that disputes this evidence.
- Capie, Mills and Wood (2005), #1126, and Reboredo (2013), #1127, for the link between gold and the dollar, as in the parent.

No source tests this exact rule.

## The exact rule

- **Tickers:** `GLD` and `EURUSD`, from Yahoo Finance.
- **Series:** the ICE US Dollar Index (`DX-Y.NYB`, daily closes).
- **Horizon:** weekly, on daily bars.
- **The dollar regime:** the dollar index is at or above its 126-bar mean, and `GLD` is at or below its 126-bar mean.
- **Position:** 100% short `EURUSD` in the dollar regime, else 100% long `GLD`. Nothing is borrowed.
- **Parameters:** `window: 126`, the parent's value, not tuned. `one` and `half` only identify the ticker and give its side.
- **Benchmark:** `GLD` bought and held, the same as the parent's.

Each ticker reads the regime on its own bars. `EURUSD` has a bar on some days when `GLD` has none, so its 126 bars cover a slightly shorter time. In a week when the two readings differ, the book can hold half in each or nothing.

`EURUSD` stands in for the dollar index, which isn't tradable here. The euro is the index's largest part.

## The result expected, and what refutes it

Expected: a mean excess over `GLD` above 0 after costs and tax, a Sharpe ratio above the +0.53 of `GLD`, and a DSR of at least 0.95 over three trials.

The thesis is refuted if any of these is true:

- The mean excess over `GLD` after costs and tax is 0 or less.
- The net Sharpe ratio isn't above that of `GLD`.
- In the dollar regime, the short `EURUSD` position with its bills earns no more than `GLD` does.

If the Sharpe ratio is also below the parent's +0.50, then bills were the better exit leg.

## The result

**Note, 2026-12-16 (draw-1215190933): the numbers below are out of date, and the verdict is still candidate.** On 2026-12-09, #2314 moved Yahoo's currency bars before 2010-08-04 to their own day. The rerun then had a Sharpe ratio of +0.56, and this note wasn't written. The rerun of the family for `gold-dollar-trend-dollar-basket` (`backtests/gold-dollar-trend-long-dollar.json`, 2005-05-17 to 2026-12-14) has a Sharpe ratio of +0.59 against +0.53 for `GLD`, a year +10.2% against +10.1%, a drawdown of 43.4% against 45.6%, and a DSR of 0.984 over five trials. The summed costs are 44% of capital. The thesis is still refuted on its first condition: the mean excess over `GLD` is −0.000011 a period. The Sharpe ratio is now above that of `GLD`, and StepM still doesn't reject zero alpha.

**Note, 2026-12-09 (#2292): the verdict is now candidate, not rejected.** The harness now leaves out eight false `EURUSD` bars of 2008 (`open_familyoffice/storage/false_bars.py`). They are the five below, and three more from the same fault. Yahoo filed its bars of August 2008 with the day and the month swapped. The rerun (`backtests/gold-dollar-trend-long-dollar.json`) has a DSR of 0.957, against 0.944 on the same data with those bars. Its Sharpe ratio is +0.48, against +0.45. The thesis is still refuted. The Sharpe ratio is below the +0.52 of `GLD` and the +0.50 of the parent, the mean excess over `GLD` is −0.000072 a period, and StepM still doesn't reject zero alpha. The text below is from the run before the change.

The test: `scripts/backtest.py gold-dollar-trend-long-dollar --family`, on Yahoo Finance's daily closes from 2005-05-17 to 2026-12-07 (5,623 periods). Idle cash earns the three-month bill rate, and the short euro position earns its carry.

**Verdict label: rejected.** The DSR is 0.944 against the level of 0.95, over three trials. The mean excess over `GLD` is −0.000073 a period, and StepM doesn't reject zero alpha.

| Metric | This strategy | `gold-dollar-trend-dxy` | `GLD` bought and held |
| --- | --- | --- | --- |
| A year | +8.4% | +8.8% | +10.3% |
| Volatility | 17.3% | 15.5% | 18.5% |
| Sharpe ratio | +0.45 | +0.50 | +0.53 |
| Max drawdown | −50.7% | −49.1% | −45.6% |
| Costs, summed, of capital | 77% | 33% | none |
| Mean gross exposure | 99% | 74% | 100% |
| Tax | before tax | after UK tax | none |

The harness has no tax rules for short positions, so this result is **before tax**, and the parent's is after it. The comparison favours this strategy, and it still loses.

**The dollar regime, week by week.** This is a separate calculation on the same closes, before costs and without the currency carry. Each week starts at the close of its first trading day, and reads the closes to the day before. It leaves out the false closes that the next section describes.

| Weeks in the dollar regime | Count | `GLD`, bps a week | Short `EURUSD`, bps a week | Bills, bps a week | Short `EURUSD` and bills, less `GLD` |
| --- | --- | --- | --- | --- | --- |
| 2005 to 2026 | 292 | +12.1 | +10.3 | +2.5 | +0.7 (t = 0.03) |
| 2005 to 2009 | 33 | +19.2 | +31.8 | +3.7 | +16.3 (t = 0.14) |
| 2010 to 2015 | 111 | +4.6 | +9.1 | +0.1 | +4.6 (t = 0.16) |
| 2016 to 2021 | 85 | +40.5 | +4.1 | +2.0 | −34.4 (t = −1.52) |
| 2022 to 2026 | 63 | −16.5 | +9.6 | +6.8 | +33.0 (t = 0.70) |

- **The dollar's trend had the expected sign, but it is weak.** The short euro position gained in all four spans. Its mean over the whole sample has a t-statistic of 1.21, so it isn't distinguishable from 0.
- **It only matched the gold that it replaced.** The gap to `GLD` is +0.7 bps a week before costs. From 2016 to 2021, gold recovered strongly in these weeks, and the rule missed it.
- **The costs rose.** Each switch now closes one position and opens another. The summed costs went from 33% to 77% of capital, and from 6% to 14% of the Sharpe ratio before costs.

**After the source.** After the end of the sample of Moskowitz, Ooi and Pedersen (2009-12-31), the Sharpe ratio is +0.41 against +0.49 for `GLD`, and the mean excess is −0.000083 a period. So the rule has no edge over `GLD` after that date.

**The thesis is refuted.** The mean excess over `GLD` is below 0, and the Sharpe ratio is below that of `GLD`. The third condition is a tie within the error. The Sharpe ratio is also below the parent's, so bills were the better exit leg.

## False closes in the euro's prices

Yahoo's `EURUSD` has five closes in 2008 that are wrong for one bar. On 2008-12-08 it gives 1.4918, between 1.2717 and 1.2926, and FRED's rate (`DEXUSEU`) is 1.2942. The harness paid that as a loss of 17.6% and then a gain of 13.2%. Issue #2292 lists the closes.

I found them after the recorded run, because its return was lower than the weekly table suggested. I then ran the same spec once on a temporary copy of the data without those five bars:

| Run | Sharpe ratio | A year | DSR | Mean excess over `GLD` | Label |
| --- | --- | --- | --- | --- | --- |
| Recorded, with the false closes | +0.45 | +8.4% | 0.944 | −0.000073 | rejected |
| Diagnostic, without them | +0.48 | +8.6% | 0.956 | −0.000073 | candidate |

**The label depends on those bars, and the conclusion doesn't.** Without them, the DSR passes its level by 0.006. The strategy still has a lower Sharpe ratio than `GLD` and than its parent, and the same negative excess. The recorded verdict stays the one from the standard data. The rerun under #2292 can change it.

## The family

The family was rerun, because this run is its third trial. `gold-dollar-trend` stays rejected (DSR 0.816), and `gold-dollar-trend-dxy` stays a candidate (DSR 0.967).

## What it did without

- **A clean euro series,** as above.
- **The dollar index itself.** `EURUSD` is only the largest part of it.
- **Tax on the short position.**
- **A long sample.** `GLD` starts in November 2004, so the dollar regime has 292 weeks, in a few long episodes.

## Literature issues opened

None. Moskowitz, Ooi and Pedersen (2012) is reviewed in `docs/literature/`, and #1126 and #1127 cover the other two papers.

## Rerun with a spread in every month (2026-12-27, #1358)

Yahoo's daily bars of a currency pair have no high or low after 2010-08-03, so the harness can't estimate a spread from them. The registry's quoted spreads held only from 2024. So each fill of a pair from 2010-09 to 2023-12 paid no spread. The quoted spreads now hold from 2010-09-01 (`registry/README.md`, `spread`). Only a fill before that date still pays an estimate from the bars' ranges, so an older remark here on estimated spreads up to 2024 holds only up to 2010-08. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | candidate | candidate |
| Return a year, net | +10.16% | +10.14% |
| Sharpe ratio, net | +0.585 | +0.584 |
| Maximum drawdown | -43.5% | -43.6% |
| Costs, of capital | 45.6% | 46.6% |
| Deflated Sharpe ratio | 0.982 | 0.982 |

The verdict does not change.
