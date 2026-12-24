# Sell S&P 500 puts and hold VIX calls beside them

Draw `draw-1224203500`: an explore draw for a monthly strategy in the options market. I commit this thesis before any test.

## The claim

Each month, hold half the book in `CBOE-PUT` and half in `CBOE-VXTH`. `CBOE-PUT` holds Treasury bills and sells a one-month at-the-money S&P 500 put. `CBOE-VXTH` holds the S&P 500 and spends 0% to 1% of its value each month on VIX calls. The pair should earn a higher Sharpe ratio than `SPY`, with a smaller drawdown. The VIX calls should also add something that plain stocks beside `CBOE-PUT` don't.

## The mechanism

The seller of an index put is paid implied variance and pays out realised variance. On average the pay is larger. The loser is the investor who buys the put as insurance, and who accepts a poor average return to be rid of the risk.

The premium has a price: the seller loses most in a crash. That is when the book can least afford it, because its stocks fall too.

A VIX call pays in that same state. In a crash, implied volatility jumps, and a call bought far above the VIX can pay many times its cost. So the pair sells the common risk, a month that is a little worse than priced, and buys back part of the rare one. The put premium should pay for the calls.

`CBOE-VXTH` spends nothing on calls when the VIX future is at or below 15 or above 50, and most when it is between 15 and 30. So it stops buying when protection is at its dearest.

**The case against the rule.**

- VIX calls are insurance too, and their sellers want pay. The calls may cost more than the put premium earns, so the pair could sell one dear option and buy a dearer one.
- The two halves don't match. The put loses from any fall in the index. The calls pay only when volatility jumps, so a slow fall, such as 2022, can hurt both halves.
- Both halves hold much the same stock risk. Most of the pair's return is then the return of stocks, with about three quarters of their beta.

## The sources

- **Carr, P. and Wu, L. (2009).** Variance Risk Premiums. *Review of Financial Studies* 22(3), pp. 1311–1341. Reviewed in `docs/literature/variance-risk-premiums.md`. Its sample ends in February 2003, and it was published online on 10 April 2008. It finds that realised variance of the S&P 500 is far below its implied rate on average. It tests no VIX option and no hedge of the seller, so the pair is this thesis's own step.
- **Taleb, N. N. (2012).** Antifragile. Reviewed in `docs/literature/antifragile.md`. It argues for limited losses and open gains. The review notes that the book gives no test of this, so I take it only as the idea.

**Hindsight.** No span of the sample is clean.

- I know that VIX calls paid in March 2020.
- I have read the write-ups of `option-overlay-momentum` and of the put-writing family. They show that option buyers led sellers in October 2008 and in March 2020, and that `CBOE-PUT` had a Sharpe ratio of about +0.52 and a drawdown of 37% from 2007.
- I have not computed any return of `CBOE-VXTH`, or of this pair, before this commit.

## What the dependency graph says

Neither `CBOE-PUT` nor `CBOE-VXTH` has a report in `docs/tickers/`, and the draw suggested no edge. The thesis uses none.

## The exact rule

- **Tickers:** `CBOE-PUT` and `CBOE-VXTH`.
- **Weights:** half the book each, always invested, with no leverage and no signal.
- **Rebalance:** monthly, on daily bars.
- **Benchmark:** `SPY` bought and held.
- **Parameters:** none. Equal shares are the default when nothing is estimated. I will try no other weight.

## The result expected, and what refutes it

I expect a Sharpe ratio 0.05 to 0.15 above that of `SPY`, about three quarters of its volatility, and a lower return a year. From 2009 stocks rose strongly, which hurts a seller of puts. So the gap may be too small for the harness's test of the excess.

The thesis is refuted if any of these is true:

- The monthly Sharpe ratio over bills, after costs and tax, is at or below that of `SPY`.
- The maximum drawdown is not smaller than that of `CBOE-PUT` held alone over the same days. Then the calls did not hedge the seller.
- The pair's Sharpe ratio over bills is at or below that of half `CBOE-PUT` and half `SPY`, rebalanced monthly over the same days. Then the VIX calls added nothing, and only the put premium did. I will compute this comparison outside the harness, and it chooses nothing in the rule.
