# Last month's best G10 currencies against its worst, each quoted in dollars

Draw `draw-1210215517`: strategies, explore, FX, monthly. The draw suggested USDCHF, USDCAD, GBPUSD, USDJPY and NZDUSD and the `yahoo-finance` dataset.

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
