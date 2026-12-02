# Currency carry on the euro and the dollar

Draw `draw-1202051512`: an explore draw for a monthly strategy in the fx market. This thesis was written before any test.

## The claim

The currency with the higher short-term interest rate tends to earn more than the rate gap costs. So at the start of each month, hold EURUSD long when the euro area's 3-month rate is above the US's, and short when it is below, earning the gap as carry. The book earns more than bills after costs.

## The mechanism

Uncovered interest parity says a high-rate currency should fall by the rate gap, so carry should earn nothing. In practice it falls by less, or rises. Investors are paid to hold high-rate currencies because those currencies fall in crises, when global FX volatility jumps and the carry trade unwinds (Menkhoff, Sarno, Schmeling and Schrimpf 2012). The ones who pay the premium are those who hedge into the low-rate currency, and the ones who lose to the rule are those who hold the low-rate side.

## The sources

- Koijen, R. S. J., Moskowitz, T. J., Pedersen, L. H. and Vrugt, E. B. (2018). Carry. *Journal of Financial Economics* 127(2), 197–225. Reviewed in `docs/literature/carry.md`. Currency carry is the rate gap from one-month forwards. Its long–short across 20 currencies earned 5.29% a year with a Sharpe ratio of 0.68, before costs, with a skewness of −0.68.
- Menkhoff, Sarno, Schmeling and Schrimpf (2012), reviewed in `docs/literature/carry-fx-volatility.md`: carry's losses come when global FX volatility rises.

## The exact rule

- Ticker: EURUSD. It earns the euro rate less the dollar rate each day it is held long, and pays it short (#1081, #1130).
- Horizon: monthly.
- Score: `difference(series(fred.IR3TIB01EZM156N), series(fred.IR3TIB01USM156N))`, the euro area's 3-month interbank rate less the US's, as known at each month's start. Long when it is above zero and short when below (`side: sign`).
- Benchmark: the default, EURUSD bought and held.

The gap's sign has flipped several times, from FRED's monthly values (checked before the test, on the signal only): the dollar rate was higher from 1996-04, the euro rate from 2001-04, the dollar rate from 2004-11, the euro rate from 2007-12 (with one month's exception in 2012-11), and the dollar rate from 2014-09 to now. So the rule is long the euro for about nine of the years since 1996, and short it for the rest, a real test of carry's sign, not buy-and-hold in disguise.

## The result expected, and what refutes it

Expected: a positive mean excess over bills after costs and carry, with a Sharpe ratio well below the paper's 0.68, since one pair has none of the diversification of twenty.

Refuted if the mean excess over bills after costs is at or below zero, or the deflated Sharpe ratio is below the harness's level.
