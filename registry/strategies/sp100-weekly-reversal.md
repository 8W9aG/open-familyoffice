# Weekly reversal across S&P 100 stocks

Draw `draw-1209125749`: an explore draw for a weekly strategy in the equities market. This thesis was written before any test.

## In brief

- **Claim:** S&P 100 stocks that lagged the others last week beat them this week, and last week's leaders lag.
- **Rule:** Each Monday, go long last week's losers and short its winners, weighted by distance from the mean return.
- **Result:** −43.1% a year against bills' +1.5% a year from 2008 to 2026, with a drawdown of 100%; rejected.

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

## The result

`scripts/backtest.py sp100-weekly-reversal` ran it on daily bars from 2008-12-09 to 2026-12-08, 4,527 periods (`backtests/sp100-weekly-reversal.json`). The verdict is **rejected**.

| Measure | The strategy, net | Bills |
| --- | --- | --- |
| Return a year | −45.0% | +1.5% |
| Volatility a year | 16.6% | |
| Sharpe ratio | −3.59 | |
| Maximum drawdown | −100.0% | |

- **Before costs, the reversal is there, but it is small.** The harness's speed check finds that costs take 2,506% of the Sharpe ratio before costs. So the summed returns before costs are about +0.44 over 18 years, near +2.4% a year. The summed costs are about 10.9, near 61% a year. This is the sum of each period's cost as a share of that period's capital.
- **Turnover is the cause.** The mean turnover is 0.29 of the book each day, so about 1.5 of the book each week. Each Monday nearly the whole book is replaced, as Lehmann's three dollars a week for each dollar long predicts.
- **The costs change over time.** From 2009 to 2012 the book lost 28% to 34% a year. There, each stock pays half the spread estimated from its daily range, which is far above its real spread. From 2013 the S&P 100 pays the SEC's 2013 quoted spread, about 2.5 bp, and the loss fell to 18% in 2013. After that it grew to more than 50% a year. The capital had shrunk, and IBKR's minimum fee of USD 1 for each order then took a larger share of it. The book has about 100 orders each week, so the minimum is about 5% a year of USD 100,000, and ten times that of USD 10,000.
- **The checks.** The deflated Sharpe ratio is 0.000 over 1 trial, and StepM does not reject a zero alpha. The mean excess over bills after costs is −0.24% a period. The FF5 and momentum alpha is −0.60 a year with a standard error of 0.035. The market beta is 0.06.
- **After the source.** Lehmann's sample ends on 1986-12-31, so all 4,527 periods are after it. The mean excess after it is −0.24% a period, so the edge did not hold after the source's date, net of costs.

**The thesis is refuted** by its own test. The net excess over bills is far below zero, and the deflated Sharpe ratio fails. That matches the expectation. Before costs the sign of the reversal is still right among the largest US stocks, near +2.4% a year. That is far below Lehmann's 1.79% a week in all NYSE and AMEX stocks, and a rebalance of the whole book each week costs more than it earns.

## What it did without

- **No delisting returns.** The universe has today's members, the 39 former members still on Yahoo, and 17 delisted ones on Alpha Vantage. Sixteen former members have no prices, and on 2008-12-09 only 88 of about 100 members had prices. A reversal book buys the losers, so the missing delisted stocks are its worst cases. The result would be lower with them.
- **The spread before 2013 is an estimate from daily ranges**, which is too high for these stocks. One quoted spread holds for every month from 2013, so it is too low in March 2020 (#2363).
- **A capital of USD 100,000.** At this size, the USD 1 minimum fee for each of about 100 orders a week is a large cost. A larger book, or a rule that trades only the extreme deciles, would pay less of it. Either is a new trial in this family.
- **The borrow fee is a default** of 0.20% a year, not each stock's own rate.

## Literature issues

None opened. Lehmann (1990) has its review in `docs/literature/weekly-reversal-lehmann.md`, and Lo and MacKinlay (1990) in `docs/literature/contrarian-profits-overreaction.md`.

## Note, 2026-12-25: a purchase spends only the cash that the bar has

When the volume cap cut a sale, the purchase beside it still filled in full. So the run held more than its limit. Now the purchase waits for the sale (#4243). The rerun at the record's time also uses the units that remain after each cost (#4000). The Sharpe ratio goes from −3.62 to −5.10, and the largest drawdown stays at 100.0%. The verdict stays *rejected*. The book is almost empty at the end, so the flat fee of a trade decides this ratio. The size of the change has no meaning. The text above keeps the figures of the earlier run.

## The rerun of 2027-01-02

On 2027-01-02 the harness ran the rule again after a correction to short positions (#5170). A short now pays the whole of each payout. Before, it paid only what is left after the tax withheld from a holder, which is 85% of a US dividend. The verdict is still **rejected**. The return a year went from -42.75% to -43.08%, and the daily Sharpe ratio over bills went from -5.101 to -5.149. The figures above, other than those in the summary, are from earlier runs.
