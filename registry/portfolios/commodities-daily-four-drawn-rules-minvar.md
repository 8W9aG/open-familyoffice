# Commodity futures, metal ETFs, high-yield bonds and football prices, under shrunk minimum variance, daily

Draw `draw-1218123514`: an explore draw for a daily portfolio in the commodities market. This thesis was written before any test.

The draw suggested `commodity-futures-restrictive-policy`, `football-odds-dispersion-named-books`, `hyg-equity-stale-exit` and `metals-etf-weekly-shock-uptrend`, with `shrunk_min_variance` weighting. The portfolio takes all four suggestions and the weighting as drawn. Two of the members are in the commodities market. The finest horizon of the members is daily (`football-odds-dispersion-named-books`), which is the draw's horizon. No portfolio holds any of the four. The mixed-portfolio harness runs price and betting sleeves as sleeves of one bankroll (#1709), so no member had to be dropped.

## The members

- `commodity-futures-restrictive-policy` (quarterly): eight CME commodity futures (CL, ZC, ZW, ZS, LE, GC, SI, HG) in equal shares while the effective fed funds rate is more than 0.125 points above its value 12 months before, else bills. Its record is rejected (Sharpe +0.16 from 2000 to 2026).
- `metals-etf-weekly-shock-uptrend` (weekly): the one of GLD, SLV and DBB whose 5-day return has the lowest z-score over 63 days, when that z-score is below −1.5 and the ETF is above its 200-day mean, else bills. Its record is rejected (Sharpe −0.08 from 2005 to 2026).
- `hyg-equity-stale-exit` (weekly): HYG, except bills when SPY fell more than 2% over 5 days and HYG fell less than 1%. Its record is rejected (Sharpe +0.18 from 2007 to 2026).
- `football-odds-dispersion-named-books` (daily): one unit, 1% of the bankroll, at the best named bookmaker's odds when they are above 1 over the consensus probability less 0.05, in twelve divisions. Its record is paper trade (Sharpe +0.96 and +10.9% a year from 2005 to 2026).

I read these four summaries before writing the thesis, so the book is not a blind test of its members.

## The claim

With long-only minimum-variance weights on the Ledoit–Wolf shrunk covariance of the sleeves' excess returns, the four sleeves give a book whose Sharpe ratio over cash is higher than the best member's sleeve on the same calendar.

## The mechanism

- **Four different sources of return.** The futures sleeve follows Fed policy and commodity demand. The metals sleeve buys short-term falls in metals. The HYG sleeve holds credit risk. The football sleeve earns from bookmakers' stale prices, which have no relation to financial markets. So the correlations of the sleeves should be near 0, and the football sleeve's correlation with the others should be 0.
- **Many sleeves are in bills much of the time.** The futures sleeve and the metals sleeve hold bills most of the time. While a sleeve holds bills, its excess return has no spread, and the harness gives it weight 0. So the weighting acts in part as a clock: the bankroll goes to the sleeves that are in the market.
- **Minimum variance gives the most to the sleeve of lowest variance.** If the sleeves' Sharpe ratios were about equal and their correlations near 0, the minimum-variance book would have a Sharpe ratio above each sleeve's. The shrinkage towards constant correlation keeps the estimate stable (Ledoit and Wolf 2004). The long-only constraint acts as a further shrinkage (Jagannathan and Ma 2003).

Who loses: the bookmakers whose prices are stale, the holders of HYG who stay in while its price has not yet followed stocks, and the sellers of metals after a large fall. The portfolio adds no edge of its own. It can only spread risk.

## The sources

- Ledoit and Wolf (2004), "Honey, I shrunk the sample covariance matrix", reviewed in `docs/literature/honey-shrunk-covariance.md`: the constant-correlation shrinkage target.
- Jagannathan and Ma (2003), reviewed in `docs/literature/jagannathan-ma-constraints.md`: the long-only constraint.
- DeMiguel, Garlappi and Uppal (2009), reviewed in `docs/literature/optimal-versus-naive-diversification.md`: estimated weights often do not beat 1/N out of sample.
- The members' sources, as each member's spec gives them: Jensen, Johnson and Mercer (2000) (#1957), Kang, Rouwenhorst and Tang (2020) (#1107), Kwan (1996) (#1483) and Kaunitz, Zhong and Kreiner (2017) (#67, closed).

The weighting's sources do not test this combination, so they give no sample end for it. The spec has no `source`, and there is no `after the source` split. Each member's own after-source check is in its record.

## What the dependency graph says

Nothing that the rule uses. Section 4 of `docs/tickers/GLD.md` says that the latest build has no usable edge into `GLD`. The football sleeve bets on divisions, which have match rows and no daily bars, so the graph has no edge into them. The thesis uses no edge.

## The exact rule

- Holdings: the four members above, each run by its own spec.
- Weighting: `shrunk_min_variance`, `window: 252` dates, the window of the registry's other mixed portfolio under this weighting (`bonds-weekly-hedging-pressure-relegation-minvar`), fixed before the test. A sleeve with no spread in the window gets weight 0.
- Horizon: daily, the finest of the members'. The weights are set again on each date of the book's calendar.
- The calendar is every date on which a member has a return. On other dates a sleeve earns the bill rate, as the mixed-portfolio harness does.
- The harness's defaults for the venue, the tax regime and the bill rate. The benchmark is cash.

## The result expected, and what refutes it

Expected: the HYG sleeve is in the market almost all the time, and the football sleeve bets on most match dates, so these two hold most of the book. Of these, the football sleeve has the higher Sharpe ratio. Minimum variance does not read means, so it will give the HYG sleeve a large weight when its variance is the lower of the two. I expect the book's Sharpe ratio over cash to be below the football sleeve's, and the book to be rejected or paper trade.

Refuted if the book's Sharpe ratio over cash is not above the best member's on the same calendar, or if the deflated Sharpe ratio is below 0.95.
