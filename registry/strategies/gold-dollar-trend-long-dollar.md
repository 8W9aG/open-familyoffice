# Gold, or the dollar when gold falls and the dollar rises

Draw `draw-1208220538`: a revise draw for a weekly strategy in the commodities market, revising `gold-dollar-trend-dxy`. This thesis is committed before any test.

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
