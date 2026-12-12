# Two hourly equity ETF rules that trade less, with equal weights

Draw `draw-1212235622`: a revise draw for `equities-hourly-three-rules-equal`, an hourly portfolio in the equities market. This thesis was written before the test of this unit.

## What failed in the revised units

The family has three trials, and all three are rejected.

1. **`equities-hourly-clock-hrp`** held `equity-etf-overnight`, `etf-rod-intraday-momentum-timed` and `spy-intraday-momentum-timed` under HRP. HRP moved the whole book between the sleeves as each one went in and out of the market, so the book traded about twice as much as 1/N.
2. **`equities-hourly-three-rules-equal`** gave the same three sleeves a third each. This halved the turnover, but `etf-rod-intraday-momentum-timed` lost almost all of its capital on Alpha Vantage's bars, so the book lost too (Sharpe −22.14 over cash).
3. **`equities-hourly-two-rules-equal`** dropped that sleeve and gave the other two half each. It made −2.6% a year against bills' +2.0%, with a Sharpe ratio over cash of −0.51. Its write-up found that both members earn less than bills, and that costs take 141% of the Sharpe ratio before costs. The book turned over 28.1% of its value a bar on mean, because each member trades on every day: the overnight sleeve buys IWM and EEM at each close, and the SPY sleeve holds SPY in each day's last half hour.

So what failed in the last trial is the members' trading, not the weighting. Each member's own family has later revisions that trade on fewer days. This revision changes one thing from `equities-hourly-two-rules-equal`: each member is replaced by the member of its own family with the lowest mean turnover a bar in its committed record. Equal weights stay.

- In the family `equity-etf-overnight`, that is `eem-overnight-deep-daytime-selloff` (turnover 0.033 a bar, against `equity-etf-overnight`'s daily trade). It buys EEM at the 16:00 close only after a daytime return below −1.5 standard deviations of its last 140 hourly returns, and holds it to 10:30.
- In the family `spy-intraday-momentum`, that is `spy-intraday-momentum-large-move` (turnover 0.080 a bar, against `spy-intraday-momentum-timed`'s 0.284). It holds SPY, long or short, from 15:30 to 16:00, only when the morning return is larger than SPY's hourly volatility and the 13:30 hour agrees with it.

**Hindsight.** I read each family's records before this thesis, so I knew each candidate's result, not only its turnover. The rule "lowest turnover in the family" is fixed and names one member in each family, but the choice of that rule was made after I saw the results. The two members chosen are not the two with the best Sharpe ratios: `equity-etf-overnight-turn-of-month` has a higher Sharpe ratio in the first family (+0.20 against +0.09). Count this unit as the fourth trial of the family, and read its result with that in mind.

## The claim

With equal weights, `eem-overnight-deep-daytime-selloff` and `spy-intraday-momentum-large-move` give one book whose Sharpe ratio over cash is higher than its best member's alone, and higher than `equities-hourly-two-rules-equal`'s −0.51.

## The mechanism

The two sleeves never hold at the same time: the SPY sleeve holds from 15:30 to 16:00, and the EEM sleeve from the 16:00 close to 10:30. Each one is out of the market on most days. So their returns are almost uncorrelated, and the book's volatility is lower than the mean of theirs.

The book's turnover is about half the sum of its members', about 0.06 a bar, against 0.281 in the last trial. So its costs fall by about four fifths. If the costs were what took the last book's edge, the book should now earn about bills or more.

Who loses: for the EEM sleeve, the sellers who take a price in New York after a US-day selloff while the Asian markets that hold most of EEM's stocks are closed (Lou, Polk and Skouras, 2019, and Nagel, 2012, as the member's write-up gives them). For the SPY sleeve, the investors who rebalance late in the day after a large morning move (Gao, Han, Li and Zhou, 2018). The portfolio adds no edge of its own.

## The sources

- DeMiguel, Garlappi and Uppal (2009), reviewed in `docs/literature/optimal-versus-naive-diversification.md`: 1/N is hard to beat out of sample. The spec has no `source`, because the rule is not taken from it, and its samples end long before this run's data.
- The members' sources: Lou, Polk and Skouras (2019), reviewed in `docs/literature/overnight-intraday-tug-of-war.md`, and Gao, Han, Li and Zhou (2018), reviewed in `docs/literature/market-intraday-momentum.md`. Each member's spec gives its own `source` dates (sample end 2013).
- The three revised units and the committed records of each member.

## What the dependency graph says

The rule rests on no edge from the graph. No ticker report exists for EEM or SPY in `docs/tickers/`. The spec has no `edges`.

## The exact rule

- Strategies: `eem-overnight-deep-daytime-selloff` and `spy-intraday-momentum-large-move`, each run with its own parameters and tickers.
- Weighting: `equal`. Each sleeve has half of the book at each hourly bar, whether it holds an ETF or bills. The weighting reads no window.
- Rebalance: at each hourly bar, by the portfolio harness. The tickers are different, so no orders net.
- Costs: Interactive Brokers' US stock fees and spreads (`ibkr-us-stocks`), as for each member, and the UK tax regime. Idle cash earns the three-month bill rate (`DTB3`).
- Benchmark: the harness's default for a portfolio, 1/N of the members' tickers (EEM and SPY) bought and held.

## The result expected, and what refutes it

From the members' committed records (2000 to 2026): `eem-overnight-deep-daytime-selloff` makes +2.2% a year with a volatility of 7.7%, and `spy-intraday-momentum-large-move` makes +1.4% a year with a volatility of 3.1%, against bills' about +2.0%. If the two are uncorrelated, a half-and-half mix makes about +1.8% a year with a volatility of about 4.2%, a little below bills.

Expected: the book's Sharpe ratio over cash is near −0.05: above the last trial's −0.51, because it trades much less, but below its best member's (the EEM sleeve, near +0.09). The SPY sleeve earns less than bills, and a mix with a sleeve that earns less than bills does not raise the Sharpe ratio of the better one. The verdict expected is rejected.

Refuted if the book's Sharpe ratio over cash is at or below its best member's on the same bars. The mechanism is refuted if the book's mean turnover a bar is not below 0.10, or if its Sharpe ratio over cash is not above the last trial's −0.51. The book is not a candidate unless its deflated Sharpe ratio is at or above the harness's level and its excess over the benchmark after costs is above 0.
