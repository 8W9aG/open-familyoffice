# Two hourly equity ETF rules with equal weights

Draw `draw-1212142329`: a revise draw for an hourly portfolio in the equities market, on `equities-hourly-clock-hrp`. This thesis was written before the test of this unit.

## In brief

- **Claim:** Without the sleeve that lost all its capital, two hourly equity ETF rules with equal weights give a higher Sharpe ratio over cash than the best member.
- **Rule:** Hold `equity-etf-overnight` and `spy-intraday-momentum-timed`, each with half of the book at each hourly bar.
- **Result:** Sharpe -0.51 against buy and hold's +0.35 from 2000 to 2026, with a drawdown of 56% against 60%; rejected.

## What failed in the revised units

The family has two trials. Both hold `equity-etf-overnight`, `etf-rod-intraday-momentum-timed` and `spy-intraday-momentum-timed`, and both are rejected.

1. **`equities-hourly-clock-hrp`** used hierarchical risk parity over 140 hourly bars. HRP gives weight 0 to a sleeve that holds only bills now. So the whole book went to IWM and EEM overnight, and to the two momentum sleeves in the last half hour. Its write-up found that most of its loss came from the book's own trading as this clock moved it between the sleeves.
2. **`equities-hourly-three-rules-equal`** gave each sleeve a third of the book at each bar. This halved the turnover, so the clock was fixed. But on Alpha Vantage's hourly bars from 2000, the book lost all of its capital (−96.6% a year). Its write-up found that `etf-rod-intraday-momentum-timed` made almost all of the loss: its mean contribution was −0.000848 a period, against −0.0000089 for the overnight sleeve and +0.0000008 for the SPY sleeve. The committed record, rerun under protocol v9, still shows a return of −100%.

That sleeve alone loses 99.5% a year on Alpha Vantage's 2024–2026 bars, but 26.2% a year on Yahoo's bars of the same span. #1871 is open to find why. Until #1871 is resolved, a book that holds the sleeve measures that data question, not the combination of the rules.

This revision changes one thing from `equities-hourly-three-rules-equal`: it drops `etf-rod-intraday-momentum-timed`. It keeps equal weights, which fixed the clock, and keeps the other two members with their own parameters.

**This is a selection by result.** It drops the member because its result is bad. So it is a third trial of the family, and the honest count of trials is 3. A portfolio spec can't name its family yet (#1554), so the harness's deflated Sharpe ratio will count fewer trials than 3. The write-up must say so.

## The claim

With equal weights, `equity-etf-overnight` and `spy-intraday-momentum-timed` give one book whose Sharpe ratio over cash is higher than the best member's alone.

## The mechanism

The two sleeves hold at different hours. `equity-etf-overnight` holds IWM and EEM from the 16:00 close to the end of the 09:30 bar (10:30 New York time). `spy-intraday-momentum-timed` holds SPY, long or short, over the 15:30 bar (15:30 to 16:00), and only on the days when its signal fires. They never hold at the same time. So their returns are almost uncorrelated, and each sleeve keeps half of the book in bills when it is out of the market.

A mix of two uncorrelated sleeves has a lower volatility than the sum of their halves. If each sleeve earns more than bills, the mix's Sharpe ratio is higher than each sleeve's. If either one earns less than bills, the mix shares that loss, and diversification can make the Sharpe ratio worse, not better.

Who loses: the counterparties of each member's edge, if it has one. The overnight premium (Lou, Polk and Skouras, 2019) comes from investors who trade at the open and close at different prices. SPY's intraday momentum (Gao, Han, Li and Zhou, 2018) comes from investors who rebalance late in the day. The portfolio adds no edge of its own.

## The sources

- DeMiguel, Garlappi and Uppal (2009), reviewed in `docs/literature/optimal-versus-naive-diversification.md`: 1/N is hard to beat out of sample. The spec has no `source`, because the rule is not taken from it.
- The members' sources, as their write-ups give them: Lou, Polk and Skouras (2019), reviewed in `docs/literature/overnight-intraday-tug-of-war.md`, and Gao, Han, Li and Zhou (2018), reviewed in `docs/literature/market-intraday-momentum.md`.
- The two revised units and their records, as above.

## What the dependency graph says

The rule rests on no edge from the graph. `docs/tickers/IWM.md` is the only report of the three tickers, and this thesis uses none of its edges. The spec has no `edges`.

## The exact rule

- Strategies: `equity-etf-overnight` and `spy-intraday-momentum-timed`, each run with its own parameters and tickers.
- Weighting: `equal`. Each sleeve has half of the book at each hourly bar, whether it holds ETFs or bills. The weighting reads no window.
- Rebalance: at each hourly bar, by the portfolio harness. The tickers are all different, so no orders net.
- Costs: Interactive Brokers' US stock fees and spreads (`ibkr-us-stocks`), as for each member, and the UK tax regime. Idle cash earns the three-month bill rate (`DTB3`).
- Benchmark: the harness's default for a portfolio, 1/N of the members' tickers (IWM, EEM and SPY) bought and held.

## The result expected, and what refutes it

Before this thesis, I read each member's series in the committed record of `equities-hourly-three-rules-equal`, on the same bars from 2000 to 2026. There, `equity-etf-overnight` makes −6.0% a year with a volatility of 16.3%, and `spy-intraday-momentum-timed` makes +0.3% a year with a volatility of 5.5%, against bills' +2.0%. The two series have a correlation of 0.001. A half-and-half mix of the two series makes −2.6% a year with a volatility of 8.6%. This mix doesn't see the book's own trading.

Expected: so the book earns less than bills, with a Sharpe ratio over cash near −0.5, below its best member's (the SPY sleeve, near −0.3). Both members earn less than bills, so the diversification doesn't help. The book loses much less than the three-rule book, because it holds no sleeve that loses all of its capital. The verdict expected is rejected.

Refuted if the book's Sharpe ratio over cash is at or below its best member's Sharpe ratio over cash on the same bars. The book is not a candidate unless its deflated Sharpe ratio is at or above the harness's level and its excess over the benchmark after costs is above 0.

## The result

The test: `scripts/backtest_portfolios.py --only equities-hourly-two-rules-equal`, one run of `portfolios.evaluate_portfolio`, with Interactive Brokers' costs (`ibkr-us-stocks`) and the UK tax regime. The members read Alpha Vantage's hourly bars for IWM, EEM and SPY, and idle cash earns FRED's `DTB3`. The run has 47,379 hourly bars from 2000-01-03 to 2026-12-09, about 26.9 years.

**Verdict label: rejected.** The look-ahead oracle was caught. The deflated Sharpe ratio is 0.004 against the level 0.95, over 1 trial. StepM doesn't reject a zero alpha. The mean excess over the benchmark after costs and tax is −0.000066 a period. The position check passed: the mean gross exposure is 14.1%. Warnings: costs take 141% of the Sharpe ratio before costs (trading speed, #391), the SPY sleeve's shorts are before tax and pay a default borrow fee (#554), a lower tail exponent of 1.32 ± 0.03 (#455), and the run covers the financial crisis and the Covid crash but not LTCM and Russia (#557).

| Portfolio, sleeve or benchmark (net, 2000-01-03 to 2026-12-09) | Return in all | A year | Volatility | Sharpe ratio over cash | Max drawdown |
| --- | --- | --- | --- | --- | --- |
| **`equities-hourly-two-rules-equal`** | **−51.5%** | **−2.6%** | **8.6%** | **−0.51** | **−56.3%** |
| `equity-etf-overnight` alone | −80.8% | −6.0% | 16.3% | −0.42 | −85.7% |
| `spy-intraday-momentum-timed` alone | +8.3% | +0.3% | 5.5% | −0.28 | −36.0% |
| Buy and hold, 1/N of EEM, IWM and SPY | +584.1% | +7.4% | 20.6% | +0.35 | −59.8% |
| Cash (`DTB3`) | | +2.0% | | | |

The book's and the benchmark's rows are the record's. Each sleeve's row is the sleeve alone on the book's bars, from the record's `members` series, with the Sharpe ratio from the mean and standard deviation of the excess over bills a bar. That simple method gives the book −0.50, against the record's −0.51, so the sleeves' figures are near the harness's.

The mean contribution a period, half times each sleeve's own return, was −0.0000136 for the overnight sleeve and +0.0000013 for the SPY sleeve. So the overnight sleeve makes the loss. The mean turnover is 28.1% of the book a bar, as in the three-rule book. The book made money in 10 of the 27 calendar years. Its worst years were 2001 (−23.1%), 2000 (−14.7%) and 2022 (−13.4%), and its best was 2007 (+16.3%). On the span of the first trial's run, from 2024-01-04, it made +0.3% a year, against bills' near 4%.

**The thesis did not hold.** It named a Sharpe ratio over cash at or below the best member's as a refutation. The book's is −0.51, and the best member's, `spy-intraday-momentum-timed`'s, is −0.28. The result expected held: a Sharpe ratio near −0.5, below the best member's, and a loss much smaller than the three-rule book's −96.6% a year. Both members earn less than bills, so the mix of two almost uncorrelated sleeves has a lower volatility but a worse Sharpe ratio than the better one. Dropping `etf-rod-intraday-momentum-timed` stopped the book from losing all of its capital, but left no edge. The spec has no `source`, so there is no check after a source's date.

## What it had to do without

- **Its family's trials.** A portfolio spec has no `family` field (#1554), so the deflated Sharpe ratio counts 1 trial. The family has 3: the HRP book, the three-rule equal book, and this one, whose member was dropped by its result. With 3 trials, the deflated Sharpe ratio would be lower still.
- **An answer to #1871.** The dropped sleeve's loss differs by data source. If #1871 finds a data fault, the three-rule book should be rerun as a new trial.
- **The official open.** The hourly bars' first bar ends at 10:30, so the overnight sleeve holds the first hour of trading too.
- **Quoted spreads.** Costs take 141% of the Sharpe ratio before costs. IWM's, EEM's and SPY's spreads are small, but the overnight sleeve trades each day.

The dataset that would make the unit better, Polygon.io's intraday ETF bars with the official open and quoted spreads, is under `wanted` in the spec.

## Literature

No new literature issues. The thesis cites only reviewed sources: `docs/literature/optimal-versus-naive-diversification.md`, `docs/literature/overnight-intraday-tug-of-war.md` and `docs/literature/market-intraday-momentum.md`.
