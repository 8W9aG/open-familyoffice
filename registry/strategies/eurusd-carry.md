# Currency carry on the euro and the dollar

Draw `draw-1202051512`: an explore draw for a monthly strategy in the fx market. This thesis was written before any test.

## In brief

- **Claim:** The currency with the higher short-term rate earns more than the rate gap costs, so a carry rule beats bills.
- **Rule:** At the start of each month, hold EURUSD long if the euro area's 3-month rate is above the US's, else short.
- **Result:** Sharpe +0.11 against EURUSD's -0.09 from 2003 to 2026, with a drawdown of 29% against 39%; rejected.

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

## The result

The test: `scripts/backtest.py eurusd-carry`, on Yahoo's daily EURUSD from 2003-12-02 to 2026-12-02 (5,968 periods), with both rates as known at the time, the pair's carry, idle cash at the three-month bill rate and UK tax. Yahoo's EURUSD starts in December 2003, so most of the euro-high spell of 2001 to 2004 falls before the sample. The rule was long the euro from 2003-12 to 2004-11 and from 2007-12 to 2014-09, and short it otherwise.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.744 against the level 0.95. StepM doesn't reject a zero alpha. The mean excess over EURUSD after costs and tax is +0.000004 a period, and over cash −0.000011.

| Metric | Strategy, net | EURUSD bought and held |
| --- | --- | --- |
| Total | +23.0% | +24.1% |
| A year | +0.9% | +0.9% |
| Volatility | 11.1% | 9.7% |
| Sharpe ratio | +0.14 | +0.15 |
| Max drawdown | −43.4% | −32.9% |

Mean gross exposure was 99.9%. Costs came to 12.6% of capital.

**The thesis did not hold.** It named a mean excess over bills at or below zero, or a DSR under the level, as refutations, and both apply. With the carry it earned, the rule did about as well as holding EURUSD, and no better than bills, with a deeper drawdown. One pair's carry, switched a handful of times in 23 years, had none of the diversification behind the paper's Sharpe ratio of 0.68 across twenty currencies.

## What it did without

- **A cross-section.** One pair against the paper's twenty currencies. A carry rule over several pairs needs each pair's own two rates, which the grammar can't read per ticker (#1188).
- **The early years.** Yahoo's EURUSD starts in December 2003.
- **An FX cost model.** The harness charges FX fills on the stock venue (#1189).

## Literature issues opened

None. Its sources are reviewed already (`docs/literature/carry.md`, `carry-fx-volatility.md`).

## Rerun with a spread in every month (2026-12-27, #1358)

Yahoo's daily bars of a currency pair have no high or low after 2010-08-03, so the harness can't estimate a spread from them. The registry's quoted spreads held only from 2024. So each fill of a pair from 2010-09 to 2023-12 paid no spread. The quoted spreads now hold from 2010-09-01 (`registry/README.md`, `spread`). Only a fill before that date still pays an estimate from the bars' ranges, so an older remark here on estimated spreads up to 2024 holds only up to 2010-08. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +1.19% | +1.18% |
| Sharpe ratio, net | -0.024 | -0.024 |
| Maximum drawdown | -39.0% | -39.0% |
| Costs, of capital | 1.4% | 1.5% |
| Deflated Sharpe ratio | 0.176 | 0.177 |

The verdict does not change.

## Rerun with no hole in the interbank rates (2027-01-01, #2764)

ALFRED kept no vintage of the OECD's interbank rates for months at a time. The store now dates each value in such a hole by the series' usual lag, which is an estimate. The old run read the euro's rate for December 2013 until January 2018. So it stayed long the euro until March 2016. The new one sells the euro from November 2014, when the euro's rate as known fell below the dollar's. In 2014 to 2017 the rule returns −3.6%, where it returned −27.2%. The Sharpe ratio is now above zero. It is still too small to tell from luck. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +1.18% | +2.42% |
| Sharpe ratio, net | −0.024 | +0.113 |
| Maximum drawdown | −39.0% | −29.3% |
| Deflated Sharpe ratio | 0.177 | 0.473 |

The verdict does not change.
