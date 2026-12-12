# Two hourly equity ETF rules with equal weights

Draw `draw-1212142329`: a revise draw for an hourly portfolio in the equities market, on `equities-hourly-clock-hrp`. This thesis was written before the test of this unit.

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
