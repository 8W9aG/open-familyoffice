# Metal ETFs held in fixed slots from a stretch below their mean to its return, in an uptrend only

Draw `draw-1212181840`: a revise draw for a weekly strategy in the commodities market, of `metals-etf-stretch-band-uptrend`. It is the fifth trial of the family `metals-etf-weekly-reversal`. This thesis was written before any test.

## The claim

The parent rule's costs come partly from trades that earn nothing. With equal weights, each time that a second metal opens or closes its band, the rule resizes the metal that it already holds. It sells half of that position, or buys it back, and pays the spread for no change in the bet on that metal. A fixed slot of a third of capital for each metal removes those trades. Each position is then bought once when its band opens and sold once when it closes. So the cost for each unit of exposure falls, and the return after costs for each unit of exposure rises.

## What failed before

- `metals-etf-weekly-reversal` held the one of GLD, SLV and DBB that fell most over 5 days. It bought into long bear markets and lost, before costs too.
- `metals-etf-weekly-reversal-uptrend` added a 200-day trend filter. Costs took 127% of the return before costs.
- `metals-etf-weekly-shock-uptrend` bought only z-scores of the 5-day return below −1.5. Costs fell, but the return before costs fell more. Sharpe −0.08, rejected.
- `metals-etf-stretch-band-uptrend` held each stretched metal until its price was back at its 20-day mean. Its return before costs, about 5% a year, is the largest in the family. But costs came to about 3.3% a year and took 54% of its Sharpe ratio before costs, and it earned +1.9% a year against bills' 1.8%. Sharpe +0.06, rejected. Its in-market excess over the benchmark was +0.002% a period, about zero.
- That rule weighted the held metals equally. So a lone metal took all the capital, and it was cut to a half or a third whenever another metal's band opened. The parent's write-up did not measure these resizing trades. This revision removes them. It does not change which metal is held or when.

## The mechanism

The mechanism of the family is unchanged. Short-term reversal is pay for liquidity (Lehmann 1990; Kang, Rouwenhorst and Tang 2020). A seller who must sell fast pushes the price below its value, and the buyer is paid when the price recovers. The trade is complete when the price is back at its recent mean. In a bear market a large fall is more often news, so the 200-day filter skips those. The losers are impatient sellers in a rising market.

The change is to the cost side. A spread is paid on each change in a position, and a resize of a held metal changes it with no new information. A fixed slot keeps the size of each bet the same from its open to its close.

## The sources

- Kang, W., Rouwenhorst, K. G. and Tang, K. (2020). A Tale of Two Premiums: The Role of Hedgers and Speculators in Commodity Futures Markets. *Journal of Finance* 75(1), pp. 377–417. Its working paper's data run from 1994-01-02 to 2014-11-01, as the family's write-ups record. Published in 2020. The run splits at the sample end, 2014-11-01, as the family's did.
- Lehmann, B. N. (1990). Fads, martingales, and market efficiency. *The Quarterly Journal of Economics* 105(1). Reviewed in `docs/literature/weekly-reversal-lehmann.md`.
- Connors, L. and Alvarez, C., *Short Term Trading Strategies That Work*: buy pullbacks above the 200-day mean and sell on the recovery. Open as literature issue #1772. It states no dates, so it gives no split.

## What the dependency graph says

As for the parent: `docs/tickers/GLD.md` section 4 says that the latest build has no usable edge into GLD, and SLV and DBB have no report. GLD's daily return has an autocorrelation of −0.019 at lag 1, against a standard error of 0.013, so a plain linear reversal is weak in GLD. The thesis uses no graph edge.

## The exact rule

- Tickers: GLD, SLV and DBB.
- Position: `band(0 − zscore(price, 20), open 1.5, close 0, window 20)`, as in the parent. The long side opens when the price is more than 1.5 standard deviations below its 20-day mean. It closes when the price is back at or above the mean, or 20 bars after the last bar past the open line.
- Hold every ticker whose band is long and whose price is above the mean of its last 200 prices. Hold bills in the rest.
- Sizing: equal weights, long, with `cap: 0.3333`. So each held metal takes a third of capital, whether one, two or three are held. The rest earns the bill rate. This is the only change from the parent.
- The strategy acts once a week.
- Parameters: all as in the parent. The cap of a third is 1/N for three tickers, so no value is chosen. No other value is tried.
- Benchmark: the default, 1/N of the three held long.

## The result expected, and what refutes it

Expected: the time in the market stays at the parent's 22.3%, because the signal is the same. The mean gross exposure falls from the parent's 22.2% to about 8% to 10%. The costs fall by more than the exposure falls, so the costs for each unit of mean gross exposure are lower than the parent's (69.6% / 0.222, about 3.1). The share of the Sharpe ratio before costs that the costs take falls below the parent's 54%. The Sharpe ratio after costs is above the parent's +0.06. The return a year is near bills', because the unit holds little risk. It will earn much less than 1/N, so the verdict will very likely stay rejected.

Refuted if the costs for each unit of mean gross exposure are not at least a fifth lower than the parent's, which would say that the resizing trades were not a material part of the costs. It is also refuted if the Sharpe ratio after costs is at or below the parent's +0.06.
