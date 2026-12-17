# Commodity futures against last week's move

## The claim

Among the sixteen registered commodity futures, those that rose most against the others in one week earn less than the others in the next week, and those that fell most earn more. So a book that weights each future by minus its last week's return less the mean of the sixteen earns more than bills after costs.

## The mechanism

Lo and MacKinlay (1990) give two sources of profit for this weekly contrarian book. One is overreaction: a future's own return reverses. The other is cross-autocorrelation: one future's return predicts another's next week, for example when news reaches the energy complex before the grains or the softs. In weekly US stock returns, each gave about half of the profit.

In commodity futures, the plausible cause is liquidity provision. Hedgers, such as producers, and index funds, which roll on fixed days, trade large amounts at times that they do not choose for price. They move the price away from its value for a few days. A trader who takes the other side earns the return when the price comes back. Who loses: the traders who must trade now and pay for immediacy, that is, hedgers under time pressure and index investors who roll on known days.

## The sources

- **Main source:** Lo and MacKinlay (1990), "When are contrarian profits due to stock market overreaction?" (`docs/literature/contrarian-profits-overreaction.md`). Its sample ends on 31 December 1987, and the journal version was published in 1990. The rule is its weight, $w_{it} = -\frac{1}{N}(R_{i,t-1} - R_{m,t-1})$, at lag 1, moved from stocks to futures. The paper did not test futures, so all of this unit's sample is out of its sample.
- **Also:** Lehmann (1990), "Fads, martingales, and market efficiency" (`docs/literature/weekly-reversal-lehmann.md`), which found weekly reversal in US stocks from 1962 to 1986.
- **Related units:** `indexed-commodities-daily-reversal` held all fourteen index futures against the sign of their summed daily return, a time-series bet on the whole complex, and was rejected. `commodity-hedgers-weekly-trades` sorted eight futures by the hedgers' weekly trades from COT reports, and was rejected. This unit is cross-sectional, reads only prices, and is weekly. No registered unit sorts commodity futures on last week's return.
- This unattended run read no outside page. So no other source is cited.

## What the dependency graph says

The thesis rests on no graph edge. The draw's suggested edges (into `6E`, `MGC` and `HE`) are pairwise leads at lags of one to five days, not a cross-sectional reversal. Section 4 of the ticker reports that exist for these futures gives each one's own autocorrelation of daily returns at lag 5. It is near zero in each: `CL` −0.008, `HO` −0.013, `ZC` −0.014, `SB` −0.020, and `PL` −0.044 (standard error 0.012 each). So the reports find little own reversal over a week. That disagrees with the overreaction half of the mechanism. The reports do not measure the cross-autocorrelations, the other half. The other eleven futures have no report.

## The exact rule

- Tickers: the sixteen registered commodity futures, `CL`, `NG`, `HO`, `GC`, `SI`, `HG`, `PL`, `ZC`, `ZW`, `ZS`, `LE`, `HE`, `KC`, `SB`, `CT` and `CC`, from Yahoo's continuous front months, back-adjusted at each future's stated last trading day (#2836).
- Each week, score each future by minus its return over the last 5 weekday bars: `difference(value(zero), return(price(weekdays), week))`, with `week: 5`.
- Sizing: `weights: score`, `side: long_short`. Each future's weight is its score's distance from the mean of the sixteen, half the gross long and half short. This is Lo and MacKinlay's weight, scaled to a gross of 1.
- Parameters: `week: 5` is the paper's lag of one week. No value was searched.
- Benchmark: cash (the three-month bill rate), because the book is long-short.

## The result expected, and what refutes it

Expected: a small profit before costs at most, and likely a loss after costs. The reports' own autocorrelations are near zero, so only cross-effects could pay. A weekly book that turns over most of its weight each week pays a spread on every future each week, and the harness estimates the spread of Yahoo's futures from their daily ranges, which charges a lot.

Refuted if the net Sharpe ratio is not above zero, or if the rule fails the deflated Sharpe ratio. Lo and MacKinlay's sample ends in 1987, before this unit's data start, so all of the backtest is after the source.
