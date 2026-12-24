# Sell the S&P 500 iron butterfly only while its wings are wide

Draw `draw-1224193034`: an explore draw for a monthly strategy in the options market. This thesis is committed before any test.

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
| 40 | 0.43 | 9% | 11.6 points, 29% of the VIX |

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
