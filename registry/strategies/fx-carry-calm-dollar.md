# G10 currency carry, held only while the dollar is calm

Draw `draw-1212153601`: an explore draw for a monthly strategy in the fx market. This thesis was written before any test.

## In brief

- **Claim:** Carry loses when FX volatility rises, so hold the carry book only while the dollar is calm.
- **Rule:** Each month, while the dollar index's 21-day volatility is below its 252-day median, hold the two highest-carry dollar pairs long and the two lowest short, else bills.
- **Result:** Sharpe +0.16 against the seven pairs' +0.13 from 2007 to 2026, with a drawdown of 21% against 14%; rejected.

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

## The result

The harness says **rejected**. Run on 2007-02-02 to 2026-12-11, 5,169 daily periods, with each pair's carry, quoted spread and IBKR's FX commission. DTWEXBGS starts in January 2006, and the gate needs 21 + 252 of its values, so the run starts in February 2007.

| Metric | Strategy, net | Buy and hold |
| --- | --- | --- |
| A year | +2.3% | +2.1% |
| Volatility | 4.7% | 4.1% |
| Sharpe ratio | +0.17 | +0.14 |
| Max drawdown | -20.4% | -13.9% |

Bills earned +1.6% a year over the run.

- The deflated Sharpe ratio is 0.78, against the level 0.95, over 1 trial. StepM doesn't reject zero alpha. The FF5 and momentum alpha is not significant.
- The book was in the market 52% of the days, near the half that a median gate gives. Its in-market periods don't pass the pool test: the null's p-value is 0.11 against 0.05.
- **Against the ungated book:** on the same span from 2007-02-02, `g10-fx-carry`'s record has a net Sharpe ratio of +0.07 and +1.8% a year. I calculated this from its record's daily returns less the bills, the way that the harness's Sharpe ratio gives +0.17 for this unit. The gate raised the Sharpe ratio by about 0.10. The ungated book rebalances each quarter, not each month, so the gate isn't the only difference.
- **2008.** The book lost 4.7% in 2008, against 18.2% for the ungated book and 20.4% for `g10-fx-carry-high-vix`. It missed most of the crash, as the thesis expected. It also missed most of the recovery: it made 3.0% in 2009, against 16.4% for the ungated book.
- **Its bad years** are 2013 (-6.9%), 2017 (-6.5%) and 2014 (-3.4%). Those losses came in calm months, so the gate didn't help there. Most of the gain came from 2023 to 2026, at +9% to +13% a year, when US rates were the highest of the seven and the dollar was calm.
- **After the source**, whose sample ends in August 2009: before the split, 666 periods have a Sharpe ratio of -0.34, against the benchmark's +0.33. After it, 4,503 periods have a Sharpe ratio of +0.62, against the benchmark's +0.63, with a mean excess just above 0. So the gated book did no better than the seven pairs bought and held after the source's date. (These out-of-sample Sharpe ratios are on a different basis from the table's.)
- Costs are 2.9% of capital over the run. The book was held in 28 spells, so the gate changed state far less often than each month.

**The thesis held on its own terms, but the harness rejects the unit.** The net Sharpe ratio is above 0 and above the ungated book's on the same span, as the thesis said. But the margin over buying and holding the seven pairs is 0.04, and the DSR is 0.78. After the paper's sample, the gated book did the same as the benchmark. The gate cut the 2008 crash as the paper's result says, but it lost the recovery after the crash too. That is the cost that `g10-fx-carry-high-vix`'s write-up found from the other side.

## What it had to do without

- **Global FX volatility.** The rule reads the volatility of one dollar index, not the average across currencies that the paper uses. The grammar has no operator that averages a measure across tickers.
- **Innovations.** The paper prices unexpected rises in volatility. The rule reads the level against its own past year.
- **Seven pairs.** The paper sorts 48 currencies, or 15 developed ones, into five portfolios. Here the top two and bottom two of seven are held, so one pair is a quarter of the book.
- **Monthly rates.** The carry ranking reads OECD 3-month rates, which are monthly averages published late.

## Literature

The source has a page, `docs/literature/carry-fx-volatility.md`, so no literature issue was opened.

## Rerun with a spread in every month (2026-12-27, #1358)

Yahoo's daily bars of a currency pair have no high or low after 2010-08-03, so the harness can't estimate a spread from them. The registry's quoted spreads held only from 2024. So each fill of a pair from 2010-09 to 2023-12 paid no spread. The quoted spreads now hold from 2010-09-01 (`registry/README.md`, `spread`). Only a fill before that date still pays an estimate from the bars' ranges, so an older remark here on estimated spreads up to 2024 holds only up to 2010-08. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +2.34% | +2.33% |
| Sharpe ratio, net | +0.177 | +0.174 |
| Maximum drawdown | -20.4% | -20.5% |
| Costs, of capital | 2.8% | 3.2% |
| Deflated Sharpe ratio | 0.770 | 0.765 |

The verdict does not change.
