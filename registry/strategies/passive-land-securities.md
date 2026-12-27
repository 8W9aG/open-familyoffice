# Land Securities, bought and held

A passive reference, added by #4569. It has no signal, so it makes no claim that a test could refute. It is the first unit whose prices are in pence, and it shows that the harness can hold a UK real estate investment trust (REIT).

## In brief

- **Claim:** One UK property company, held for its whole history, shows what a UK taxpayer would have earned in US dollars.
- **Rule:** Buy `LAND.L` once and hold it.
- **Result:** 4.6% a year against SPY's 10.3% from 1993 to 2026, with a drawdown of 88% against 55%; reference.

## The benchmark

The benchmark is `SPY` over the same dates. `IUKP.L`, a fund of UK property companies, is nearer to the stock, but its history here starts only in January 2013.

## The result

The record covers 1993-01-04 to 2026-12-24, after costs, in US dollars.

| Measure | This strategy | SPY |
| --- | --- | --- |
| Return a year | 4.6% | 10.3% |
| Volatility a year | 28.5% | 18.5% |
| Sharpe ratio over bills | 0.20 | 0.53 |
| Maximum drawdown | 87.8% | 55.4% |

The same run in pounds returns 5.1% a year, with a drawdown of 82.5%. The pound's fall against the dollar gives the difference.

**The costs are paid once.** They are 0.5% of the capital, and most of that is the stamp duty on the purchase.

**The payouts are reinvested after the 20% that the REIT withholds.** Each one is taxed as property income, also those from before 2007, when UK REITs began. The harness applies today's tax rules to every date.

**The return is no evidence on property shares.** It is one company, chosen in 2026.

## The verdict

The verdict is `reference`. The strategy claims no edge, so it is neither rejected nor accepted. It writes no trial to the ledger, and no other strategy's deflated Sharpe ratio counts it.
