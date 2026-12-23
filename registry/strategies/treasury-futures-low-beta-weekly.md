# Ten-year Treasury futures against 30-year ones, at equal risk

Draw `draw-1223063414`: an explore draw for a weekly strategy in the futures market. This thesis was written before any test.

## In brief

- **Claim:** The 10-year Treasury future pays more for its risk than the 30-year one, so a hedged pair of them earns more than bills.
- **Rule:** Each week, hold ZN long at half of the book and ZB short at the size that carries the same risk, with the rest in bills.
- **Result:** +1.3% a year against bills' +1.8% a year from 2001 to 2026, with a drawdown of 4%; rejected.

## The claim

The 10-year Treasury note future (`ZN`) pays more for each unit of risk than the 30-year bond future (`ZB`). So a book that is long `ZN` and short enough `ZB` to carry the same risk earns a positive return over bills, after costs. The book has little exposure to the level of interest rates.

## The mechanism

Pension funds, insurers and other investors want more risk or more duration, but they can't borrow, or a rule limits their borrowing. So they buy the 30-year bond in place of a levered position in the 10-year note. That demand raises the price of the long bond and lowers its return for its risk. An investor who can use futures takes the other side: long the safer note, short the riskier bond. The investors who can't borrow pay for this. They accept a lower return for each unit of risk.

The book is also a bet on the slope between the 10-year and the 30-year yields. It gains when that slope rises, and it loses when the slope falls, such as when the Fed raises rates.

## The sources

- Frazzini, A. and Pedersen, L. H., "Betting Against Beta", NBER working paper 16601, December 2010, later in the *Journal of Financial Economics* 111(1), 2014. Its review is `docs/literature/betting-against-beta.md`. The working paper's sample ends in December 2009. Its Treasury factor, long short maturities and short long ones, had a Sharpe ratio of 0.85 from 1952 to 2009, before any cost. Most of that factor's long side is in maturities far shorter than 10 years. The project has no future on those. So the effect between 10 and 30 years should be smaller.
- Asness, C. S., Frazzini, A. and Pedersen, L. H. (2012), "Leverage Aversion and Risk Parity", reviewed in `docs/literature/leverage-aversion-risk-parity.md`. It gives the same mechanism between stocks and bonds.

Neither source tests `ZN` against `ZB`. That step is this thesis's own.

## What the dependency graph says

The research report on `ZB` (`docs/tickers/ZB.md`) finds no usable edge for `ZB` in the latest build. `ZN` has no report. The draw suggested edges into `6E`, `MGC` and `HE` only. So this rule rests on no edge, and no edge speaks for or against it.

## The exact rule

- Tickers: `ZN` and `ZB`, Yahoo's continuous front months, back-adjusted by ratio at each roll.
- Horizon: weekly.
- Score: minus the standard deviation of the last 252 daily returns. So the calmer contract ranks first. It is held long, and the other is held short, each at half of the book.
- Scale: each side is multiplied by the lower of the two volatilities over its own. So the calmer side stays at 50% of the book, and the riskier side shrinks until both carry the same risk. With `ZB` at 1.7 times the volatility of `ZN`, the book is 50% long `ZN` and about 29% short `ZB`.
- The rest is in three-month bills.
- The window is one year, as in the paper. It is set before the test and is not tuned.
- Benchmark: bills (`cash`), because the book is close to neutral to the level of rates.

## The result expected

A small positive return over bills, with a volatility near 2% a year and a Sharpe ratio between 0.1 and 0.3. The country-bond factor in the paper had 0.22 before costs.

## What would refute it

The thesis is refuted if the net Sharpe ratio is not above zero, or if the mean excess over bills after December 2009 is not above zero.

## The test

`uv run python scripts/backtest.py treasury-futures-low-beta-weekly` ran the spec once, from 2001-10-02 to 2026-12-21 (6,341 daily periods), after costs. It is the first trial of its family. The harness has no tax rule for short positions, so the result is before tax.

The spec divides `ZN`'s volatility by each contract's own, and not the lower of the two by its own. The two forms differ only when `ZB` is calmer than `ZN`. The mean gross exposure was 78%, which is 50% long and about 28% short, as the thesis expected.

## The result

The verdict is **rejected**, and the thesis is refuted on both of its tests.

| Measure | The rule | Bills |
| --- | --- | --- |
| Return a year | +1.3% | +1.8% |
| Volatility | 1.1% | 0.2% |
| Largest drawdown | 4.0% | 0.0% |

- **The Sharpe ratio is −0.43,** and the deflated Sharpe ratio is 0.015 over 1 trial.
- **The after the source check fails.** After December 2009, the mean excess over bills is −0.003% a period. Before it, the mean excess is negative too (−0.001% a period).
- **The book was neutral to stocks,** as planned: its beta to the stock market is 0.002.

The best years over bills were 2009 (+2.0%) and 2007 (+1.1%). The worst were 2014 (−2.3%), 2005 (−2.1%) and 2022 (−1.8%). The Fed raised rates in 2005 and 2022, so those two fit the risk that the thesis named. This write-up did not test the link to the slope of the curve.

## How much of the loss is the cost model

The registry states no quoted spread for `ZN` or `ZB`. So the harness estimates one from the daily ranges. The mean estimate is 13 basis points for `ZN` and 24 for `ZB`. The smallest price step of each contract is about 1.5 and 2.5 basis points of its price, so the estimate is probably about nine times too high (#1659). The rule trades little, but each of the four rolls a year pays two fills.

After the result was known, the same rule was run again at two other spreads. This is a check on the cost, with no change to the rule. Its runs are not in the record. Excess return over bills a year, with the Sharpe ratio:

| Spread | All | To 2009 | From 2010 |
| --- | --- | --- | --- |
| The harness's estimate (the record) | −0.50% (−0.45) | −0.21% (−0.17) | −0.64% (−0.61) |
| One price step | +0.01% (+0.01) | +0.36% (+0.29) | −0.17% (−0.16) |
| None | +0.07% (+0.06) | +0.43% (+0.35) | −0.11% (−0.11) |

These Sharpe ratios come from the mean daily excess, so the first differs a little from the record's −0.43.

So the estimate explains most of the size of the loss, but it doesn't explain the failure. With no spread at all, the rule earned 0.07% a year over bills (t = 0.32), and its deflated Sharpe ratio was 0.62. In the span after the paper's sample, it lost a little even then. In the paper's own span, the gain has the expected sign and is near the 0.22 of its country-bond factor. But its t is only 1.00, so it is not shown to differ from zero.

**Why it failed.** The paper finds most of its Treasury effect in short maturities. The step from 10 to 30 years is a small part of the curve, and this test finds no premium there that lasted.

## What the unit had to do without

- **Futures on short maturities.** The 2-year and 5-year notes are not registered. A pair of the 2-year note against the 10-year one is closer to the paper's factor.
- **A quoted spread for `ZN` and `ZB`.** Issue #1659 asks for one for futures. A correct spread would move the result to about zero, and not to a pass.
- **The paper's beta.** The paper uses a regression beta, shrunk halfway to 1. This rule uses the ratio of the volatilities, because the grammar has no beta operator. The two contracts move closely together, so the ratio is a near substitute.

## Wanted

`norgate-futures` (Norgate Data, paid) is under `wanted` in the spec, for the 2-year and 5-year note futures.

## Literature issues opened

None. `docs/literature/` already covers both sources.
