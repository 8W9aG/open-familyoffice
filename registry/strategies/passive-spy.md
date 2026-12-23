# The US stock market, bought and held

A passive reference, added by #3933. It has no signal, so it makes no claim that a test could refute.

## In brief

- **Claim:** SPY held for its whole history shows what an investor earns with no signal.
- **Rule:** Hold SPY, and reinvest its cash dividends each month.
- **Result:** 10.3% a year against cash's 2.6% from 1993 to 2026, with a drawdown of 55%; reference.

## The benchmark

`SPY` alone can't be compared with `SPY`, so the benchmark is cash at the bill rate. The gap is what the US stock market paid over bills.

## The result

The record covers 1993-02-01 to 2026-12-22, after costs.

| Measure | This strategy | Cash |
| --- | --- | --- |
| Return a year | 10.3% | 2.6% |
| Volatility a year | 18.5% | 0.2% |
| Sharpe ratio over bills | 0.53 | – |
| Maximum drawdown | 55.4% | 0.0% |

Dividends are why it rebalances monthly. `SPY`'s dividends have known pay dates, so the harness pays them into cash. With `rebalance: none` they stayed there, and the mean exposure fell to 90%.

## The verdict

The verdict is `reference`. The strategy claims no edge, so it is neither rejected nor accepted. It writes no trial to the ledger, and no other strategy's deflated Sharpe ratio counts it.
