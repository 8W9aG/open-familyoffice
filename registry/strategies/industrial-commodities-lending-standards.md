# Energy and base metals while banks ease their lending standards

Draw `draw-1224041318`: an explore draw for a quarterly strategy in the commodities market. This thesis was written before any test.

## In brief

- **Claim:** Energy and base metals earn more per unit of risk in the quarters after banks ease their business-loan standards.
- **Rule:** Each quarter, hold DBE and DBB, half each, while the Fed survey's net tightening of loan standards fell, else bills.
- **Result:** Sharpe +0.44 against the two funds' +0.13 from 2007 to 2026, with a drawdown of 29% against 72%; candidate.

## The claim

At the start of each quarter, hold energy and base metals when the net share of US banks that tighten their standards on business loans is lower than in the survey before. Hold bills otherwise. The claim is that these commodities earn more per unit of risk in the quarters after credit gets easier than they earn on average.

No commodity unit in the registry reads bank credit. `commodity-etfs-financial-conditions` reads an index of market conditions each week. `cyclical-commodities-two-year-rising`, `commodity-futures-restrictive-policy` and `commodities-industrial-production` read rates and output. This rule reads banks' own answers on whether they will lend.

## The mechanism

The Federal Reserve's Senior Loan Officer Opinion Survey asks banks each quarter whether they tightened or eased their standards for business loans. Lown and Morgan (2006) find that shocks to these standards go with changes in business loans and in real output. Firms use loans to build plant, buy equipment and carry stocks of raw materials. So a squeeze in credit cuts the demand for fuel and metals over the next quarters, and firms also run down the stocks that they hold. When the squeeze lets up, both reverse.

The supply of energy and metals is slow to change, so a change in demand moves the price. The losers are holders of commodity funds who hold through a credit squeeze, and those who come back only when output has already recovered. The survey is public and slow, so the claim needs these holders to underweight it.

Farm products are left out, because people buy food in a recession too. Gold and silver are left out, because investors buy them in a crisis.

The rule reads the change in net tightening, not its level. The level is still high just after a crisis, when commodities are cheap. This is the reason that `hyg-lending-standards` gives.

## The sources

- Lown, C. and Morgan, D. P. (2006). The credit cycle and the business cycle: new findings using the loan officer opinion survey. *Journal of Money, Credit and Banking* 38(6), 1575–1597. The project has read only its abstract (`hyg-lending-standards`), and #1628 asks for a review. It is about loans and output, not commodity prices. The step to commodities is this thesis's own, so the spec sets no `source`.
- Gorton and Rouwenhorst (2006), [reviewed here](../../docs/literature/commodity-futures-facts.md), for the premium that the rule tries to time. The review reports 5.23% a year from 1959 to 2004, and 3.67% a year with a t-statistic of 0.76 from 2005 to 2014.
- The report on [`DRTSCILM`](../../docs/tickers/DRTSCILM.md), with data through 2026-10-01.

**This is not a blind test.** The same gate was a paper trade on high-yield bonds before its family grew, and most of that edge came from 2007 to 2009. The report on the survey says when its peaks came: 2008, 2020 and 2023. It is also known that commodities crashed in 2008 and 2020. The deflated Sharpe ratio counts one trial for this new rule, so it understates that search.

## The dependency graph

The report on `DRTSCILM` says that the latest build has no usable edge for the survey. `DBE` and `DBB` have no report. The draw suggested edges from euro-area consumer prices to `DBE`, and from the Danish interbank rate and `EZA` to `DBB`. Other units already test those three, and this rule uses none of them. So the graph gives this thesis no support.

## The exact rule

- **Tickers:** `DBE` (Invesco DB Energy Fund) and `DBB` (Invesco DB Base Metals Fund).
- **Rebalance:** quarterly, on daily bars.
- **Signal:** `series(fred.DRTSCILM) < lag(series(fred.DRTSCILM), surveys)`, with `surveys: 1`.
- **Position:** half the book in each fund when the signal holds, else three-month bills.
- **Timing:** the survey comes out about a month into each quarter. So at the start of a quarter, the newest survey is about two months old.
- **Benchmark:** the two funds held in equal parts.

The one-survey change is the one that the bond and crypto units use. It is not tuned, and there is one trial.

## The result expected, and what refutes it

Expected: a net Sharpe ratio above that of the two funds held, from 2007 to 2026, with a smaller drawdown. The rule should be out in late 2008 and in the second quarter of 2020.

Any one of these refutes it:

- The net Sharpe ratio is not above the benchmark's.
- The mean excess over the benchmark after costs and tax is not above zero.
- The benchmark's mean return in the quarters that the rule holds is no higher than in the quarters that it doesn't.

If the first two pass only because of 2007 to 2009, the thesis has the support of one crisis, not of a cycle that repeats.

## The test

`uv run python scripts/backtest.py industrial-commodities-lending-standards`, on daily bars from 2007-04-03 to 2026-12-23 (4,964 periods). It is one trial of a new family. A second run, after `wanted` was added to the spec, read the same data. Results are after costs and before UK tax, and idle cash earns the three-month bill rate.

## The result

**Verdict: `candidate`.** The rule beat the two funds, but the check on that gap did not pass.

| | The rule, net | The two funds, reset each quarter |
| --- | --- | --- |
| Return a year | +6.6% | +2.0% |
| Volatility | 13.9% | 21.3% |
| Sharpe ratio | +0.43 | +0.13 |
| Maximum drawdown | −29.5% | −71.7% |

- **Passed:** the look-ahead oracle, the deflated Sharpe ratio (0.973 against the level of 0.95, over one trial), StepM and the cap on drawdown.
- **Failed:** the excess after costs and tax. The rule's monthly Sharpe ratio is 0.028 above the funds', with a one-sided p of 0.36 against the level of 0.10.
- **Exposure:** the rule held the funds 50% of the time and switched 29 times. A random book with the same time in the market does as well 7% of the time (p = 0.072).

**The funds' return by quarter.** This and the two tables below it are my own computations from the record's series, not harness checks. The first and last quarters are not complete.

| Quarters | Count | Mean | Median | Up |
| --- | --- | --- | --- | --- |
| Signal on (held) | 39 | +3.8% | +4.2% | 27 |
| Signal off (bills) | 40 | −1.1% | −1.6% | 19 |

The means differ by 4.9 points, with a t-statistic of 1.8. From 2010 on, they differ by 3.4 points, with a t-statistic of 1.2.

| Span | The rule: Sharpe, return a year | The funds: Sharpe, return a year |
| --- | --- | --- |
| 2007 to 2009 | +1.00, +18.4% | +0.09, −0.4% |
| 2010 to 2019 | +0.03, +0.1% | −0.17, −3.9% |
| 2020 to 2026 | +0.69, +12.0% | +0.52, +12.4% |

**Two crashes carry the gap.** The rule was in bills in the third and fourth quarters of 2008, when the funds lost 24% and 43%, and in the first quarter of 2020, when they lost 31%. I took those three quarters out after I saw the result, so this split describes the result and tests nothing:

| | The rule: Sharpe, return a year | The funds: Sharpe, return a year |
| --- | --- | --- |
| All quarters but those three | +0.43, +6.9% | +0.44, +8.9% |

**The exit before the Covid crash was luck.** The rule was out in the first quarter of 2020 because of the survey of October 2019, which nobody could have based on the pandemic. The thesis expected the rule to be out in the second quarter of 2020. It was in, because the newest survey at the start of April was January's. The funds rose 12% that quarter, so the late signal helped. The rule was out in late 2008, as the thesis expected.

**Did the thesis hold?** None of the three results that would refute it came about. The Sharpe ratio is above the funds', the mean excess is above zero (+0.0035% a day), and the funds did better in the quarters that the rule held. The rule was also ahead of the funds in each span of the table by Sharpe ratio. But the support is weak. The gap is not significant, and it is gone without three quarters, one of which the rule missed by luck. So the evidence is mostly one credit crisis, which is what `hyg-lending-standards` found for high-yield bonds.

## What it had to do without

- **A long sample.** The two funds start in 2007, and the survey in 1990. So the test misses the lending squeezes of 1990 to 1991, 1998 and 2000 to 2001.
- **Release dates before 2010.** The store estimates when each survey before 2010 came out, so the exit of 2008 rests on estimated dates.
- **The source's full text.** The project has read only the abstract of Lown and Morgan (2006).

## Datasets that would make it better

The YAML lists one under `wanted`: back-adjusted energy and copper futures from before 1990, to add three more lending squeezes.

## Literature

No issue was opened. #1628 already asks for a review of Lown and Morgan (2006), and the project has reviewed Gorton and Rouwenhorst (2006).

## Rerun with a registered spread (2026-12-27, #4485)

This strategy holds `DBB` and `DBE`, which had no registered spread. So each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2024-01-01 they now pay 5 bp (`DBB`), 24 bp (`DBE`). Before that date the estimate stays (`registry/README.md`, `spread`). Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | candidate | candidate |
| Return a year, net | +6.64% | +6.73% |
| Sharpe ratio, net | +0.433 | +0.439 |
| Maximum drawdown | -29.5% | -29.5% |
| Costs, of capital | 31.1% | 25.3% |
| Deflated Sharpe ratio | 0.973 | 0.974 |

The verdict does not change.
