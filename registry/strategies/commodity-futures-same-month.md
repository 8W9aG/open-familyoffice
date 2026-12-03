# Commodity futures: the same calendar month in past years

Draw `draw-1203101925`: an explore draw for a monthly strategy in the futures market. The draw suggested `6E`, `CL`, `LE`, `ZS` and `ES` on `yahoo-finance`. No unit in the registry tests a return seasonality, in futures or elsewhere: the monthly futures units are all time-series momentum, and the commodity units are momentum and value at a quarterly horizon. `LE` and `ZS` are in no monthly unit. This thesis was written before any test.

## The claim

A commodity future that rose more than other commodity futures in the same calendar month of past years rises more than they do in that month again. So at the start of each month, rank eight CME commodity futures by their mean return in the same calendar month over the past five years. Hold the two with the highest mean long and the two with the lowest mean short, in equal shares, for the month. This long-short book earns more than bills after costs.

## The mechanism

Commodities have calendars that do not move from year to year: planting and harvest for corn, wheat and soybeans, the US driving season for crude oil, the grilling season and the feedlot cycle for live cattle, and the jewellery and festival demand for gold and silver. Hedgers, such as farmers who sell a crop ahead of its harvest, or refiners who buy ahead of the summer, trade on that calendar, and they pay for their hedge through the futures price. If the speculators who take the other side need a premium for the risk at the times that hedgers trade, a contract's expected return depends on the calendar month, and it repeats each year. Keloharju, Linnainmaa and Nyberg find that seasonalities of this kind are common across asset classes, and that they are not explained by the risk factors that each asset class has.

The traders who lose to the rule are the seasonal hedgers, who pay the premium for an insurance that they need, and the speculators who trade the contracts without reference to the month.

There are reasons to expect less here. Many of the calendar effects are known and priced into the spread between contract months, not into the front month's return. Yahoo's continuous series rolls on its own unstated rule (#464), so a roll gap in a month can look like a seasonal return each year. And eight contracts make a narrow cross-section: two long and two short is a concentrated book.

## The sources

- Keloharju, M., Linnainmaa, J. T. and Nyberg, P. (2014). Common factors in return seasonalities. NBER Working Paper 20815. <https://www.nber.org/papers/w20815>. Published in the *Journal of Finance* 71(4), 2016, as "Return seasonalities". This is the main source. The NBER page gives the issue date as "December 2014", and its abstract says: "We document similar return seasonalities in anomalies, commodities, international stock market indices, and at the daily frequency." The page states no sample end. The journal's page refused the fetch (403), so the paper's commodity sample, its signal and its sorts weren't read. So the spec gives only the year of publication, 2014, and the rule below is this unit's own, built on the stock version of the signal.
- Heston, S. L. and Sadka, R. (2008). Seasonality in the cross-section of stock returns. *Journal of Financial Economics* 87(2): 418–445. The signal for stocks: a stock's return in the same calendar month in past years predicts its return in that month. Not read for this unit; listed for the literature review.

## The exact rule

- Tickers: `CL` (crude oil), `GC` (gold), `SI` (silver), `HG` (copper), `ZC` (corn), `ZW` (wheat), `ZS` (soybeans) and `LE` (live cattle), Yahoo Finance's continuous front-month series, on weekday bars.
- Signal: for each year k from 1 to 5, the return over 21 bars that started 252·k bars ago. That is `lag(return(price, 21), 252·k − 21)`, so with the bars of about 252 trading days a year, it is the return over the same month k years ago. The score is the sum of the five returns, which ranks the same as their mean. The grammar has no sum of two nodes, so the sum is written with `difference`: a + b is `difference(a, difference(0, b))`.
- Sizing: `long_short`, top 2, equal weights. So the book holds 25% long in each of the two highest scores and 25% short in each of the two lowest. Gross exposure 1.
- Rebalance: monthly, at the start of the month (the harness's monthly horizon).
- Parameters: `month: 21`, `lag1: 231`, `lag2: 483`, `lag3: 735`, `lag4: 987`, `lag5: 1239`, `holdings: 2`, `zero: 0`. These are the calendar's values, not tuned. One trial.
- Benchmark: `cash` (the bill rate), because the book is long-short.

## The result expected, and what refutes it

- **Expected:** a mean return above bills, with a Sharpe ratio a little above 0.3 at best. The stock version earns about 13% a year before costs in a broad cross-section, and a book of four contracts should earn less and be more volatile.
- **Refuted:** a mean excess return over bills at or below 0 after costs, or a mean excess after the end of 2014 that isn't above 0 (the harness's `after the source` check).
