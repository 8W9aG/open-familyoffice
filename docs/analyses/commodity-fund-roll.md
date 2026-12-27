# The roll cost of front-month commodity funds (2026-12-28)

The headline portfolio P15 has a monthly Sharpe ratio of +1.985 from 2018. This page tests one more source with no clear link to its members. It was committed before any return below was computed.

## The idea

USO and UNG held the nearest oil and gas futures and had to roll them each month. Mou ("Limits to Arbitrage and Commodity Index Investment: Front-Running the Goldman Roll", 2011) finds that such rolls cost index investors money. The 12-month versions of the same funds, USL and UNL, spread their holdings along the curve and lose less. Long the 12-month fund and short the front-month one earns the difference, with little exposure to the price of oil or gas.

## U1, fixed before it runs

- **Pairs:** long USL and short USO, and long UNL and short UNG. A pair starts after 252 days of both funds.
- **Hedge:** the short side is the slope of the 12-month fund's daily return on the front-month fund's, over the last 252 days, from 0 to 1. It is set at the last close of each month and trades at the next close.
- **Weights:** each pair has equal risk, from the past 252 days, with a total of 1 on the long side. Weights reset each month and drift between resets.
- **Costs:** 5 bp a trade on USO and UNG, and 20 bp on USL and UNL, which trade little. The short pays the fee on the broker's list of 27 December 2026. Double costs are the stress.
- **Capital:** half of the long and short sides together, as for C4.
- **Out of sample:** from January 2012, the year after the source.
- **Pass:** a monthly Sharpe ratio of +0.4 or more from 2018, and a return above 0 by two standard errors out of sample.
- **P17, the headline:** P15 with U1, if U1 passes.

## A limit known before the test

USO changed its rules in April 2020, after oil's price fell below 0, and now holds several months. So its roll cost is smaller since then, and the pair may earn less.

## Result: fails

| U1, monthly Sharpe ratio | All years | From 2012 | t | From 2018 | From July 2021 |
| --- | --- | --- | --- | --- | --- |
| With costs | +0.20 | +0.09 | 0.3 | +0.12 | -0.69 |
| No costs | +0.48 | +0.37 | 1.4 | +0.35 | -0.38 |
| Double costs | -0.08 | -0.19 | -0.7 | -0.12 | -1.01 |

U1 lost 20% in 2026. When near prices rise above far ones, the front-month fund gains from its roll, and the pair loses. P17 is not built, and P15 stands at +1.985.
