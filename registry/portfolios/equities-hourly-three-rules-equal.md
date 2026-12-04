# Three hourly equity ETF rules, with equal weights

Draw `draw-1204021806`: a revise draw for `equities-hourly-clock-hrp`, an hourly portfolio in the equities market. This thesis was written before any test.

## What failed in the revised unit

`equities-hourly-clock-hrp` held `equity-etf-overnight`, `etf-rod-intraday-momentum-timed` and `spy-intraday-momentum-timed` under hierarchical risk parity over 140 hourly bars. It was rejected, with a Sharpe ratio over cash of −1.07 against its best member's +0.11, and −13.0% a year. Its write-up found two causes:

1. **The clock.** HRP gives weight 0 to a sleeve that holds only bills now. So the whole book went to IWM and EEM overnight, and the two momentum sleeves shared the whole book in the last half hour. The book turned over 56% of its value a bar on mean, and its costs summed to 60% of its capital over the run. The write-up found that most of the loss came at the book's level, from this trading, not from the sleeves' own returns.
2. **A losing member.** `etf-rod-intraday-momentum-timed` lost 26.2% a year alone, mostly to costs.

This revision changes one thing: the weighting. It keeps the same three members, with their own parameters, and gives each sleeve a third of the book at each bar, whether the sleeve holds ETFs or bills. So the book never moves between the sleeves, and it tests the first cause alone. It can't address the second cause: dropping the losing member would choose members by their result, which the trial count doesn't see. `football-three-rules-equal` made the same change to `football-three-rules-hrp`.

## The claim

With equal weights, the three hourly equity ETF rules give one book whose Sharpe ratio over cash is higher than the best member's alone, and higher than the HRP book's −1.07.

## The mechanism

With fixed weights of one third, each sleeve trades one third of the book at its own hours. The overnight sleeve holds one third of the book in IWM and EEM from the close to 10:30, and each momentum sleeve holds one third of the book in its ETFs over the last half hour. The rest of the book is in bills. So the book's trading is one third of the sum of the three sleeves' own trading, and its costs are one third of the sum of theirs. Under HRP, the overnight sleeve had the whole book overnight and the momentum sleeves had about half of it each in the last half hour. That is about twice the trading of 1/N.

1/N reads no variance and no window, so it can't make a clock (DeMiguel, Garlappi and Uppal, 2009). Who loses is as in the revised unit: the counterparties of each member's edge, if it has one. This portfolio adds no edge. It only sets how much of the book each edge gets.

## The sources

- DeMiguel, Garlappi and Uppal (2009), "Optimal Versus Naive Diversification: How Inefficient is the 1/N Portfolio Strategy?", *The Review of Financial Studies* 22(5), reviewed in `docs/literature/optimal-versus-naive-diversification.md`. Its samples end long before this run's data starts in January 2024, so the whole run is after it. The spec has no `source`, as for `football-three-rules-equal`.
- `equities-hourly-clock-hrp`, the revised unit, and its members' own runs on Yahoo's hourly bars from January 2024: `equity-etf-overnight` Sharpe +0.11 (+4.9% a year), `etf-rod-intraday-momentum-timed` −9.68 (−26.2% a year), `spy-intraday-momentum-timed` −1.53 (−1.0% a year), and bills +4.4% a year.
- The members' sources, as the revised unit's write-up gives them: Lou, Polk and Skouras (2019), Gao, Han, Li and Zhou (2018), and Baltussen, Da, Lammers and Martens (2021).

## The exact rule

- Strategies: `equity-etf-overnight`, `etf-rod-intraday-momentum-timed` and `spy-intraday-momentum-timed`, each run with its own parameters and tickers.
- Weighting: `equal`. Each sleeve has one third of the book at each hourly bar, with no window. A sleeve that holds only bills keeps its third in bills.
- Rebalance: at each hourly bar, by the portfolio harness. Overlapping orders are netted before costs. The six tickers are all different, so no orders net.
- Costs: Interactive Brokers' US stock fees and spreads (`ibkr-us-stocks`), as for each member. Idle cash earns the three-month bill rate (`DTB3`). The UK tax regime.
- Benchmark: the harness's default for a portfolio, 1/N of the members' tickers bought and held.

## The result expected, and what refutes it

Expected: the book's costs and turnover fall to about half of the HRP book's, but the Sharpe ratio over cash stays below 0 and below the HRP book's. A third of the book always follows `etf-rod-intraday-momentum-timed`, whose return over bills is about −30% a year, so the book loses about 10% a year over bills from that sleeve alone. The overnight sleeve's volatility falls to a third, so the book's volatility falls more than its loss does. About: −7% a year, with a Sharpe ratio near −2. So the portfolio is most likely rejected.

Refuted if the book's Sharpe ratio over cash is at or below its best member's on the same bars, or at or below the HRP book's −1.07. The mechanism is refuted if the book's mean turnover a bar is not below the HRP book's 56%. The portfolio is not a candidate unless its deflated Sharpe ratio is at or above the harness's level and its excess over the benchmark after costs is above 0.
