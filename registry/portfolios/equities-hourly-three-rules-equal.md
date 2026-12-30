# Three hourly equity ETF rules, with equal weights

Draw `draw-1204021806`: a revise draw for `equities-hourly-clock-hrp`, an hourly portfolio in the equities market. This thesis was written before any test.

## In brief

- **Claim:** With equal weights in place of HRP, three hourly equity ETF rules give one book a higher Sharpe ratio over cash than its best member.
- **Rule:** Hold `equity-etf-overnight`, `etf-rod-intraday-momentum-timed` and `spy-intraday-momentum-timed`, each with a third of the book at each hourly bar.
- **Result:** Sharpe -14.84 against buy and hold's +0.38 from 2000 to 2026, with a drawdown of 100% against 61%; rejected.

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

## The result

The test: `scripts/backtest_portfolios.py --only equities-hourly-three-rules-equal`, one run of `portfolios.evaluate_portfolio`, with Interactive Brokers' costs (`ibkr-us-stocks`) and the UK tax regime. Since #1717 (2026-12-03), the members read Alpha Vantage's hourly bars for IWM, EEM, VNQ, SMH, SPYD and SPY, not Yahoo's. So the run has 47,351 hourly bars from 2000-01-03 to 2026-12-03, about 26.9 years, and not the 2.9 years that the thesis and the revised unit used. Idle cash earns FRED's `DTB3`.

**Verdict label: rejected.** The look-ahead oracle was caught. The deflated Sharpe ratio is 0.000 against the level 0.95, over 1 trial. StepM doesn't reject a zero alpha. The mean excess over the benchmark after costs and tax is −0.00196 a period. The position check passed: the mean gross exposure is 14.1%. Warnings: the return before costs isn't positive, so costs take all of the Sharpe ratio (trading speed, #391), the momentum sleeves' shorts are before tax and pay a default borrow fee (#554), and the run covers the financial crisis and the Covid crash but not LTCM and Russia (#557).

| Portfolio, sleeve or benchmark (net, 2000-01-03 to 2026-12-03) | Return in all | A year | Volatility | Sharpe ratio over cash | Max drawdown |
| --- | --- | --- | --- | --- | --- |
| **`equities-hourly-three-rules-equal`** | **−100%** | **−96.6%** | **15.2%** | **−22.14** | **−100%** |
| `equity-etf-overnight` alone | −80.4% | −5.9% | 16.3% | −0.41 | −85.7% |
| `etf-rod-intraday-momentum-timed` alone | −100% | −98.9% | 19.9% | −22.55 | −100% |
| `spy-intraday-momentum-timed` alone | +7.5% | +0.3% | 5.5% | −0.28 | −36.0% |
| Buy and hold, 1/N of EEM, IWM, SMH, SPY, SPYD and VNQ | +649.5% | +7.8% | 17.8% | +0.40 | −56.2% |
| Cash (`DTB3`) | | +2.0% | | | |

Each sleeve's row is the sleeve alone on the book's bars, from the record's `members` series. The book lost 26% in 2000 and 50% in 2001, and lost more each year until 2010. From 2010 on, it lost more than 98% each year. Each sleeve's mean contribution a period, a third times its own return, was −0.0000089 for the overnight sleeve, −0.000848 for the three-ETF sleeve and +0.0000008 for the SPY sleeve. So the three-ETF sleeve makes almost all of the loss.

On the span of the revised unit's run, 2024-01-04 to 2026-12-02 (5,117 bars of this record), the book made −99.4% a year with a Sharpe ratio of −30.5. There, `etf-rod-intraday-momentum-timed` alone made −99.5% a year, but its own write-up gives −26.2% a year on Yahoo's bars of the same span. The other two sleeves are near their Yahoo results on that span: `equity-etf-overnight` made +2.1% a year (Yahoo: +4.9%) and `spy-intraday-momentum-timed` −0.9% (Yahoo: −1.0%). So the three-ETF sleeve's result changed with the data, not with the span. #1871 asks why.

**The thesis did not hold.** It named a Sharpe ratio over cash at or below the best member's as a refutation. The book's is −22.14, and the best member's, `spy-intraday-momentum-timed`'s, is −0.28. The comparison with the HRP book's −1.07 isn't on the same bars: that record is on Yahoo's bars from 2024, and this run is on Alpha Vantage's from 2000. On the 2024 span of this run, the book's −30.5 is below −1.07, but the data differ. The mechanism held: the mean turnover is 28.1% of the book a bar, half of the HRP book's 56.0%. That HRP figure is on Yahoo's bars too. The result expected, a Sharpe ratio below 0 and below the HRP book's, held, but the loss is far larger than the −7% a year expected, because the three-ETF sleeve lost almost everything. The spec has no `source`, so there is no check after a source's date.

## What it had to do without

- **Its family's trials.** A portfolio spec has no `family` field, so the deflated Sharpe ratio counts 1 trial, and not the HRP trial of the same three members (#1554).
- **A comparison on the same bars.** The revised unit's record is on Yahoo's bars from 2024. Its rerun on Alpha Vantage's bars from 2000 would replace its published record, so this PR doesn't do it.
- **Quoted spreads for VNQ and SMH.** No page that could be read states them, so they take the estimate from the bars' ranges (`open_familyoffice/costs/spreads.py`).
- **The official open.** The hourly bars' first bar ends at 10:30, so the overnight sleeve holds the first hour of trading too.

The dataset that would make the unit better, Polygon.io's intraday ETF bars with quoted spreads, is under `wanted` in the spec.

## Literature

No new literature issues. DeMiguel, Garlappi and Uppal (2009) are reviewed in `docs/literature/optimal-versus-naive-diversification.md`. The members' sources are reviewed or have an open issue, as the revised unit's write-up lists. #1871, not literature: find why `etf-rod-intraday-momentum-timed` loses 99.5% a year on Alpha Vantage's 2024–2026 bars and 26.2% on Yahoo's.

## Rerun with a registered spread (2026-12-30, #4951)

This portfolio holds a strategy that trades `VNQ`, which had no registered spread. Each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2004-09-23, its inception, `VNQ` now pays Vanguard's quoted 1 bp spread. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | -97.51% | -97.15% |
| Sharpe ratio, net | -15.166 | -14.843 |
| Maximum drawdown | -100.0% | -100.0% |
| Costs, of capital | 112.5% | 113.1% |

The verdict does not change.
