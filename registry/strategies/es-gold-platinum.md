# E-mini S&P 500 futures while gold is dear against platinum

## The claim

US stocks earn more after gold is dear against platinum than after it is cheap. A rule that holds E-mini S&P 500 futures (ES) while the gold-to-platinum price ratio is above its mean of the last three years, and bills otherwise, has a higher Sharpe ratio than ES bought and held.

## The mechanism

Gold and platinum are both precious metals with jewellery demand, so their ratio removes much of what moves both. Platinum has more industrial use, so it falls more when the economy is at risk. Huang and Kilic (2019) say that the ratio (GP) "reveals persistent variation in risk and proxies for an important economic state variable", that it "predicts future stock returns in the time series", and that it is "significantly correlated with option-implied tail risk measures".

If GP measures the risk of a crash, investors ask for a higher return on stocks when it is high. The rule collects that premium. The people who pay it are the investors who sell stocks when the risk of a crash looks high, and buy them back when it looks low.

It is an `explore` draw on monthly `futures`. Platinum (PL) is one of the draw's suggested tickers, and no strategy times an equity future on it yet.

## The sources

- Huang, D. and Kilic, M. (2019). Gold, platinum, and expected stock returns. *Journal of Financial Economics* 132(3), 50–75, June 2019, doi:10.1016/j.jfineco.2018.11.004. Only the abstract was read, on IDEAS, through `web-fetch`. SSRN and ScienceDirect returned 403. The abstract states neither the sign of the prediction nor the sample end. **The sign here is this thesis's reading of the mechanism:** more risk, so a higher expected return. The spec gives only the year of publication, 2019, and the harness splits the backtest there.
- Pham, Q. T. T. and Rudolf, M. (2021). Gold, platinum, and industry stock returns. *International Review of Economics & Finance* 75, 252–266. Abstract only. On monthly data from 1975 to 2019, "the one-month out-of-sample forecast by GP is weak but economically meaningful for mean-variance investors".
- Xu, D., Li, B. and Singh, T. (2022). Does gold–platinum price ratio predict stock returns? International evidence. *International Journal of Managerial Finance* 19(2), 308–330. Abstract only. It is evidence against the rule's form: across 17 markets, "the first-difference of GP (ΔGP), not the initial-level of GP, has strong predictive power".

## The exact rule

- Ticker: `ES` (traded). `GC` and `PL` are read only (`reads`). All are Yahoo Finance's continuous front-month series, daily bars.
- Horizon: monthly.
- Signal: `zscore(ratio(ticker(GC), ticker(PL)), window)`, the newest ratio against its mean over `window: 756` daily bars (about three years), in standard deviations.
- Gate: hold ES when the signal is above `zero: 0`, else three-month Treasury bills.
- Sizing: all of the book in ES when the gate is open, with no leverage.
- Benchmark: ES bought and held.
- The abstract calls the variation "persistent", so the window is years, not months. It isn't longer because the Yahoo series start in 2000. The ratio drifted up for years after 2011, and a moving mean keeps the rule from reading only that drift. The window was chosen before the test and isn't tuned.

## The result expected, and what refutes it

Expected: ES is held somewhat more than half the time, with a Sharpe ratio above ES's. The gain should come from holding ES after the falls of 2008 and 2020, when platinum fell more than gold. The drawdown may not be much smaller than ES's, because the rule buys risk when risk is high. The forecast is weak at one month, so the margin should be small.

Refuted: a Sharpe ratio not above ES bought and held, or a mean return of ES in the periods held that isn't above its mean in the periods out.
