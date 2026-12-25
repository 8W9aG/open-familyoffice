# Sell the S&P 500 iron butterfly only while its wings are wide

Draw `draw-1224193034`: an explore draw for a monthly strategy in the options market. This thesis is committed before any test.

## In brief

- **Claim:** Selling the S&P 500's options with bought options 5% away pays best while volatility is low.
- **Rule:** Each month, hold the copied iron butterfly while the VIX is at or below 17.32, else bills.
- **Result:** Return of +1.3% a year against bills' +2.8% from 1990 to 2026, with a drawdown of 55%; rejected.

## The claim

`CBOE-BFLY` holds bills. Each month it sells an at-the-money put and call on the S&P 500, and buys a 95% put and a 105% call. At the start of each month, hold it while the VIX is at or below 17.32, and hold bills otherwise. At a VIX of 17.32, the bought options sit one standard deviation of a month's move from the sold ones. After costs, this earns more than bills. It also earns a higher Sharpe ratio than `CBOE-BFLY` bought and held, with a smaller maximum drawdown.

## The mechanism

Buyers of index options pay, on average, more than the options turn out to be worth. The seller of the butterfly collects that variance risk premium, and the bought options bound the loss of each month.

**The bought options are at fixed distances, and that is the idea.** Their strikes are 5% away, whatever the volatility. So the same position is two different trades:

- **When volatility is low,** 5% is a long way. The bought options are cheap and cancel little. The seller really sells volatility.
- **When volatility is high,** 5% is a small move. The bought options cancel most of what was sold. What is left is close to a bet that the index ends near the strike. It collects little of the premium, and it still pays to trade four options.

Black–Scholes gives the size, with no smile and a life of one month. The registry's cost of a roll is 23.8 basis points. The last column is how far implied volatility must be above realised volatility to pay for one roll.

| VIX | Distance to the wings, in standard deviations | Vega left after the wings | Gap that pays for a roll |
| --- | --- | --- | --- |
| 12 | 1.44 | 65% | 1.6 points, 13% of the VIX |
| 17.32 | 1.00 | 39% | 2.6 points, 15% of the VIX |
| 25 | 0.69 | 21% | 4.8 points, 19% of the VIX |
| 40 | 0.43 | 9% | 11.5 points, 29% of the VIX |

If the premium is about the same share of the VIX at each level, the net pay for a roll is best when the VIX is low. Those who buy index options for protection or for leverage lose to the seller.

Against it:

- The gap in points is small when the VIX is low, and it may be a smaller share too.
- A calm market can break. The largest loss of a butterfly, as a share of its collateral, is greater when it collected a small premium.
- A calm market often rises for months, and a rise beyond the premium costs the seller.
- The roll costs about 2.9% a year. That is large against any premium that the repo's tests have found.

## The sources

- Carr, P. and Wu, L. (2009). Variance Risk Premiums. *Review of Financial Studies* 22(3). Its review is `docs/literature/variance-risk-premiums.md`. It is the main source. It finds that selling the S&P 500's variance over 30 days earned a large premium. Its data run from January 1996 to February 2003, and it was published online on 10 April 2008. It trades no real swap, and its sample holds no large crash.
- Derman, E. and Miller, M. (2016). The Volatility Smile. Its review is `docs/literature/volatility-smile.md`. It gives the profit of a hedged option as a sum of gamma times the gap between implied and realised variance. That is why the vega left after the wings matters.

Neither tests a butterfly or this switch. The step from the wings' distance to a level of the VIX is this draw's own.

**Hindsight.** I read the write-ups of the three units on `CBOE-CNDR` before I wrote this. They sell a similar position when the VIX is above realised volatility, and all three were rejected. They found that the condor earned most of its return over bills before 2008, and lost to bills from 2016. I also know that the VIX was low for most of 1992 to 1996, 2004 to 2006 and 2012 to 2019. I haven't read any return of `CBOE-BFLY`. Cboe launched the index in 2015, so its values before then are a back-test that Cboe chose to publish.

**Family.** The rule holds another index, for another reason, and reads no realised volatility. So it starts a family of its own.

## What the dependency graph says

`CBOE-BFLY` has no report in `docs/tickers/`, and the suggested edges of the build as of 2020-01-01 hold none onto it. The thesis uses no edge, and the spec sets no `edges`.

## The exact rule

- Ticker: `CBOE-BFLY`. Benchmark: bills (`cash`), because the butterfly's collateral is bills.
- Read without trading: FRED's `VIXCLS`, as known then.
- Rebalance: monthly, on daily bars.
- Condition: `series(fred.VIXCLS) <= $ceiling`. When it is true, all in `CBOE-BFLY`. When it is false, all in bills.
- Parameter: `ceiling: 17.32`. It is 5 × √12, the VIX at which 5% is one standard deviation of a month's move. It comes from the contract and not from returns. This draw will try no other value.
- The rule trades at the start of the month, and the index rolls on the third Friday. So the rule can enter a butterfly that is two weeks old, with stock exposure of its own.

## The result expected, and what refutes it

Expected: the rule holds the butterfly for about half of the months, and its volatility is under 7% a year. The Sharpe ratio is between 0 and 0.4. The repo's tests of the condor make a rejection likely.

Refuted if any of these is true:

- The mean return over bills after costs is at or below zero.
- The net Sharpe ratio is at or below that of `CBOE-BFLY` bought and held on the same days.
- The maximum drawdown is not smaller than that of `CBOE-BFLY` bought and held.
- In the months in bills, `CBOE-BFLY` returned over bills at least as much on average as in the months that the rule held it.

## The test

`uv run python scripts/backtest.py iron-butterfly-when-wings-are-wide`, on 2026-12-24. It ran once, on daily bars from 1990-02-02 to 2026-12-23 (9,285 periods), with costs, the monthly roll cost and UK tax. FRED's VIX starts in 1990, so the index's values from 1986 to 1989 aren't used. It is one trial, and the only one of its family. No parameter changed after the thesis.

## The result

**Verdict: `rejected`, and the thesis is refuted.** The deflated Sharpe ratio is 0.147 over 1 trial, against the level of 0.95. These checks fail too:

- StepM does not reject a zero alpha at a family-wise error of 10%.
- The excess over bills after costs and tax has a one-sided p of 0.95.
- The maximum drawdown is over the cap of 50%.

The table is net of costs and before UK tax. The butterfly's column is a reference that I ran once in the harness's simulator, on the same days and with the same costs. It isn't a unit of the registry.

| | The rule | `CBOE-BFLY` bought and held | Bills |
| --- | --- | --- | --- |
| Total | +60.5% | +25.3% | +177.9% |
| Return a year | +1.3% | +0.6% | +2.8% |
| Volatility | 7.2% | 11.0% | 0.2% |
| Sharpe ratio | −0.17 | −0.14 | |
| Max drawdown | −54.6% | −71.0% | 0.0% |

**Did the thesis hold? No.** Three of its four refutations came true:

| Test fixed in the thesis | Result |
| --- | --- |
| Mean return over bills above zero | **No**, −1.2% a year. The 95% interval is −3.5% to +1.0% |
| Sharpe ratio above the butterfly's | **No**, −0.17 against −0.14. The 95% interval of the gap is −0.28 to +0.22 |
| Drawdown smaller than the butterfly's | Yes, 54.6% against 71.0% |
| The butterfly did worse in the months out than in the months held | **No**, −0.12% a month over bills in the months out, against −0.15% |

The intervals come from a circular block bootstrap with blocks of 21 days and 2,000 draws. The rule's drawdown is smaller because it held the butterfly for only half of the days. That is less exposure, and not better timing.

**The VIX's level did not separate good months from bad ones.** The rule held the butterfly in 219 of 443 months. The gap between the months held and the months out is −0.03 percentage points a month, with a standard error of 0.30. Before costs, the butterfly beat bills by 0.09% a month in the months held and by 0.13% in the months out. The table in the mechanism needs the opposite order. So the test gives no support to the idea, and it is too noisy to rule out a small effect.

**Costs decide the sign, but not the verdict.** Before costs, the rule made +3.3% a year, which is 0.5 percentage points above bills. The rolls and the 41 entries took 2.0 points a year. With no costs at all, the rule's Sharpe ratio is about +0.10.

**The premium was in the early years.** These are my own Sharpe ratios over bills, daily ones times √252. They chose nothing in the rule.

| Span | The rule, net | The rule, before costs | `CBOE-BFLY`, net |
| --- | --- | --- | --- |
| February 1990 to February 2003 | +0.27 | +0.53 | +0.36 |
| March 2003 to 2007 | +0.27 | +0.60 | +0.20 |
| 2008 to 2009 | in bills | in bills | +0.13 |
| 2010 to 2015 | −0.47 | −0.20 | −0.66 |
| 2016 to 2026 | −0.60 | −0.30 | −0.59 |

- **After the source.** The record's split is at 2003-02-28, the end of the month that the source states. The mean excess over bills fell from +0.006% a period before it to −0.011% after it, and the harness warns that the edge was absent.
- **After the launch.** Cboe launched the index in 2015. From 2016, the rule lost 2.7% a year while bills earned 2.4%. The good years are all in Cboe's back-test. This test can't tell a choice made with hindsight from a premium that shrank.
- **The drawdown** ran from April 2010 to July 2024.

**Why it failed.** The likely reasons, which this test doesn't separate:

- **The position is not hedged.** The table in the mechanism counts vega alone. Between rolls, the index moves away from the strike, and the butterfly becomes a bet on its direction. The months out had a standard deviation of 3.5% against 2.7%, so high volatility did not make the position quiet.
- **Calm months broke.** The rule's worst months against bills were October 2014 (−8.8 points), January 2018 (−8.3) and October 2018 (−8.0). Each began with the VIX under the ceiling.
- **The roll is dear.** It costs 23.8 basis points for a position that earned about 9 basis points a month over bills before costs.

The factor model finds the same: after the Fama–French five factors and momentum, the alpha is −1.5% a year (standard error 1.2%), with a beta to the market of 0.02. It does not qualify for the shared pool.

**What I expected and what came.** The share of months held (49%) was as expected. The volatility was 7.2%, just above the 7% that I gave. The Sharpe ratio was below my range of 0 to 0.4.

**2026-12-25 (family rerun).** Adding `iron-butterfly-wide-wings-rich-vol` brought the family to 2 trials. The rerun updated the deflated Sharpe ratio from 0.147 to 0.100, and the verdict stays `rejected`.

## What it had to do without

- **Costs before 2008.** `roll_bps` is a mean of quotes from 2008 to 2026. Spreads were probably wider before, so the good years are too good. The `wanted` entry would measure them.
- **A daily hedge.** The rule can enter in the middle of the options' life, with stock exposure. A hedged position needs single options (#482).
- **Live index values before 2015.**
- **Clean marks.** `CBOE-BFLY` rose 6.8% on 2022-05-31 and fell 5.9% the next day, and it made a similar pair of moves on 2020-08-31 and 2020-09-01. The rule held bills on all four days. The pairs nearly cancel in the reference column, but they move the butterfly's return between two months that are both out.

## Literature

Both sources have their reviews in `docs/literature/`, so this draw opens no literature issue. No new source was read: this was an unattended run.
