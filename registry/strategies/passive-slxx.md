# Sterling corporate bonds, bought and held

A passive reference, added by #4599. It has no signal, so it makes no claim that a test could refute. It is the first unit whose prices are in pounds, and it shows that the harness can hold a London-listed UCITS bond fund.

## In brief

- **Claim:** One sterling investment-grade corporate bond fund, held from 2013, shows what a UK taxpayer would have earned in US dollars.
- **Rule:** Hold `SLXX.L` all the time and reinvest its quarterly distributions each month.
- **Result:** 1.1% a year against SPY's 13.9% from 2013 to 2026, with a drawdown of 45.3% against 33.8%; reference.

## The benchmark

The benchmark is `SPY` over the same dates. The fund holds investment-grade sterling corporate bonds, not equities, so SPY shows the opportunity cost of holding sterling credit instead of US stocks.

## The result

The record covers 2013-01-03 to 2026-12-24, after costs, in US dollars.

| Measure | This strategy | SPY |
| --- | --- | --- |
| Return a year | 1.1% | 13.9% |
| Volatility a year | 12.0% | 16.8% |
| Sharpe ratio over bills | 0.00 | 0.84 |
| Maximum drawdown | 45.3% | 33.8% |

The same run in pounds returns 2.9% a year, with volatility of 7.5% and a drawdown of 30.3%. Sterling's fall against the dollar and the exchange rate's swings explain the gap.

**The costs are 0.1% of capital.** The fund is Irish with no UK share register, so purchases pay Interactive Brokers' London commission and no stamp duty.

**The fund is an HMRC reporting fund.** It has held reporting status since June 2010, so gains on disposal take the UK capital gains rate. Ireland withholds nothing on its distributions.

**The history starts in January 2013.** Yahoo Finance has bars from 2008, but no distributions before February 2013, so reads start when distributions do.

## The verdict

The verdict is `reference`. The strategy claims no edge, so it is neither rejected nor accepted. It writes no trial to the ledger, and no other strategy's deflated Sharpe ratio counts it.
