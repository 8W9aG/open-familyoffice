# Building Winning Algorithmic Trading Systems

**Citation.** Kevin J. Davey. *Building Winning Algorithmic Trading Systems: A Trader's Journey from Data Mining to Monte Carlo Simulation to Live Trading*. Wiley Trading series, John Wiley & Sons, Hoboken, New Jersey, 2014. ISBN 978-1-118-77898-2 (paperback), 978-1-118-77891-3 (PDF). The issue gave the publisher, year and subtitle as they are. The Library of Congress record in the book gives a shorter title, "Building algorithmic trading systems, + website", which is also the PDF's metadata title. The book's spreadsheets and code are at the publisher's site, `www.wiley.com/go/algotradingsystems`, which I didn't fetch. The author is a retail futures trader. The book gives no funding or tool disclosure, apart from its use of TradeStation.

**Status.** **Planned.** #425 builds strategies, and RQ5 asks how long to paper trade. The book's development process, its random baselines and its incubation bear on both. No code in the repo uses it yet.

**Read.** Read on 2026-11-29 from a PDF of the book, 284 pages, that the maintainer attached to the issue. I extracted the text with `pdftotext`, which lost the figures and the tables' layout. I read Chapters 3, 12, 13 and 14 in full. I read the parts of Chapters 7, 16, 18, 19 and 23 on the Monte Carlo method, sizing, the euro strategies, incubation and monitoring. I skimmed the contents and the other chapters. I didn't see the figures or the book's web site. The copy is not in the repo.

## Summary

**Claim.** A retail trader can build a strategy that works live by following a fixed process. Set goals first. Then test a little data, walk forward, simulate the trades, and watch the strategy on paper before trading it with money.

**Method.** The book follows one process, then applies it to two strategies on euro futures:

- **Goals (Chapter 9).** A written target for return and drawdown, which every later step tests against.
- **Limited testing (Chapter 12).** Test the entry and the exit apart, on one or two years of data chosen at random. With an optimizer, keep a strategy only if 70% or more of the parameter values do well, not just the best one.
- **Random baselines (Chapter 12).** The "monkey" tests replace the entry, the exit, or both, with random ones. They match the number of trades, the share of long trades and the time in a trade. Each runs 8,000 times. The strategy must beat 90% of the random runs, on net profit and on maximum drawdown.
- **Walk-forward (Chapter 13).** Optimise on an "in period", trade the best values on the next "out period", then step forward. The out period is 10% to 50% of the in period. Choosing the in and out periods is itself an optimisation. The book's remedy is to choose them on early data only, and confirm them once on later data.
- **Monte Carlo (Chapters 7, 14 and 19).** Resample the walk-forward trades with replacement, 2,500 times, for one year of trading. Read off the risk of ruin, the drawdown and the return over drawdown.
- **Incubation (Chapters 14 and 19).** Run the finished strategy on live data, with no money, before trading it. Then compare the incubation trades with the walk-forward trades.
- **Sizing and monitoring (Chapters 16, 20 and 23).** Fixed fractional sizing, $N = \lfloor x \cdot E / L \rfloor$, for equity $E$, the largest loss $L$ and a fraction $x$. Then a quitting point, and bands of one or two standard deviations around the expected equity.

**Findings, as the source reports them.**

| Result | Setting | Number |
| --- | --- | --- |
| Contest results, 2005 | World Cup Championship of Futures Trading, real money, a $15,000 start (Chapter 3) | Second place, 148% return, 42% maximum drawdown |
| Contest results, 2006 | The same | First place, 107% return, 40% maximum drawdown |
| Contest results, 2007 | The same, and a second account "crashed and burned" | Second place, 112% return, 50% maximum drawdown |
| The contest system | A breakout on the 48-bar high close, with the 30-bar RSI above 50 to go long. Daily bars, nine futures, one contract each | — |
| Fully optimised against walk-forward | A countertrend breakout, 2000–2010, five-year in periods and one-year out periods (Table 13.1) | $55,162 net profit optimised. The first out period lost $3,138 |
| The pass rules | Monkey tests, Monte Carlo (Chapters 12 and 14) | Beat 90% of 8,000 random runs. Return over drawdown above 2.0. Risk of ruin below 10% |
| Incubation length | Chapter 14 | "Three to six months" |
| Incubation length | Chapter 12, for the live monkey test | "6- to 12-month time period" |
| The euro strategies, combined | Walk-forward from July 2009 to March 2013, Monte Carlo of daily results, a $6,250 start (Table 19.3) | 176% return, 25.8% drawdown, 6.6 return over drawdown, 5% risk of ruin |
| The euro incubation | March to August 2013, about five months, a Student's t test on the trades (Chapter 19) | "a 56 percent chance that these distributions are not different" |

## Where the claims go beyond the evidence

**The book tells the contest results but doesn't show them.** They are one trader's real-money results, in a contest with public standings. But the book gives no trades, and the figures show only equity curves. The author also tells two things that weaken them. In 2007 a second contest account "crashed and burned", and the book reports only the better one. In 2006 the author stopped trading in December to keep first place, and later remembered it otherwise.

**The contest system was chosen on its results.** The author tested 20 to 25 markets and kept the nine best: "I optimized based on market!" The author calls this a rookie mistake. The three contest years are still the only evidence for that system.

**The walk-forward examples are single cases.** The claim that walk-forward results hold up live rests on one example (Table 13.1) and "my experience". The book says so itself: "one example does not make it a rule".

**The trials aren't counted.** The book counts some searches as optimisation: a retested rule, a second pair of in and out periods. But it keeps no count of the strategies, markets and parameter sets tried. A strategy that passes is one of "tens or hundreds" that the process discarded, and no test allows for that.

**Five months can't tell two distributions apart.** The euro incubation compares about five months of trades with the walk-forward trades by a t test. The book reads the p-value of 0.56 as a 56% chance that the two are the same. A p-value is not that probability. Five months also have little power to detect a lost edge. The author warns "I am not a statistician".

**The Monte Carlo ignores dependence.** Resampling trades with replacement assumes that they are independent. Chapter 7 says so, suggests the Durbin–Watson test, and offers "moving start analysis" for dependent trades. Chapter 19 resamples daily results, and I found no such test there.

**Credit.** The author reports personal mistakes and their cost, and warns against vendors' optimised backtests. The monkey tests are a random baseline, matched on trades and time in a trade, which many retail books lack.

## Use in this repo

**Incubation against the paper-trade rule (point 1).** The book's incubation is the project's paper trade. The issue's summary said "6 to 12 months". The book says three to six months in Chapter 14 and 6 to 12 months for the live monkey test in Chapter 12. Its own example ran about five months. The project's paper on paper-trade length (`papers/paper-trading-length/README.md`, RQ5) gives the length a test needs. A one-sided 5% test with 80% power needs about $6.2/S^2$ years, where $S$ is the live annual Sharpe ratio. That is 6.2 years at $S = 1$. So incubation of a few months can't confirm an edge. At most it catches a coding error or a broken fill model, which is what the book says it is for. The project should keep the two jobs apart. A short run asks if the paper trade behaves like the backtest. A long test asks if the edge is real.

**Monte Carlo of trades against the block bootstrap (point 2).** The book resamples single trades with replacement, so it keeps each trade's size but loses the order of trades. Losing streaks and volatility clusters then look rarer than they are, so the drawdown and risk of ruin are too low. The harness resamples blocks of returns (`open_familyoffice/evaluation/stats/bootstrap.py`, circular and stationary), which keeps the short-run dependence. The book's "moving start analysis" keeps the order but gives only as many paths as there are trades. The block bootstrap is the better choice here, and the book doesn't change it.

**Walk-forward search and the trial count (point 3).** Each walk-forward window picks the best of its parameter grid, but the score uses only the next window's trades. So the grid inside a window is not a trial of its own in the ledger (#7). The walk-forward design is the trial: its grid, its fitness function, and its in and out periods. Each design a strategy's owner tries, and each market or rule, is one more trial. The book counts only some of these. `pardo-evaluation-optimization.md` reviews the same method, and the same rule applies to it. The book's advice to confirm the in and out periods once, on later data, and then stop is a holdout. The ledger counts it as one trial.

**Random baselines.** The monkey tests match a strategy's trade count, long share and time in a trade, then ask if the rules beat random rules. That is a useful null for a strategy unit. The verdict now compares a strategy with passive benchmarks (#261), not with random rules of the same activity. A test against random entries matched in this way could join `docs/soundness.md`. I haven't opened an issue for it, because the benchmarks already test the result that matters, after costs.

**Strategies for #425.** The contest system is a precise rule: a 48-day breakout on the close, with a 30-day RSI filter, on daily futures. The book gives the stop only as a dollar amount and two ATR multiples, with no values. It also chose its markets on results. A unit could run the rule on a fixed, pre-registered list of futures from `norgate-futures.yaml` (paid), or on liquid ETFs from Yahoo Finance as a stand-in. `century-of-trend-following.md` gives the long-run evidence for trend rules of this kind. The euro day and night strategies use 60-minute and 105-minute bars, finer than the project's hourly horizon allows, so they don't fit.

**What the book shows against what it tells (point 4).** The book shows the process, the test rules, the code in the book's appendix, and one walk-forward table. It only tells the contest returns, the claim that walk-forward results persist, and the euro results, which the book gives as summary tables. The contest results also carry a known selection: the markets kept after testing, and the second account that failed in 2007.

**For the maintainer.** None. The book suggests no change to the decision rule.
