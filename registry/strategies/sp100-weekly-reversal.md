# Weekly reversal across S&P 100 stocks

Draw `draw-1209125749`: an explore draw for a weekly strategy in the equities market. This thesis was written before any test.

## The claim

Among large US stocks, the stocks that rose most relative to the others in one week fall back relative to them in the next week, and the stocks that fell most rise. So each week a book that is long last week's losers and short last week's winners, with each weight in proportion to the stock's distance from the mean return, earns more than bills after costs.

## The mechanism

Liquidity providers absorb the week's order imbalances. A stock that buyers or sellers pushed in one week moves back when the market makers who took the other side unwind it. The reversal is their pay for that service. Part of it is the bid-ask bounce, and part is overreaction to news that is specific to the company. The traders who lose to the rule are those who demand liquidity in a hurry: they buy after a rise and sell after a fall. Lo and MacKinlay (1990, `docs/literature/contrarian-profits-overreaction.md`) find that about half of a weekly contrarian profit comes from cross-effects between stocks, not from overreaction.

## The sources

- **The main source:** Lehmann, B. N. (1990). Fads, martingales, and market efficiency. *Quarterly Journal of Economics* 105(1), 1–28. Its review is `docs/literature/weekly-reversal-lehmann.md`, read from NBER Working Paper 2533 (March 1988). Its sample is NYSE and AMEX stocks from July 1962 to **December 1986**, so the sample end is 1986-12-31. The working paper was published in March 1988 and the journal article in 1990. The backtest splits at the sample end, so all of this run is after the source.
- Lo and MacKinlay (1990), `docs/literature/contrarian-profits-overreaction.md`, for the cross-effects.
- `docs/literature/trading-costs-anomalies.md` and `docs/literature/replicating-anomalies.md`: the monthly short-term reversal lives in small stocks and does not survive costs. That is the main reason to expect a refutation here.

## The exact rule

- **Universe:** graham-defensive's 157 tickers, the S&P 100 of 2026-11-29, the 39 former members still trading on Yahoo, and the 17 delisted former members from Alpha Vantage. A stock can be held only while `member(sp100)` is 1, as known then.
- **Horizon:** weekly. The harness acts at the first daily bar of each ISO week, normally Monday. It reads the bars to the Friday close and fills at the Monday close. So the signal skips one day before the fill. That is close to Lehmann's four-day signal, which skips the last day to avoid the bid-ask bounce.
- **Signal:** `score: -return(price, lookback)` with `lookback: 5` daily bars. That is the last five sessions' return, Friday to Friday, with the sign reversed. The expression is written as `difference(zero, return(price, lookback))`.
- **Sizing:** `weights: score` and `side: long_short`. Each member's weight is its score's distance from the members' mean, so it is minus its return less the mean return, as Lehmann's is. The long half and the short half are each 0.5 of the book, with no `top`. So every member is held, long or short.
- **Benchmark:** `cash`. The book has no net exposure, so bills are the comparison (#261).
- **Costs:** the harness's. S&P 100 stocks pay the SEC's 2013 quoted spread, about 2.5 bp, from 2013 on (#2302), and the estimate from daily ranges before that. The short half pays the borrow fee.

## The result expected, and what refutes it

Expected: a small positive gross return a year over bills, and a net return close to zero. The book turns over about three dollars a week for each dollar long. At 2.5 bp half a spread is about 1.25 bp a fill, so from 2013 the spread costs about 0.04% a week and the fees add more. Before 2013, the range estimate charges far more, so the net result before 2013 is probably negative. These are the 100 largest US stocks, where the monthly reversal is weakest.

Refuted if the net mean excess over bills is at or below zero, or if the deflated Sharpe ratio fails the harness's level. A positive result before costs and a negative one after them also refute it as a strategy.
