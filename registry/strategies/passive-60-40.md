# 60% US stocks and 40% Treasuries, rebalanced monthly

A passive reference, added by #3933. It has no signal, so it makes no claim that a test could refute.

## In brief

- **Claim:** A 60/40 book of stocks and Treasuries shows what a common passive core earns with no signal.
- **Rule:** Hold 60% SPY and 40% IEF, reset monthly.
- **Result:** 8.3% a year against SPY's 10.3% from 1993 to 2026, with a drawdown of 47% against 55%. Before IEF lists in July 2002, the book is all SPY; reference.

## The benchmark

The benchmark is `SPY` over the same dates, so the gap is what the Treasuries cost or added.

## The result

The record covers 1993-02-01 to 2026-12-22, after costs.

| Measure | This strategy | SPY |
| --- | --- | --- |
| Return a year | 8.3% | 10.3% |
| Volatility a year | 13.1% | 18.5% |
| Sharpe ratio over bills | 0.51 | 0.53 |
| Maximum drawdown | 46.7% | 55.4% |

`IEF` lists in July 2002. Before then the book is all `SPY`, so the record from 1993 to 2002 isn't a 60/40. The maximum drawdown, from March 2000 to July 2002, falls wholly in that span. From August 2002, with both funds in the book:

| Measure | This strategy | SPY |
| --- | --- | --- |
| Return a year | 7.8% | 10.6% |
| Sharpe ratio over bills | 0.60 | 0.54 |
| Maximum drawdown | 32.6% | 55.4% |

So the Treasuries cost 2.7 points of return a year, and took 23 points off the drawdown.

## The verdict

The verdict is `reference`. The strategy claims no edge, so it is neither rejected nor accepted. It writes no trial to the ledger, and no other strategy's deflated Sharpe ratio counts it.
