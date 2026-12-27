# Gold, or the dollar when gold falls and the dollar and the US yield rise

Draw `draw-1227015046`: a revise draw for a weekly strategy in the currency market, revising `gold-dollar-trend-long-dollar`. This thesis is committed before any test.

## What failed in `gold-dollar-trend-long-dollar`

`gold-dollar-trend-long-dollar` holds `GLD` each week, unless the ICE US Dollar Index is at or above its 126-bar mean and `GLD` is at or below its own. Then it is short `EURUSD`. Its record (2005 to 2026) is a candidate with a Sharpe ratio of +0.58, against +0.53 for `GLD`. Its thesis was refuted, and its write-up found these faults:

- **The dollar leg only matched the gold that it replaced.** Over 292 weeks in the dollar regime, short `EURUSD` with its bills beat `GLD` by 0.7 bps a week before costs (t = 0.03).
- **Gold often recovered in those weeks.** From 2016 to 2021, `GLD` rose by 40.5 bps a week in the regime, and the rule missed it.
- **It never checked its own mechanism.** The thesis said that a rising dollar and falling gold show US money getting tighter. The rule reads no interest rate, so it also shorts the euro when the dollar rises for another reason, such as a flight to safety while US yields fall.

Two later revisions changed which currencies the dollar leg shorts, and neither beat the euro alone. This revision changes when the rule leaves gold, not what it holds then.

## The claim

The dollar regime is worth trading only when the US two-year Treasury yield is also in an uptrend. In those weeks, short `EURUSD` earns more than `GLD`. In the other weeks of the regime, `GLD` earns more than short `EURUSD`, so the rule keeps its gold.

## The mechanism

- **The two-year yield shows expected Fed policy.** When it rises, holders of dollars expect to earn more, and gold pays no coupon. So a rising yield gives a reason for both trends to continue.
- **When the yield falls, the reason is gone.** The dollar can then rise because investors want safety, or because other economies are weak. Falling yields lower the cost of holding gold, so gold's fall is more likely to reverse.
- **Who loses:** holders of euros and of gold, and hedgers, who adjust late to a US tightening cycle.

**The evidence against it in this registry.** Rules that leave gold when a yield rises are mixed. `gold-real-yield` and `gold-real-yield-12m` are rejected, and only the rules that wait for a sharp rise, such as `gold-real-yield-shock-exit`, are candidates. Trend rules on the currency majors mostly fail: `fx-majors-tsmom` and `fx-majors-tsmom-confirmed` are rejected. The change acts only in part of a regime that covers about a quarter of the time, so the whole strategy can move only a little. The prior is weak.

**Hindsight.** The parent's table of the regime by span was known before this thesis. So was the public history of the Fed: yields rose from 2015 to 2018 and in 2022 and 2023, and fell in 2019 and 2020. I haven't looked at how either leg did when split by the yield. This is the family's seventh trial, and the DSR counts all seven.

## The sources

- Moskowitz, T. J., Ooi, Y. H. and Pedersen, L. H. (2012). Time series momentum. *Journal of Financial Economics* 104(2), 228–250. Reviewed in `docs/literature/time-series-momentum.md`. It finds trends in currencies and commodities. Its sample ends in 2009, and it was published in 2012. It is the main source, as in the parent.
- `docs/literature/time-series-momentum-is-it-there.md` reviews the paper that disputes this evidence.

No source tests this exact rule. The yield condition is this project's own idea, from the parent's mechanism.

## What the dependency graph says

Section 4 of the reports on `GLD` and `EURUSD` says that the latest build has no usable edge into either ticker. So the rule rests on no edge, and sets no `edges`. It takes no idea from those reports.

## The exact rule

- **Tickers:** `GLD` and `EURUSD`, from Yahoo Finance.
- **Series:** the ICE US Dollar Index (`DX-Y.NYB`, daily closes) and FRED's two-year Treasury yield (`DGS2`, daily).
- **Horizon:** weekly, on daily bars.
- **The tightening regime:** the dollar index is at or above its 126-bar mean, `GLD` is at or below its own, and the two-year yield is above its own.
- **Position:** 100% short `EURUSD` in the tightening regime, else 100% long `GLD`. Nothing is borrowed. The cash earns the bill rate.
- **Parameters:** `window: 126`, the parent's value, for all three means. It isn't tuned. `one` and `half` only identify the ticker and give its side, as in the parent.
- **Benchmark:** `GLD` bought and held, as in the parent.

Each ticker reads the regime on its own bars, as in the parent. In a week when the two readings differ, the book can hold half in each or nothing.

## The result expected, and what refutes it

The comparisons use each member's record from the same family run. Expected: a Sharpe ratio above those of `GLD` and the parent, a mean excess over `GLD` above 0, and a DSR of at least 0.95 over seven trials.

The thesis is refuted if any of these is true:

- The net Sharpe ratio isn't above that of `GLD`.
- The net Sharpe ratio isn't above that of `gold-dollar-trend-long-dollar`. Then the yield condition didn't help.
- The mean excess over `GLD` is 0 or less.
- In the periods when this rule holds gold and the parent is short the euro, `GLD` earns no more than the parent does.
