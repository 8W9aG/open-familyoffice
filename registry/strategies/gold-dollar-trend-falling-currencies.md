# Gold, or short only the falling currencies when gold falls and the dollar rises

Draw `draw-1223070027`: a revise draw for a weekly strategy in the currency market, revising `gold-dollar-trend-dollar-basket`. This thesis is committed before any test.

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
