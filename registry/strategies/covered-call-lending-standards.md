# A covered call while banks ease their lending standards

Draw `draw-1225004819`: an explore draw for a quarterly strategy in the options market. This thesis is committed before any test.

## In brief

- **Claim:** A covered call earns more for its risk in the quarters after banks tighten their business-loan standards less than before.
- **Rule:** Each quarter, hold `CBOE-BXMD` while the Fed survey's net tightening fell, else bills.
- **Result:** Sharpe +0.60 against CBOE-BXMD's +0.60 from 1990 to 2026, with a drawdown of 32% against 47%; candidate.

## The claim

At the start of each quarter, read the net share of US banks that tightened their standards for business loans in the Federal Reserve's survey. When it is lower than in the survey before, hold `CBOE-BXMD`: the S&P 500 with a one-month 30-delta call sold against it each month. Otherwise hold Treasury bills. This earns a higher net Sharpe ratio than `CBOE-BXMD` bought and held, with a smaller maximum drawdown.

## The mechanism

- **A covered call is a short put.** By put-call parity, stock with a call sold against it pays as bills with a put sold. The seller earns a small, steady premium and bears each large fall.
- **A risky corporate bond is also a short put.** Merton (1974) prices a firm's debt as riskless debt less a put on the firm's assets. So high-yield bonds and covered calls hold the same kind of risk: both lose when the value of firms falls far.
- **Bank credit moves that risk.** Lown and Morgan (2006) find that shocks to lending standards go with changes in business loans and in real output. When banks tighten more, firms that must refinance are closer to default, and the put that both holders have sold is worth more. When the tightening falls, the reverse happens.
- **The project's own result.** `vwehx-lending-standards` holds high-yield bonds by this same signal. Its Sharpe ratio is above that of its fund from 1990 to 2026, but most of that edge comes from 2008.
- **Who loses.** Holders who sell calls for income through a tightening cycle, because the income is steady and the survey is slow. They bear the falls for an unchanged premium.

Against it: the survey is public to all some weeks after the quarter starts, and index options are among the most watched markets. The premium is also highest just after a crash, when banks still tighten, so the rule misses the best months to sell. And a covered call is mostly stock. The signal may time only the stock, and say nothing about the option.

## The sources

- Lown, C. and Morgan, D. P. (2006). The credit cycle and the business cycle: new findings using the loan officer opinion survey. *Journal of Money, Credit and Banking* 38(6). The project has read its abstract only, for `hyg-lending-standards`. The abstract gives no sample end, so none is given here. It is about loans and output, not options. Its literature issue is #1628.
- Merton, R. C. (1974). On the pricing of corporate debt: the risk structure of interest rates. *Journal of Finance* 29(2). It is cited for its model, from general knowledge, and it was not read for this unit. Its literature issue is #3898.
- Israelov, R. and Nielsen, L. N. (2015). Covered Calls Uncovered. Its review is `docs/literature/covered-calls-uncovered.md`. It finds that a covered call earns a stock premium and a short-volatility premium, and that its timing of the stock market adds risk with no return.

None of them tests this rule. The step from bank standards to a covered call is this draw's own.

**Hindsight.** This is not a blind test. I know the results of the same signal on high-yield bonds, crypto, currencies and commodities. I know that banks tightened through 2000, 2007 to 2008, early 2020 and 2022, and that stocks fell in or after each. I have also seen the full-period returns of `CBOE-BXMD` in other units. I have not computed the return of this rule. Because the signal was chosen after those results, the one trial that the ledger counts is too few.

## What the dependency graph says

`CBOE-BXMD` has no report in `docs/tickers/`. The report on `DRTSCILM` says that the latest build has no usable edge from it, and `registry/graphs/suggested-edges.json` is empty. The thesis uses no edge, and the spec sets no `edges`.

## The exact rule

- Ticker: `CBOE-BXMD`. Benchmark: `CBOE-BXMD` bought and held, the default.
- Rebalance: quarterly, on daily bars. The harness reads the closes to the day before, and fills at the close.
- Signal: `series(fred.DRTSCILM) < lag(series(fred.DRTSCILM), surveys)`. When it is true, all in `CBOE-BXMD`. Otherwise, all in bills.
- Parameter: `surveys: 1`, as in `vwehx-lending-standards`. It is not tuned, and this draw will try no other value.
- Each survey is read as it was public then. ALFRED's vintages of `DRTSCILM` start in April 2010. Each earlier survey counts from an estimated release: its own date plus the median lag since.
- Costs: the registry's roll cost and spread of `CBOE-BXMD`. Both come from quotes since 2008, so they are too low for the years before.

`CBOE-BXMD` is chosen before the other covered call and put-writing indices for its history: Cboe's file has it from 1986, so the test holds every cycle of the survey since 1990.

## The result expected, and what refutes it

Expected: in the covered call about half of the time, with a lower return than `CBOE-BXMD`, and a volatility and a drawdown far below its. Most of the gain should come from 2008, with less from 2000 to 2002. The check on the mean excess return over `CBOE-BXMD` will probably fail even if the thesis holds, because the rule gives up the stock premium for half of the time.

Refuted if any of these is true:

- The net Sharpe ratio over bills is at or below that of `CBOE-BXMD`.
- The maximum drawdown is not smaller than that of `CBOE-BXMD`.
- With the days from 2007-07-01 to 2009-12-31 left out, the Sharpe ratio over bills is at or below that of `CBOE-BXMD` on the same days. Then the edge is one crisis.
- The mean daily return of `CBOE-BXMD` over bills is no higher on the days that the rule holds it than on the days that it does not.

One more comparison tests the mechanism, and not the rule. The same signal on `SPY` gives its own gain in Sharpe ratio over `SPY` held. If that gain is as large as the one on `CBOE-BXMD`, the signal times stocks, and the sold option adds nothing.

## The result

The test: `scripts/backtest.py covered-call-lending-standards`, on Cboe's daily index values and FRED's `DRTSCILM`, from 1990-10-02 to 2026-12-23 (9,118 periods). It is one trial, in a family of its own.

**Verdict label: candidate.** The deflated Sharpe ratio is 1.000 against the level 0.95, over one trial. That tests the return against bills, and the signal came from earlier units, so the count is too low. The check against the benchmark fails. After costs and UK tax, the monthly Sharpe ratio over bills is 0.049 below that of `CBOE-BXMD` (one-sided p 0.86).

From the harness's record, net of costs and before UK tax:

| Metric | This rule | `CBOE-BXMD` held |
| --- | --- | --- |
| Total | +1,569.3% | +3,363.7% |
| A year | +8.1% | +10.3% |
| Volatility | 9.7% | 15.4% |
| Sharpe ratio | +0.601 | +0.598 |
| Max drawdown | −32.0% | −47.1% |

The rule held the covered call for 52% of the time, and switched 60 times.

**Did the thesis hold? No.** One of its four refutations came true. Without the financial crisis, the gap in the last row of this table is also almost gone:

| Test fixed in the thesis | Result |
| --- | --- |
| Sharpe ratio above that of `CBOE-BXMD` | Yes, by 0.004, which is no real gap |
| Maximum drawdown smaller | Yes, 32.0% against 47.1% |
| Sharpe ratio above it without 2007-07-01 to 2009-12-31 | **No**, +0.51 against +0.64 |
| `CBOE-BXMD` returns more over bills on the days held | Yes, 10.7% a year against 5.7%. Without the crisis, 9.3% against 8.6% |

The figures from here on are my own computations from the record's daily returns, exposures and bill rates. Their Sharpe ratios are over bills, with no adjustment for autocorrelation. So over the whole test they give +0.57 against +0.54, not the record's two figures.

**The edge is one crisis.** The rule was in bills from 2007-10-02 to 2009-04-01, while `CBOE-BXMD` lost 37% against bills. By span:

| Span | This rule | `CBOE-BXMD` held |
| --- | --- | --- |
| 1990 to 2006 | +0.44 | +0.68 |
| 2007-07 to 2009 | +1.40 | −0.03 |
| 2010 to 2019 | +0.43 | +0.75 |
| From 2020 | +0.88 | +0.48 |

**The survey raised many false alarms.** The rule left the covered call for 30 spells. `CBOE-BXMD` returned less than bills in only 6 of them: in 1999, 2000 to 2001, 2007 to 2009, 2014 to 2015, 2019 to 2020, and 2022 to 2023. In the other 24 the rule missed a gain, the largest of them 29% from October 1998 to April 1999.

**It did not avoid the slow fall of 2000 to 2002.** From 1998 to 2002 the rule's Sharpe ratio was −0.22 against +0.04. The net tightening fell while stocks still fell, so the rule went back in too early. Its maximum drawdown of 32.0% is from those years.

**The gap is not separated from zero.** A circular block bootstrap, with blocks of 63 days, gives a 95% interval of −0.24 to +0.33 for the gap in Sharpe ratio. The interval for the return on days held less days not held is −3.3 to +13.5 points a year.

**The mechanism has no support.** On the 8,232 days from 1994-04-05 that both have, the signal adds 0.020 to the Sharpe ratio of `CBOE-BXMD` and 0.005 to that of `SPY`. The gain is larger on the covered call, as the thesis asked. But the 95% interval of the difference is −0.06 to +0.09, and the two have a daily correlation of 0.95. So this test can't tell a signal for the sold option from one for stocks. This comparison charges `SPY` half a basis point a switch.

**After the source.** Over the 5,023 periods after 2006, the harness's split gives a Sharpe ratio of +0.94 against +0.63, without subtracting bills. The mean excess was −0.004% a period, so the harness warns that the edge was absent. The higher Sharpe ratio comes from 2008, 2020 and 2022.

**What I expected and what came.** The time in the market, the lower return and volatility, and the gain in 2008 were as expected. I expected a smaller gain from 2000 to 2002, and there was none.

## What it did without

- **The survey's release dates before 2010.** They are estimates. The `wanted` entry would give the real ones.
- **Costs before 2008.** The roll cost and spread come from quotes of 2008 to 2026. Spreads were wider before, so the early results are too good for both columns.
- **Live index values for the early years.** Cboe back-tested the values from before the index's launch.

## Literature issues opened

None. Lown and Morgan (2006) has #1628, Merton (1974) has #3898, and the third source has a review. No new source was read: this was an unattended run.
