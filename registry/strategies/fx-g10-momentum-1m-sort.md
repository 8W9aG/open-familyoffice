# Last month's best G10 currencies against its worst, each quoted in dollars

Draw `draw-1210215517`: strategies, explore, FX, monthly. The draw suggested USDCHF, USDCAD, GBPUSD, USDJPY and NZDUSD and the `yahoo-finance` dataset.

## In brief

- **Claim:** Among seven G10 currencies quoted in dollars, last month's two best beat last month's two worst over the next month.
- **Rule:** Each month, hold the two currencies with the highest one-month excess return long and the two lowest short, at equal weights.
- **Result:** +0.8% a year against bills' +1.8% a year from 2003 to 2026, with a Sharpe of −0.19 and a drawdown of 20%; rejected.

## The claim

Among seven G10 currencies quoted against the US dollar, the two with the highest excess return over the last month beat the two with the lowest over the next month. So a book that is long the two winners and short the two losers, each month, earns a return above bills.

## The mechanism

Menkhoff, Sarno, Schmeling and Schrimpf (2012, `docs/literature/currency-momentum.md`) find that currencies with high excess returns over the last 1 to 12 months beat those with low returns over the next month. Their MOM(1,1) sort, one month of formation and one month of holding, gives the largest spread. The usual story is slow diffusion of information and underreaction, the same as for stock momentum. The loser is the investor who trades against the trend, such as a central bank that leans against its currency's move or a hedger who rebalances on a fixed schedule.

The sort is cross-sectional and dollar-neutral: it holds as much long as short, and each leg is a currency against the dollar. So the dollar's own move cancels, and the book bets only on the currencies' moves against each other. This is the difference from this registry's other currency momentum units. `g10-fx-momentum-3m` and `fx-majors-tsmom` hold each pair on the sign of its own trend, which is mostly a bet on the dollar. `fx-g10-value-momentum` sorts the pairs as Yahoo quotes them, so EURUSD and USDJPY sit in one ranking with opposite signs for the dollar: a rise in the dollar puts USDJPY at the top and EURUSD at the bottom, and the long-short book is then long the dollar on both legs. This unit quotes every currency in dollars, so a rank compares currencies.

The same paper gives a strong reason to expect little. The return comes from minor currencies with high idiosyncratic volatility and country risk. On its 15 developed currencies MOM(1,1) earns 3.83% a year before costs (t = 2.72, Table A.12), 0.79% after the full quoted spread (t = 0.44, Table A.13), and only 1.56% before costs from 1992 (t = 1.04, Table A.14). The literature page concludes that "the honest prior for currency momentum on liquid pairs is close to zero after costs". The registry has only seven G10 currencies, the most liquid of all. This unit tests that prior on data after the paper's sample.

## Sources

- **Menkhoff, Sarno, Schmeling and Schrimpf (2012),** "Currency momentum strategies", *Journal of Financial Economics* 106(3), pp. 660–684. Its sample is January 1976 to January 2010, so its sample end is 2010-01-31. It was published in 2012. The harness splits the backtest at the sample end. It is already reviewed in `docs/literature/`, so this unit opens no literature issue for it.
- **Mancini, Ranaldo and Wrampelmeyer (2013),** `docs/literature/fx-liquidity.md`, for the cost of trading these pairs: costs are lowest on EUR/USD and USD/JPY, and rise in a crisis.

## What the dependency graph says

Nothing direct. `docs/tickers/` has no page for any of the seven currencies, and `registry/graphs/all.json` lists the Yahoo pairs as members but commits no edges. The rule reads only each currency's own price and carry. It rests on the paper above, not on a graph edge, so the spec has no `edges`.

## The data it adds

Yahoo quotes the yen, the Canadian dollar and the Swiss franc as USDJPY, USDCAD and USDCHF, with the dollar as the base. This unit registers their inverse quotes, `JPYUSD`, `CADUSD` and `CHFUSD`, from Yahoo's `JPYUSD=X`, `CADUSD=X` and `CHFUSD=X`. Each takes its base rate from its own currency and its quote rate from the dollar, and the spread of the pair it inverts. Then all seven tickers are a currency's price in dollars, and a rank of their returns is a rank of currencies.

## The exact rule

- **Tickers:** EURUSD, GBPUSD, AUDUSD, NZDUSD, JPYUSD, CADUSD, CHFUSD.
- **Score:** each currency's excess return over the last month: its spot return over the last 21 weekday bars, plus its carry (its short rate less the dollar's, in percent a year) over 1,200, which is one month of carry as a fraction. The paper sorts on excess returns from forward rates. The carry term stands in for the forward discount.
- **Sizing:** long the two highest scores and short the two lowest, at equal weights and a gross of 1 (`side: long_short`, `top: 2`). With seven currencies, two on each side is close to the paper's top and bottom sixths of 40.
- **Rebalance:** monthly. Each held pair earns or pays its short-rate gap, and idle cash earns three-month bills.
- **Benchmark:** cash.
- **Parameters:** `window: 21`, `holdings: 2`, `per_month: 1200`, `zero: 0`. Each is fixed by the paper's MOM(1,1) or by the units of `carry`, not tuned.

## The result expected, and what refutes it

The paper's developed-currency results and its after-costs numbers say to expect a return close to bills: a Sharpe ratio over bills of about 0 to 0.2, with no significance. The thesis holds if the book beats bills with a positive Sharpe after costs over the whole run and in the span after 2010-01-31. It is refuted if the book earns no more than bills, or if its return after the paper's sample end is not above bills.

## The test

`uv run python scripts/backtest.py fx-g10-momentum-1m-sort`, one trial in a new family. The run starts on 2003-11-04, when the inverse quotes of the Canadian dollar and the Swiss franc from Yahoo have a month of history, and ends on 2026-12-09: 6,011 daily periods.

## The result

**Rejected.** The numbers come from `backtests/fx-g10-momentum-1m-sort.json`.

| Measure | Value |
| --- | --- |
| Return a year, after costs | +0.8% |
| Bills' return a year | +1.8% |
| Sharpe ratio over bills | −0.17 |
| Volatility a year | 5.1% |
| Largest drawdown | 19.8% |
| Costs, as a share of capital, over the run | 18.4% |
| Deflated Sharpe ratio | 0.21, against the level 0.95 |
| Beta to the stock market | −0.04 |
| Carhart alpha a year | −0.5%, with a standard error of 1.0% |

The book was fully invested at all times, with a mean gross exposure of 99.9%. Costs took about 0.8% a year, so before costs the book earned about 1.6% a year, close to bills. So the spread between last month's winners and losers among these seven currencies was about zero before costs, and costs made it negative. The deflated Sharpe ratio, StepM and the excess after costs all fail.

**After the source.** The harness splits the run at the paper's sample end, 2010-01-31. The mean excess over bills was −0.0053% a day before the split (1,621 periods, about −1.4% a year) and −0.0026% a day after it (4,390 periods, about −0.7% a year). The book was below bills on both sides of the split. The span before the split is only six years, because the inverse quotes start in 2003, so it says little about the paper's own sample.

**The thesis did not hold.** The book did not beat bills over the whole run or after the paper's sample end. The result agrees with the prior that the paper's own developed-currency tables give (`docs/literature/currency-momentum.md`): on liquid currencies, one-month currency momentum earns close to nothing before costs, and less than nothing after them.

## What it did without

- **Seven currencies, not 40.** The paper sorts up to 40 currencies into sixths. This book ranks seven and holds two on each side, so each leg is one or two currencies and a single currency's month moves the result. The paper finds most of the return in minor currencies with high country risk, which the registry doesn't have.
- **Carry from OECD three-month rates, not forward discounts.** The score adds one month of the short-rate gap from FRED's monthly OECD series in place of the one-month forward discount. The two differ when covered interest parity fails, as it has since 2008.
- **Yahoo's inverse quotes.** JPYUSD, CADUSD and CHFUSD are Yahoo's own series, not the inverse of USDJPY, USDCAD and USDCHF computed here. Their history starts in 1996 for the yen and in 2003 for the other two, so the run starts in 2003.
- **A retail spread.** Each pair pays the spread of tastyfx, from 1 to 3 basis points, as its pair quoted the other way. The paper's after-costs result uses the full quoted interbank spread.

## Literature issues

None. The thesis rests on `docs/literature/currency-momentum.md` and `docs/literature/fx-liquidity.md`, which are both reviewed.

## Rerun with a spread in every month (2026-12-27, #1358)

Yahoo's daily bars of a currency pair have no high or low after 2010-08-03, so the harness can't estimate a spread from them. The registry's quoted spreads held only from 2024. So each fill of a pair from 2010-09 to 2023-12 paid no spread. The quoted spreads now hold from 2010-09-01 (`registry/README.md`, `spread`). Only a fill before that date still pays an estimate from the bars' ranges, so an older remark here on estimated spreads up to 2024 holds only up to 2010-08. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +0.85% | +0.77% |
| Sharpe ratio, net | -0.178 | -0.195 |
| Maximum drawdown | -19.8% | -20.3% |
| Costs, of capital | 18.4% | 20.2% |
| Deflated Sharpe ratio | 0.196 | 0.174 |

The verdict does not change.
