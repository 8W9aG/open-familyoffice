# Gold, or the dollar in a tightening, held at a constant risk

Draw `draw-1231022712`: a revise draw for a weekly strategy in the currency market, revising `gold-dollar-trend-rising-yield`. This thesis is committed before any test.

## In brief

- **Claim:** At a constant volatility, gold or the dollar has a smaller drawdown for each unit of risk, and no lower Sharpe ratio.
- **Rule:** Each week, hold GLD, or short EURUSD when the dollar and the two-year yield rise and gold falls, scaled down to 10% volatility.
- **Result:** Sharpe +0.68 against GLD's +0.52 from 2005 to 2026, with a drawdown of 40% against 46%; candidate.

## What failed in `gold-dollar-trend-rising-yield`

`gold-dollar-trend-rising-yield` holds `GLD` each week, unless the ICE US Dollar Index is at or above its 126-bar mean, `GLD` is at or below its own, and the two-year Treasury yield is above its own. Then it is short `EURUSD`. Its record (2005 to 2026) is a candidate with a Sharpe ratio of +0.60, against +0.53 for `GLD`. Its write-up found these faults:

- **The drawdown is too deep.** It is 52.7%, over the harness's cap of 50%, and deeper than that of `GLD`.
- **One day makes the gain over its own parent.** That day is 2008-09-17, when gold rose by 11% in the week after Lehman Brothers failed. Gold was then very volatile, and the strategy held 100% of it.
- **The two legs carry different risks.** It holds 100% of capital in either leg. The reports on the two tickers give a volatility of 18.4% a year for `GLD` and 9.1% for `EURUSD`. So the dollar leg has about half the risk of the gold leg, and the result is mostly gold's.

Five revisions have changed what the rule holds or when it leaves gold. None changed how much it holds. This revision changes only that.

## The claim

Scaled to a constant volatility, the same positions have a smaller maximum drawdown for each unit of volatility than at full size, and a Sharpe ratio that is no lower.

## The mechanism

- **Volatility clusters, and the mean return doesn't follow it.** Recent volatility says much about next week's risk and little about next week's return. A position cut when volatility is high gives up little expected return for each unit of risk that it removes.
- **The two legs get a similar risk.** Gold is held at about half of capital in a normal week, and the short euro at nearly all of it. So a dollar trend counts for as much as a gold trend.
- **Who loses:** nobody loses to the sizing itself. The return comes from the trends, whose losers are the parent's: hedgers and holders who adjust late. The sizing sells to those who hold gold at a fixed weight through a volatile time.

**The evidence against it.** The source finds that volatility scaling raises the Sharpe ratio of stocks and credit, but not of bonds, currencies or commodities. It finds a smaller left tail in every class. So this thesis expects a gain in the drawdown, and none in the Sharpe ratio. In this registry, `commodity-etf-vol-target-hourly` and `commodity-etf-vol-managed` are rejected, and neither beat its benchmark's Sharpe ratio. Gold's longest fall, from 2011 to 2015, was slow, and a volatility estimate does little in a slow fall.

**Hindsight.** The parent's record, its drawdown dates and its best day were known before this thesis. So were the two volatilities above, which read to December 2026. The target isn't chosen from them: it is the source's. A target of 10% must cut the drawdown in percent, because the book is smaller. So the claim is about the drawdown for each unit of volatility, which a smaller book alone doesn't change. This is the family's eighth trial, and the DSR counts all eight.

## The sources

- Harvey, C. R., Hoyle, E., Korgaonkar, R., Rattray, S., Sargaison, M. and Van Hemert, O. (2018). The impact of volatility targeting. *Journal of Portfolio Management* 45(1), 14–33. Reviewed in `docs/literature/impact-of-volatility-targeting.md`. Its data end in 2017, and it was published in 2018. It is the main source, because the sizing is what this revision adds.
- Moskowitz, T. J., Ooi, Y. H. and Pedersen, L. H. (2012). Time series momentum. *Journal of Financial Economics* 104(2), 228–250. Reviewed in `docs/literature/time-series-momentum.md`. It is the parent's source, for the trends.

No source tests this exact rule.

## What the dependency graph says

Section 4 of the reports on `GLD` and `EURUSD` says that the latest build has no usable edge into either ticker. So the rule rests on no edge, and sets no `edges`. It takes no idea from those reports.

## The exact rule

- **Tickers:** `GLD` and `EURUSD`, from Yahoo Finance.
- **Series:** the ICE US Dollar Index (`DX-Y.NYB`, daily closes) and FRED's two-year Treasury yield (`DGS2`, daily).
- **Horizon:** weekly, on daily bars.
- **The tightening regime:** as in the parent. The dollar index is at or above its 126-bar mean, `GLD` is at or below its own, and the two-year yield is above its own.
- **Direction:** as in the parent. Short `EURUSD` in the tightening regime, else long `GLD`.
- **Size:** the share at which the book's volatility on its last 60 bars is 10% a year, and at most 100%. Nothing is borrowed. The rest of the cash earns the bill rate.
- **Parameters:** `window: 126`, the parent's. `target: 0.10`, the source's. `risk_window: 60`: the source weighs days with a half-life of 20 days, whose mean age is about 29 days, and an equal-weighted window of 60 bars has the same mean age. `buffer: 0.25`, the value in `commodity-etf-vol-target-hourly`: a held share stays while its target is within 25% of it, to save costs. None is tuned.
- **Benchmark:** `GLD` bought and held, as in the parent.

## The result expected, and what refutes it

The comparisons use each member's record from the same family run. "Drawdown for each unit of volatility" is the maximum drawdown over the annual volatility. Expected: a volatility near 10%, a drawdown below 35%, a Sharpe ratio within 0.05 of the parent's, and a return a year below that of `GLD`, because the book is smaller.

The thesis is refuted if any of these is true:

- The drawdown for each unit of volatility isn't below the parent's.
- The net Sharpe ratio is below the parent's.
- The net Sharpe ratio isn't above that of `GLD`.
- Without its best day against `GLD`, scaled to the same volatility, the Sharpe ratio isn't above that of `GLD` on the same days. Then the gain still rests on one day.

A gap in the Sharpe ratio is called a gain only if a paired block bootstrap puts it above 0 at the 5% level. The parent's conditions asked only for the sign of each gap, and that was too weak.

## The result

The test: `scripts/backtest.py gold-dollar-trend-constant-risk`, on Yahoo Finance's daily closes and FRED's yield from 2005-05-17 to 2026-12-30 (6,468 periods), rebalanced weekly. The spec ran as the thesis states it, with no change.

**Verdict label: candidate. The thesis is refuted.** The drawdown for each unit of volatility is worse than the parent's, not better. The DSR is 0.992 against the level of 0.95, over eight trials. StepM rejects zero alpha, which it didn't for the parent, and the drawdown is under the cap of 50%. One check on the edge fails:

- **Excess after costs and tax:** the monthly Sharpe ratio is above that of `GLD` by 0.049, with a one-sided p of 0.16. The mean excess over `GLD` is below 0, because the book holds 71% of capital on average.

| Metric | This strategy | `gold-dollar-trend-rising-yield` | `GLD` bought and held |
| --- | --- | --- | --- |
| A year | +8.6% | +10.9% | +9.9% |
| Volatility | 10.6% | 17.4% | 18.5% |
| Sharpe ratio | +0.682 | +0.597 | +0.520 |
| Max drawdown | −40.3% | −52.7% | −45.6% |
| Drawdown over volatility | 3.82 | 3.03 | 2.46 |
| Costs, summed, of capital | 28.4% | 54.5% | none |
| DSR, over eight trials | 0.992 | 0.979 | none |

The returns are net of costs and before UK tax. The harness has no tax rules for short positions, so the verdict's figures are before tax too. The parent's record ends on 2026-12-24, four periods earlier. The first and third columns end on 2026-12-30.

**The four conditions.** Conditions 1 and 4 come from a separate calculation on the 6,464 periods that both records have, from each record's daily series less bills. Its Sharpe ratios are a little below the records', because it counts periods in a year differently: 0.658 for this strategy, 0.578 for the parent and 0.513 for `GLD`.

| Condition | Result | Refutes? |
| --- | --- | --- |
| Drawdown over volatility below the parent's | 3.82 against 3.03 | **Yes** |
| Sharpe ratio not below the parent's | +0.682 against +0.597 | No |
| Sharpe ratio above that of `GLD` | +0.682 against +0.520 | No |
| The same without its best day against `GLD` | 0.644 against 0.518 | No |

**The drawdown is smaller only because the book is smaller.** A drawdown doesn't grow in proportion to a book's size, so its ratio to volatility can favour a large book. The same comparison at equal volatility gives the same answer. Each row below is a book of one fixed size, set on the whole sample, so only the comparison is meaningful and nobody could have traded it.

| Book, at 10.6% volatility | Max drawdown | From | To |
| --- | --- | --- | --- |
| This strategy | −40.3% | 2012-10-04 | 2015-09-15 |
| The parent, cut to a fixed size | −35.9% | 2012-10-04 | 2015-09-15 |
| `GLD`, cut to a fixed size | −28.1% | 2011-08-22 | 2015-12-17 |

The fall from 2012 to 2015 was slow. A volatility estimate doesn't cut a position in a slow fall, as the thesis's evidence against it said. The expected drawdown was below 35%, so that was wrong too.

**The Sharpe ratio's gain isn't shown.** A paired block bootstrap (4,000 draws of 21-period blocks) gives the gain over the parent as +0.079, with a 90% interval from −0.049 to +0.214. The share of draws at or below 0 is 15%, so by the thesis's 5% level it is not a gain. Over `GLD` it is +0.145, from −0.102 to +0.402.

**Equal risk in the two legs added nothing.** This strategy holds 65% of capital in gold on average, and 93% in the short euro. The parent at those two fixed sizes, with no timing, has a Sharpe ratio of 0.581 against 0.578 at full size. So the second part of the mechanism fails. Whatever gain there is comes from the timing of the size.

**By span,** the Sharpe ratio and the drawdown in each:

| Span | This strategy | The parent | `GLD` |
| --- | --- | --- | --- |
| 2005 to 2009 | +1.25, −9.6% | +1.01, −22.1% | +0.93, −29.4% |
| 2010 to 2015 | 0.00, −40.3% | −0.03, −52.7% | +0.03, −45.6% |
| 2016 to 2021 | +0.46, −14.6% | +0.46, −23.1% | +0.61, −18.8% |
| 2022 to 2026 | +1.14, −11.2% | +0.94, −21.3% | +0.56, −34.9% |

**One day no longer makes the gain.** Without 2008, the Sharpe ratio is 0.650, against 0.588 for the parent and 0.542 for `GLD`. The best day against `GLD` is now 2008-08-08, when Yahoo's `EURUSD` fell 3.49%. The harness flags that bar as a possible bad tick, and `gold-dollar-trend-long-dollar` found false closes in the same series in 2008. Condition 4 leaves that day out.

**After the source.** After the end of the sample of Harvey et al. (2017-12-31), the Sharpe ratio is +1.20 against +0.71 for `GLD`, over 2,799 periods. The mean excess is +0.0000097 a period. The sign is right, but the source claims no Sharpe gain for commodities or currencies, so this doesn't confirm it. Gold also rose strongly in that span.

## The family

The other seven members were rerun at their own dates, because this run is the family's eighth trial. Their returns are the same as before, and no verdict changed. `gold-dollar-trend` (DSR 0.832) and `gold-dollar-trend-12m` (0.863) stay rejected. `gold-dollar-trend-long-dollar` (0.976), `gold-dollar-trend-rising-yield` (0.979), `gold-dollar-trend-dollar-basket` (0.963) and `gold-dollar-trend-falling-currencies` (0.964) stay candidates. So does `gold-dollar-trend-dxy`, but only just: its DSR is 0.951 against the level of 0.95, so a ninth trial could reject it.

## What it did without

- **Tax on the short position.**
- **Reliable closes of the euro in 2008.** Yahoo's series has suspect bars there, and the dollar leg was at full size on the largest one.
- **A trend in the size.** The rule cuts for volatility only, so nothing in it acts on a slow fall such as that of 2012 to 2015. A further revision would be a ninth trial, on a drawdown that this family has now read many times.

## Literature issues opened

None. `docs/literature/` already reviews Harvey et al. (2018) and Moskowitz, Ooi and Pedersen (2012).
