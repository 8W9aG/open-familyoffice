# Sell the S&P 500 iron condor only while options are dear

Draw `draw-1224075501`: an explore draw for a monthly strategy in the options market. This thesis is committed before any test.

## In brief

- **Claim:** Selling both sides of the S&P 500's options pays while they price in more volatility than stocks have just had.
- **Rule:** Each month, hold the copied iron condor while the VIX is above SPY's realised volatility over 21 days, else bills.
- **Result:** Return of +3.8% a year against bills' +2.6% from 1993 to 2026, with a drawdown of 16%; rejected.

## The claim

At the start of each month, hold `CBOE-CNDR` (bills, with a one-month 20-delta put and call sold on the S&P 500, and a 5-delta put and call bought) while the VIX is above the volatility that `SPY` realised over the last 21 trading days. Hold bills otherwise. After costs, this earns more than bills. It also earns a higher Sharpe ratio than `CBOE-CNDR` bought and held, with a smaller maximum drawdown.

## The mechanism

Buyers of index options pay, on average, more than the options turn out to be worth. That is the variance risk premium. Those who buy for protection or for leverage lose to the seller.

- **Why the condor.** The seller of an iron condor collects the premium on both sides of the market, so the position has little stock exposure on the day that it opens. The two bought options bound the loss of each month. A covered call is mostly stocks, and that hides the premium.
- **Why the switch.** When the VIX is below realised volatility, the market has just moved more than the options price in. The seller is paid too little for the turbulence at hand, so the rule holds bills.

Against it: the condor sells the 20-delta options and buys the 5-delta ones. The far put is the dearest part of the smile, so the bought options give back part of the premium. Four options trade at each roll, and the registry charges 4.9 basis points for them, about 0.6% a year. A large move in either direction costs the seller, and a strong rise is such a move.

## The sources

- Carr, P. and Wu, L. (2009). Variance Risk Premiums. *Review of Financial Studies* 22(3). Its review is `docs/literature/variance-risk-premiums.md`. It is the main source. It finds that selling the S&P 500's variance over 30 days earned a large premium, from January 1996 to February 2003. It was published online on 10 April 2008. It trades no real swap, and its sample holds no large crash.
- Bollerslev, T., Tauchen, G. and Zhou, H. (2009). Expected Stock Returns and Variance Risk Premia. Its review is `docs/literature/expected-stock-returns-variance-risk-premia.md`. It measures the premium as this rule does, from the VIX and the variance of the last month. It uses it to predict stock returns, not the option seller's returns.
- Israelov, R. and Nielsen, L. N. (2015). Covered Calls Uncovered. Its review is `docs/literature/covered-calls-uncovered.md`. It finds a Sharpe ratio of 0.98 before costs for the hedged short call, from 1996 to 2014.

None of them tests an iron condor or this switch.

**Hindsight.** I read the write-ups of `covered-call-when-options-dear` and `vwehx-variance-premium` before I wrote this. Both use the same signal, for a quarter. The first found that the switch helped a covered call a little, and that it did not make it better than stocks. It names the hedged short option as the part that it could not test, and this draw follows from that. I know that realised volatility was above the VIX in the autumn of 2008 and in March 2020. I haven't read the returns of `CBOE-CNDR`. Cboe launched the index in 2015, so its values before then are a back-test that Cboe chose to publish.

## What the dependency graph says

`CBOE-CNDR` and `SPY` have no report in `docs/tickers/`. The current graph and the suggested edges of the build as of 2020-01-01 hold no edge onto `CBOE-CNDR`. So the thesis uses no edge, and the spec sets no `edges`.

## The exact rule

- Ticker: `CBOE-CNDR`. Benchmark: bills (`cash`), because the condor's collateral is bills.
- Read without trading: `SPY`'s closes from Yahoo Finance, and FRED's `VIXCLS`, as known then.
- Rebalance: monthly, on daily bars.
- Condition: `ratio(series(fred.VIXCLS), volatility(series(yahoo-finance.SPY, Close), window)) > $annual`. When it is true, all in `CBOE-CNDR`. When it is false, all in bills.
- Parameters: `window: 21` bars, about the month that the VIX covers. `annual: 1587.45` is 100 × √252, which puts a daily standard deviation in the VIX's units. Neither is tuned, and this draw will try no other value.
- The rule trades at the start of the month, and the index rolls on the third Friday. So the rule can enter a condor that is two weeks old, with stock exposure of its own.

## The result expected, and what refutes it

Expected: the rule holds the condor for 80% to 90% of the months. Its volatility is under 10% a year, and its beta to `SPY` is small. The Sharpe ratio is between 0.2 and 0.5.

Refuted if any of these is true:

- The mean return over bills after costs is at or below zero.
- The net Sharpe ratio is at or below that of `CBOE-CNDR` bought and held on the same days.
- The maximum drawdown is not smaller than that of `CBOE-CNDR` bought and held.
- In the months in bills, `CBOE-CNDR` returned more than bills on average.

## The test

`uv run python scripts/backtest.py iron-condor-when-options-dear`, on 2026-12-24. It ran on daily bars from 1993-04-02 to 2026-12-23 (8,486 periods), with costs, the monthly roll cost and UK tax. `SPY` starts in 1993, so the index's values from 1986 to 1992 aren't used. It is the second trial of its family.

**Another draw has the same idea.** `cboe-cndr-variance-premium` (`draw-1224072127`, #4077) reads the same signal on `CBOE-CNDR` for a quarter in place of a month. Its draw came first, and I found it after this test. I wrote this thesis without it. The two are trials of one idea, so this spec names its family, and I reran both units. My first run, before that, counted one trial and had a deflated Sharpe ratio of 0.896. The rule and its returns did not change.

## The result

**Verdict: `rejected`.** The deflated Sharpe ratio is 0.891 over 2 trials, below the level of 0.95. These checks fail too:

- StepM does not reject a zero alpha at a family-wise error of 10%.
- The excess over bills after costs and tax has a one-sided p of 0.27.

The condor's column is a reference that I ran once in the harness's simulator, on the same days and with the same costs. It isn't a unit of the registry.

| | The rule, net | CBOE-CNDR bought and held | Bills |
| --- | --- | --- | --- |
| Total | +246.2% | +230.3% | +135.3% |
| Return a year | +3.8% | +3.6% | +2.6% |
| Volatility | 6.9% | 7.5% | 0.2% |
| Sharpe ratio | +0.22 | +0.19 | |
| Max drawdown | −16.5% | −24.5% | 0.0% |

- **Exposure:** it held the condor 85% of the time, in 46 separate spells.
- **Factors:** the beta to the market is 0.14, and 0.20 when the market falls. The alpha after the Fama–French five factors and momentum is −0.1% a year (standard error 1.1%). So the small return over bills is what that stock exposure would earn.
- **Shared pool:** it doesn't qualify.
- **The quarterly unit:** a Sharpe ratio of +0.23 and a drawdown of 18.5%. So acting each month in place of each quarter changed little.

**Did the thesis hold?** None of its four refutations came true, but none of the four gaps is separated from zero. So the test doesn't support the thesis either.

| Test fixed in the thesis | Result |
| --- | --- |
| Mean return over bills above zero | Yes, +1.4% a year before tax. The 95% interval is −0.8% to +3.4% |
| Sharpe ratio above the condor's | Yes, +0.22 against +0.19. The 95% interval of the gap is −0.09 to +0.15 |
| Drawdown smaller than the condor's | Yes, 16.5% against 24.5% |
| The condor returned no more than bills in the months out | Yes, −0.10% a month on average (standard error 0.25%) |

The intervals come from a circular block bootstrap with blocks of 21 days and 2,000 draws.

**The switch rests on two months.** The rule held bills in 63 of 405 months. The condor beat bills in 36 of them. In June 2002 it lost 6.1% to bills, and in December 2018 it lost 5.3%. Without those two months, the condor beat bills by 0.09% a month in the months out. In the 342 months in the condor, it beat bills by 0.14% a month (standard error 0.11%).

**The premium was in the early years.** These are my own Sharpe ratios over bills, daily ones times √252, so their level differs a little from the table above. They chose nothing in the rule.

| Span | The rule | CBOE-CNDR |
| --- | --- | --- |
| April 1993 to February 2003 | +0.54 | +0.52 |
| March 2003 to 2007 | +0.86 | +0.78 |
| 2008 to 2009 | +0.14 | +0.30 |
| 2010 to 2015 | −0.08 | −0.12 |
| 2016 to 2026 | −0.22 | −0.27 |

- **After the source.** The record's split is at 2003-02-28, the end of the month that the source states. The mean excess over bills fell from 0.014% a period before it to 0.002% after it. The harness's check passes, because 0.002% is above zero.
- **After the launch.** Cboe launched the index in 2015. From 2016, the rule lost 1.5% a year to bills and the condor lost 2.0%. All of the gain is in the years that Cboe back-tested. This test can't tell a choice made with hindsight from a premium that shrank.

**Why it earned so little.** The likely reasons, which this test doesn't separate:

- **The bought options take back premium.** Carr and Wu sell the whole strip of strikes. The condor sells two and buys two.
- **Moves within a month hurt the seller even when the VIX was above realised volatility on the first day.** The condor lost over 6% to bills in each of September 2001, July 2002, January and October 2008, May 2010, August 2011 and October 2014, while the rule held it.
- **The roll costs about 0.6% a year.** That is large against a return over bills of 1.4%.

## What it had to do without

- **Costs before 2008.** `roll_bps` is a mean of quotes from 2008 to 2026. Spreads were probably wider before, so the good years are too good.
- **A daily hedge.** The condor's stock exposure drifts between rolls, and the rule can enter in the middle of the options' life. A hedged position needs single options (#482).
- **Live index values before 2015.**

## Literature

The three sources have their reviews in `docs/literature/`, so this draw opens no literature issue. No new source was read: this was an unattended run.

**Note, 2026-12-24 (`draw-1224103425`): the family now has three trials.** `iron-condor-premium-above-normal` holds the condor only while the premium is above its five-year median, and names this family. It did worse, and was rejected. The rerun gives this unit a deflated Sharpe ratio of 0.750 over 3 trials, against 0.891 over 2 trials. Its returns and its verdict, rejected, did not change.

**Note, 2026-12-24 (`draw-1224193255`): the family now has four trials.** `iron-condor-dear-in-contango` adds a VIX term-structure contango gate (`VIXCLS < VXVCLS`) to this rule, and names this family. It beat this unit over 2008 to 2026 but trailed bills, and was rejected. The rerun gives this unit a deflated Sharpe ratio of 0.651 over 4 trials, against 0.750 over 3 trials. Its returns and its verdict, rejected, did not change.

**Note, 2026-12-25 (`draw-1225053916`): the family now has five trials.** `option-side-variance-premium` holds a covered call while options are dear and a protective put while they are cheap, in place of the condor and bills, and names this family. It was rejected. The rerun gives this unit a deflated Sharpe ratio of 0.394 over 5 trials, against 0.651 over 4 trials. Its verdict, rejected, did not change.
