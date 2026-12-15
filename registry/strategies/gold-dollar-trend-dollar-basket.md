# Gold, or a basket of the dollar when gold falls and the dollar rises

Draw `draw-1215190933`: a revise draw for a weekly strategy in the currency market, revising `gold-dollar-trend-long-dollar`. This thesis is committed before any test.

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
