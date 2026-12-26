# Metal ETFs bought at a stretch below their mean and held for a quarter in an uptrend

Draw `draw-1226202721`: a revise draw for a weekly strategy in the commodities market. It revises `metals-etf-weekly-reversal`. This thesis was written before any test of this rule.

## The claim

In an uptrend, a large fall below the 20-day mean is a good time to buy a metal ETF, but the return to that mean is a bad time to sell it. A metal bought at a stretch, and then held for a quarter while its uptrend lasts, earns more after costs than one sold as soon as it is back at its mean.

## What failed before

- `metals-etf-weekly-reversal` held the one of GLD, SLV and DBB that fell most over 5 days. It bought into long bear markets and lost before costs too.
- `metals-etf-weekly-reversal-uptrend` added a 200-day trend filter. The return before costs became positive, and weekly trades took all of it.
- `metals-etf-weekly-shock-uptrend` bought only after large falls. It traded less, but it earned less before costs too.
- `metals-etf-stretch-band-uptrend`, `metals-etf-stretch-band-slots` and `metals-etf-stretch-band-shared` held each stretched metal until it was back at its 20-day mean. The slots unit is the family's best, at a Sharpe ratio of +0.19 in its record of 2026-12-18. Its write-up found that its costs came from opening and closing positions, not from resizing them. It held a mean gross exposure of only 10%, so it earned near to bills.

So the family has two faults left. Each entry pays for one short holding period, and the capital is in bills most of the time. This revision changes only the exit, which bears on both.

## The mechanism

The entry is the family's: short-term reversal is pay for liquidity (Lehmann 1990; Kang, Rouwenhorst and Tang 2020). A seller who must sell fast pushes the price below its value, and the buyer is paid when the price recovers. The 200-day filter skips falls in a bear market, which are more often news.

The holding is new. A metal above its 200-day mean is in a trend, and trends in commodities have gone on for up to a year (Moskowitz, Ooi and Pedersen 2012, reviewed in `docs/literature/time-series-momentum.md`). They pay the buyer who takes risk from hedgers, and they come from investors who react slowly to news. The rebound pays for the entry, and the trend then pays for the holding. One round trip is spread over a quarter, not a few weeks. The losers are the impatient sellers in a rising market.

**This idea carries hindsight.** It comes from the family's own results on the same prices, and the metals rose strongly in 2024 and 2025, which any longer holding catches. So it counts as a further trial in the family, and a gain over the earlier units is partly a gain from more exposure. The tests below separate the two.

## The sources

- Kang, W., Rouwenhorst, K. G. and Tang, K. (2020). A Tale of Two Premiums: The Role of Hedgers and Speculators in Commodity Futures Markets. *Journal of Finance* 75(1), pp. 377–417. Its working paper's data run from 1994-01-02 to 2014-11-01, as the family's write-ups record. The run splits at the sample end, 2014-11-01, as the family's did.
- Lehmann, B. N. (1990). Fads, martingales, and market efficiency. *The Quarterly Journal of Economics* 105(1). Reviewed in `docs/literature/weekly-reversal-lehmann.md`.
- Moskowitz, T. J., Ooi, Y. H. and Pedersen, L. H. (2012), on time-series momentum. Reviewed in `docs/literature/time-series-momentum.md`.
- Connors, L. and Alvarez, C., *Short Term Trading Strategies That Work*: buy pullbacks above the 200-day mean. Open as literature issue #1772.

## What the dependency graph says

`docs/tickers/GLD.md` section 4, with data through 2026-12-10, says that the latest build has no usable edge into GLD. SLV and DBB have no report. GLD's daily return has an autocorrelation of −0.019 at lag 1, against a standard error of 0.013, so a plain linear reversal is weak in GLD. The thesis uses no graph edge.

## The exact rule

- Tickers: GLD, SLV and DBB.
- Hold a ticker when both are true:
  - the lowest value of `zscore(price, 20)` over its last 63 bars is below −1.5, so it was stretched in the last quarter;
  - its price is above the mean of its last 200 prices.
- Sizing: equal weights, long, with `cap: 0.3333`, as in `metals-etf-stretch-band-slots`. So each held metal takes a third of capital, and the rest earns the bill rate.
- The strategy acts once a week.
- Parameters: the stretch of 20 bars, the line of 1.5, the trend of 200 bars and the cap are the family's. The hold of 63 bars is one quarter of trading days. No other value is tried.
- Benchmark: the default, 1/N of the three held long.

## The result expected, and what refutes it

Expected: a mean gross exposure of 25% to 40%, against the slots unit's 10%. Costs for each unit of mean gross exposure less than half the slots unit's 3.29. A Sharpe ratio after costs of +0.25 to +0.40, near the benchmark's +0.35, with a much smaller drawdown. The deflated Sharpe ratio will very likely stay below the harness's level, so the verdict will likely stay rejected.

Refuted if any of these is true:

- The Sharpe ratio after costs is at or below that of `metals-etf-stretch-band-slots` on the same data.
- The costs for each unit of mean gross exposure are not at least halved.
- The exposure null puts the unit at or below the 50th percentile of random holdings with the same exposure. Then the gain is from more exposure to rising metals, and not from the time of entry or the trend.
