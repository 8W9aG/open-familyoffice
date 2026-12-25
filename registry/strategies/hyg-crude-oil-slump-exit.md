# High-yield bonds, except in a slump of the crude oil price

Draw `draw-1223055542`: an explore draw for a daily strategy in the bonds market. This thesis was written before any test.

## In brief

- **Claim:** HYG loses money while crude oil is in a slump, because oil and gas companies are a large group of high-yield issuers.
- **Rule:** Each day, hold HYG while the WTI future is at or above 80% of its 200-day mean, else bills.
- **Result:** Sharpe +0.19 against HYG's +0.28 from 2008 to 2026, with a drawdown of 30% against 35%; rejected.

## The claim

HYG (the iShares high-yield corporate bond ETF) loses money while crude oil is far below its recent level. A rule that holds HYG at all other times, and bills in an oil slump, has a higher Sharpe ratio and a smaller largest loss than HYG bought and held, after costs.

## The mechanism

A high-yield bond is a safe bond less a put on the issuer's assets (Merton 1974). Oil and gas producers, and the companies that serve them, are a large group of high-yield issuers. The oil price sets the value of their assets.

The put gives the rule its form. A small fall in oil changes the value of a put that is far out of the money by little. A large fall moves many producers near default together. So the rule acts only on a slump, and not on each fall below an average.

The loss must also come late, or the rule cannot earn from it. Three things can delay it:

- **Hedges and credit lines end later.** Many producers sell part of their output in advance, and banks reset the credit lines against reserves at intervals. So a low oil price reaches a producer's cash over some quarters.
- **Bonds trade seldom.** High-yield bonds trade over the counter, and their prices adjust slowly to other markets.
- **Attention is limited.** Cohen and Frazzini (2008) report that news about a firm's customers reaches the firm's own share price with a delay. The step from linked shares to oil and bonds is this thesis's own claim, not theirs.

The side that loses is the holder of high-yield credit that keeps its bonds until the defaults and the downgrades arrive.

## The sources

- Cohen, L. and Frazzini, A. (2008). Economic Links and Predictable Returns. *Journal of Finance* 63(4), August 2008. `docs/literature/economic-links-predictable-returns.md` reviews its abstract and public summaries. The review could not check the end of the sample, so this thesis gives none.
- Merton (1974), for the bond as a safe bond less a put. `hyg-small-cap-calm` cites it for the same purpose.

This run is unattended, so no new source was read.

**Hindsight.** The author of this thesis knows that oil and high-yield bonds both fell in 2008, in 2014 to 2016 and in 2020. No return of this rule, or of HYG in an oil slump, was computed before the test. But the idea is not blind to those years, and a good result in them is weak evidence.

## What the dependency graph says

`docs/tickers/` has no report on HYG. The draw suggested two edges into HYG from the build of 2020-01-01: from the euro area's three-month rate (monthly, lag 4) and from `VWEHX` (daily, lag 5). `hyg-euro-rate-easing` and `hyg-follows-vwehx-weekly` already tested rules on them, and both were rejected. This thesis uses no edge from the graph, and the spec names none.

## The exact rule

- **Universe:** `HYG`. The rule reads `CL` (the front WTI crude oil future, Yahoo's `CL=F`) and never holds it.
- **Signal:** the ratio of `CL`'s close to the mean of its last 200 daily closes.
- **Gate:** hold `HYG` while the ratio is at or above 0.8. Else hold three-month Treasury bills.
- **Horizon:** daily.
- **Parameters:** `window: 200` is the average that the repo's other trend rules on HYG use. `floor: 0.8` is the usual line for a bear market, a fall of 20%. Both were fixed before the test, and no other value was tried.
- **Sizing:** the whole book in `HYG` while the gate is open.
- **Benchmark:** `HYG` bought and held.
- **Family:** its own. No earlier unit reads oil for a bond.

The mean falls after the slump, so the gate opens again when oil stops falling, even if its price stays low.

## The result expected, and what refutes it

Expected: the rule is out of HYG for 10% to 20% of the days, mostly in 2008 to 2009, 2014 to 2016 and 2020. It switches a few times a year at most, so costs are small. Its largest loss is well below HYG's, and its Sharpe ratio is higher by 0.1 to 0.2. It gives no protection in 2022, when rates and not credit moved HYG and oil was high.

Refuted if any of these is true:

- The net Sharpe ratio is not above HYG's.
- The deflated Sharpe ratio is below the harness's level.
- HYG earns more than bills, on average, on the days when the gate is closed. That would refute the mechanism, whatever the verdict.

## The test

`uv run python scripts/backtest.py hyg-crude-oil-slump-exit`, from 28 January 2008 to 22 December 2026 (4,757 daily periods), with the harness's costs, before UK tax.

## The result

**Verdict label: rejected.** The deflated Sharpe ratio is 0.795 against the level 0.95, over 1 trial. StepM does not reject a zero alpha. The harness's check of the excess after costs and tax also fails: the mean excess over HYG is −0.006% a period.

| Metric | Strategy, net | HYG bought and held |
| --- | --- | --- |
| Total | +63.8% | +108.3% |
| A year | +2.6% | +4.0% |
| Volatility | 8.5% | 10.8% |
| Sharpe ratio | +0.19 | +0.28 |
| Max drawdown | −30.3% | −34.7% |

The rule held HYG on 89% of the days and switched 52 times. Costs came to 8.1% of capital. The exposure-matched null put its choice of days at the 2nd percentile (p = 0.98), so almost all random choices of the same number of days did better.

**The thesis did not hold.** All three tests that it set went against it:

- The net Sharpe ratio is below HYG's: +0.19 against +0.28.
- The deflated Sharpe ratio is below the level.
- HYG earned more than bills on the days when the gate was closed.

The third test is the one on the mechanism. HYG's return over bills, by the state of the gate:

| Gate | Days | Mean a day | t |
| --- | --- | --- | --- |
| Open (held here) | 4,214 | +0.008% | +0.94 |
| Closed (left out here) | 543 | +0.041% | +0.75 |

The difference has a t of only 0.59, so HYG is not shown to do better in an oil slump. But it did not do worse, and the rule needs it to do worse.

HYG made a gain in each of the four long spells when the gate was closed:

| Gate closed | Days | HYG |
| --- | --- | --- |
| 14 October 2008 to 28 May 2009 | 156 | +7.0% |
| 28 November 2014 to 1 May 2015 | 106 | +0.9% |
| 1 December 2015 to 12 April 2016 | 91 | +1.0% |
| 10 March to 23 July 2020 | 95 | +5.4% |

**Why it failed.** High-yield bonds did not wait for oil. By the time that oil was 20% below its mean, HYG had already taken much of its loss:

- **In 2008** the rule's largest loss ran from 1 May to 10 October, all of it before the gate closed on 14 October. HYG's own largest loss ended on 20 November. So the rule missed the last part of the fall, and then missed the recovery. In 2009 it made 19.9%, against HYG's 26.5%.
- **In 2020** the gate closed on 10 March, one day after a 4.3% fall in HYG, and it was closed for most of the recovery. The rule lost 2.5% in the year, and HYG made 3.7%.
- **From 2014 to 2016** oil was the cause of the stress, so this was the best case for the thesis. The rule gained a little in 2014 and 2015, and lost it in 2016.

As expected, the gate gave no protection in 2022: the rule lost 12.6%, against HYG's 11.7%. The exposure was as expected (11% of days in bills), and there were about three switches a year.

**The after the source check fails.** After 2008, the year in which Cohen and Frazzini published, the rule's Sharpe ratio is +0.60 against HYG's +0.61, and its mean excess over HYG is −0.006% a period. The check says little about their paper, which does not test bonds or oil.

A rule that buys HYG in an oil slump would be fitted to the tables above. It would count as a trial in this family.

## What the unit had to do without

- **An energy high-yield index.** HYG holds all sectors, so losses in energy bonds are diluted. An index of energy issuers only would test the mechanism directly.
- **The oil price that a producer gets.** The harness adjusts `CL` for its rolls, so the signal follows the return of holding the future. In a glut, that falls by more than the spot price. FRED's spot series (`DCOILWTICO`) has no rolls, but it is published some days late. It was not tried, because that would be a second trial.
- **More slumps.** HYG started in April 2007, so the test has about four oil slumps. That is few, however many days they have.

## Wanted

`ice-bofa-us-high-yield-energy` (ICE Data Indices, paid) is recorded under `wanted` in the spec.

## Literature issues opened

Issue #3898 covers Merton (1974). `docs/literature/economic-links-predictable-returns.md` already covers Cohen and Frazzini (2008).
