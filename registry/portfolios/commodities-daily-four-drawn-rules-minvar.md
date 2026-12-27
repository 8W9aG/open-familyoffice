# Commodity futures, metal ETFs, high-yield bonds and football prices, under shrunk minimum variance, daily

Draw `draw-1218123514`: an explore draw for a daily portfolio in the commodities market. This thesis was written before any test.

The draw suggested `commodity-futures-restrictive-policy`, `football-odds-dispersion-named-books`, `hyg-equity-stale-exit` and `metals-etf-weekly-shock-uptrend`, with `shrunk_min_variance` weighting. The portfolio takes all four suggestions and the weighting as drawn. Two of the members are in the commodities market. The finest horizon of the members is daily (`football-odds-dispersion-named-books`), which is the draw's horizon. No portfolio holds any of the four. The mixed-portfolio harness runs price and betting sleeves as sleeves of one bankroll (#1709), so no member had to be dropped.

## In brief

- **Claim:** Commodity futures, metal ETFs, HYG and football prices, under shrunk minimum variance, beat the best of the four alone.
- **Rule:** Hold the four drawn strategies as sleeves of one bankroll, with Ledoit-Wolf shrunk minimum-variance weights over 252 dates, set again on each date.
- **Result:** Sharpe +0.23 and +3.1% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 16%; rejected.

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

## The result

The test: `scripts/backtest_portfolios.py --betting commodities-daily-four-drawn-rules-minvar`, through the mixed-portfolio harness (`mixed_portfolios.evaluate_mixed`). The store was the default portfolio store, with Yahoo's bars for the eight futures, GLD, SLV, DBB, HYG and SPY, FRED's `FEDFUNDS` and `DTB3`, and football-data's match tables for the twelve divisions. The run has 11,676 periods from 2000-10-03 to 2026-12-17: the union of the members' times, about 446 a year. It placed 856 bets and 838 trades. The benchmark is cash.

**Verdict label: rejected.** The thesis did not hold, by both of its tests.

| | Book (net) | `commodity-futures-restrictive-policy` | `football-odds-dispersion-named-books` | `hyg-equity-stale-exit` | `metals-etf-weekly-shock-uptrend` | Bills (`DTB3`) |
| --- | --- | --- | --- | --- | --- | --- |
| A year | +3.2% | +2.8% | +9.1% | +2.9% | +1.1% | +1.9% |
| Volatility | 5.8% | 7.7% | 8.2% | 8.9% | 7.1% | |
| Sharpe ratio over cash | +0.25 | +0.16 | +0.87 | +0.15 | −0.07 | |
| Max drawdown | −16.1% | −14.0% | −13.7% | −38.1% | −36.1% | 0% |
| Mean weight | | 0.09 | 0.34 | 0.28 | 0.29 | |

The members' columns are their sleeves on the book's calendar, from the record's `members` series, with the Sharpe ratio a period times the square root of 446. The record gives a Sharpe ratio over cash a period of +0.0118 for the book and +0.0414 for the football sleeve.

- **Against the best member.** The book's Sharpe ratio over cash, +0.25, is far below the football sleeve's, +0.87. This is the first refutation that the thesis named. The football sleeve gives 74% of the book's return contributions in the record, but holds only a third of the book.
- **The deflated Sharpe ratio** is 0.903 against the level 0.95, over 1 trial. This is the second refutation. StepM does not reject zero alpha.
- **The sleeves are not correlated.** The correlations of the sleeves' excess returns are between −0.001 and +0.063. The football sleeve's correlation with each price sleeve is 0 to three decimal places. So the diversification that the mechanism named is there.
- **Minimum variance does not read means, so it did not find the edge.** The four sleeves have volatilities of 7% to 9%, so the weighting spread the book across them. The metals sleeve, whose Sharpe ratio is below 0, got 29% of the book. The futures sleeve got only 9%, because it holds bills most of the time. This is the result that the thesis expected, and it is the failure that DeMiguel, Garlappi and Uppal (2009) describe from the other side: with equal volatilities, minimum variance is close to 1/N, and 1/N of one good sleeve and three poor ones is a poor book.
- **Other checks.** The look-ahead oracle and the position check pass (mean gross exposure 17.5%). The excess over cash after costs and tax is above 0 (0.000033 a period). The maximum drawdown, 16.1%, is under the cap of 50%. The football sleeve's own checks are as in its record: its log and Brier scores are worse than the closing odds', its closing line value is +10.0% with 88% of bets beating the closing line, and its return per unit staked is +22.0%, against −8.0% for price-matched random bets.
- **After the source.** The spec has no `source`, because no source tests this combination. Each member's after-source check is in its own record.

### A first run with a missing series

The first run of this spec used a store that had no `fred/FEDFUNDS`. `--pull` has no effect with `--betting`, and a price sleeve whose series is missing gives no error. So in that run the `commodity-futures-restrictive-policy` sleeve held bills for the whole sample, with a volatility of 0.18% a year. That run had DSR 0.948, and StepM rejected zero alpha. I pulled `FEDFUNDS` into the store and ran the spec again. The sleeve then matched its own record (Sharpe +0.16, volatility 7.7%, drawdown 14%). The record above is from the second run. Both faults are #3527.

## What it had to do without

- The members were taken as drawn, and their summaries were read before the thesis was written, so the book is not a blind test of them.
- The football sleeve uses football-data's named bookmakers' odds, which give no time for each quote (see its own `wanted`).
- The futures sleeve uses Yahoo's continuous front months, with their roll jumps (#464).
- No 1/N run of the same four sleeves was made, so the table does not show how much the weighting cost against equal weights.

## Literature

Each source that the thesis cites already has a page in `docs/literature/` or an issue: Ledoit and Wolf (2004), Jagannathan and Ma (2003) and DeMiguel, Garlappi and Uppal (2009) in `docs/literature/`, Jensen, Johnson and Mercer (2000) #1957, Kang, Rouwenhorst and Tang (2020) #1107, Kwan (1996) #1483 and Kaunitz, Zhong and Kreiner (2017) #67. No new literature issue was opened.

**Note, 2026-12-23 (#3970): the check "excess after costs and tax" is now after tax.** Before, the harness took no tax off a pool of mixed kinds of strategy, although the check's name said so. The monthly gap over bills falls from 0.0692 to 0.0145, and its one-sided p-value rises from 0.11 to 0.40. The check failed before too. The verdict is still "rejected". The returns in the record and in the text above stay before tax.

## Rerun with a registered spread (2026-12-27, #4485)

This portfolio holds, through its members, `DBB`, which had no registered spread. So each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2024-01-01 it now pays 5 bp. Before that date the estimate stays (`registry/README.md`, `spread`). Both runs end on the same bar. The earlier run is of 2026-12-18, before the harness charged price impact (#3492). So the difference also holds that and other later changes to the harness.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +3.04% | +3.05% |
| Sharpe ratio, net | +0.225 | +0.227 |
| Maximum drawdown | -16.3% | -16.3% |
| Deflated Sharpe ratio | 0.876 | 0.877 |

The verdict does not change.
