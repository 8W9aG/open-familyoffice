# G10 currency carry, held only while the dollar is calm

Draw `draw-1212153601`: an explore draw for a monthly strategy in the fx market. This thesis was written before any test.

## The claim

Carry loses when FX volatility rises, so hold the carry book only while FX volatility is low. At the start of each month, hold the two highest-carry dollar pairs long and the two lowest short, but only while the broad dollar index's volatility over the last 21 days is below its median of the last 252 days. Otherwise, hold bills. The gated book has a higher net Sharpe ratio than the same carry book held with no gate.

## The mechanism

High-rate currencies earn more than low-rate ones because they fall when global FX volatility rises, and low-rate currencies such as JPY and CHF then gain. Carry traders are leveraged, so a rise in volatility makes them cut their positions, and their sales push the high-rate currencies down further. Volatility clusters: a month of high FX volatility is often followed by another. So a book that steps out of carry while FX volatility is high misses part of the crash months, and keeps the premium of the calm months. Who loses: the leveraged carry traders who hold through the volatile months and must unwind at bad prices.

The risk is the opposite one: the premium may be paid mostly after the volatile months, when few traders still hold the trade. `g10-fx-carry-high-vix` held carry only after the VIX was high and lost 20% in 2008. This thesis tests the other side of that gate, on an FX measure of volatility in place of the equity VIX.

## The sources

- Menkhoff, Sarno, Schmeling and Schrimpf (2012), "Carry trades and global foreign exchange volatility", *Journal of Finance* 67(2), pp. 681–718 (`docs/literature/carry-fx-volatility.md`). Their global FX volatility is the average absolute daily return across currencies against the dollar, averaged over the month. They find that high-rate currencies do badly in months of unexpected rises in global FX volatility, and that this factor explains "more than 90%" of the spread across five carry portfolios. Their data run from November 1983 to August 2009. Sample end: August 2009. Published: April 2012.
- `g10-fx-carry`: the same carry ranking on the same seven pairs, quarterly and with no gate. Rejected.
- `g10-fx-carry-high-vix`: the same carry book, monthly, held only while the VIX was above its 252-day median. Rejected, with its main loss in 2008. Its write-up concludes that the paper finding "carry loses in weeks when the VIX rises" is the stronger one.
- `aud-calm-filter` and `yen-calm-filter`: single carry currencies held only while the VIX was low. Rejected. They held one leg, not the long-short book, and gated on equity volatility.

## Proxies

- **Global FX volatility.** The paper averages absolute returns across 48 currencies. The grammar can't average a measure across tickers, so the rule reads the volatility of FRED's nominal broad dollar index (DTWEXBGS), a trade-weighted average of the dollar against 26 currencies. Its volatility is the volatility of the dollar factor, which is most of the common part of currencies' moves against the dollar. The paper's measure also holds the part of each currency's move that the dollar factor doesn't, so the proxy misses volatility that stays in a few currencies.
- **Unexpected rises.** The paper prices innovations, AR(1) residuals fitted on the full sample, which no rule can read at the time. The rule reads the level against its own past year, so it steps out when volatility is high, not only when it rises.
- DTWEXBGS starts in January 2006, so the run starts in 2007, after a year of its values.

## What the dependency graph says

The graph's suggested edges for this draw are into CHFUSD and JPYUSD, from their own inverse pairs, the FRED exchange rates, the US three-month rate and micro gold. None comes from DTWEXBGS, and none bears on carry or on volatility. The thesis uses none of them. No ticker report covers the seven pairs or DTWEXBGS.

## The exact rule

- Tickers: AUDUSD, EURUSD, GBPUSD, NZDUSD, USDCAD, USDCHF, USDJPY, each with its quoted spread, its two short rates and IBKR's FX commission.
- Horizon: monthly, on daily bars.
- Score: `carry`, each pair's base 3-month rate less its quote 3-month rate, as known at the bar.
- Gate: `volatility(series(fred.DTWEXBGS), short) < median(volatility(series(fred.DTWEXBGS), short), long)`, with `short: 21` and `long: 252`, read on the index's own daily values as visible at the bar.
- Sizing: `side: long_short`, `top: 2`, equal weights.
- Benchmark: the default buy-and-hold.
- Source split: the sample ends in August 2009, so the out-of-sample check splits there.

## The result expected, and what refutes it

Expected: a net Sharpe ratio above 0, and above the ungated `g10-fx-carry` book's net Sharpe ratio over the same span, with the book in bills about half the months. The 2008 loss is expected to be smaller than `g10-fx-carry-high-vix`'s 20%, since the dollar's volatility rose from August 2008, before the worst of the unwind in October.

Refuted if the net Sharpe ratio is at or below 0, or at or below the net Sharpe ratio of `g10-fx-carry` over the same span.
