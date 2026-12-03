# E-mini S&P 500 futures while large speculators lean long

## The claim

When the large speculators in E-mini S&P 500 futures hold a larger net long position than usual, as a share of open interest, the futures earn more in the weeks after. So each week, hold ES long while the large speculators' net position in the latest released Commitments of Traders report is above its mean over the last three years, and three-month bills while it is below. The book earns more per unit of risk than ES held throughout.

## The mechanism

Wang (2003) reports that large speculator sentiment in S&P 500 index futures is a price continuation indicator, and large hedger sentiment a contrary indicator. His reading is that large speculators, such as commodity trading advisers and hedge funds, have timing ability: they lean long before the index rises, and the hedgers, who take the other side to hedge stock portfolios, lean the other way. A rule that follows the speculators earns their timing, and it sits in bills through the spells when they lean short. The ones who lose are the hedgers, who pay for insurance, and the traders who buy into a market the informed speculators are leaving.

## The sources

- Wang, Changyun (2003), "Investor sentiment, market timing, and futures returns", *Applied Financial Economics* 13(12), pp. 891–898, DOI 10.1080/0960310032000129653 (RePEc's record). The publisher's page refused the fetch, so only the abstract was read: "large speculator sentiment is a price continuation indicator, whereas large hedger sentiment is a contrary indicator. Small trader sentiment hardly forecasts future market movements. Moreover, extreme large trader sentiments and the combination of extreme large trader sentiments tend to provide more reliable forecasts."
  - The abstract states no sample period, so the spec gives no sample end, only the publication year, 2003. The backtest is split there.
  - The abstract doesn't give the index's formula or the horizon in weeks. So the rule below is this unit's own reading of "sentiment", not the paper's exact index.
- Wang (2001), "Investor Sentiment and Return Predictability in Agricultural Futures Markets", *Journal of Futures Markets* 21(10), pp. 929–952, is the same line of work in agricultural futures. Not read.

## The exact rule

- Ticker: ES, the E-mini S&P 500 future, as Yahoo's continuous front month `ES=F`. It has unadjusted roll jumps (#464).
- Signal series: `cftc-cot` symbol `legacy.ES`, the legacy report on the E-mini S&P 500 (CFTC code 13874A): `noncomm_net` (the non-commercials', that is the large speculators', long less short) and `open_interest`, in contracts. Each report is read only from its release.
- Sentiment: `noncomm_net` over `open_interest`, the speculators' net position as a share of the market.
- Gate: the z-score of the sentiment over the last `window: 156` reports, three years, above `zero: 0`.
- Score: `price`; with one ticker it only marks ES as held.
- Horizon: weekly. The rule acts once a week and holds to the next rebalance.
- Sizing: long only, all in ES while the gate holds, else bills.
- Benchmark: the default, ES held long.

## The result expected, and what refutes it

Expected: a small edge. The rule is in the market about half the time, so its return a year is below that of ES held long, but its Sharpe ratio is above it, from the weeks it misses being the worse ones.

Refuted if the net Sharpe ratio is at or below that of ES held long, or if the deflated Sharpe ratio is below the harness's level. The legacy report on the E-mini starts in 1997 and the z-score needs three years, so almost all of the sample is after the source's publication in 2003; the `after the source` check reads that span.
