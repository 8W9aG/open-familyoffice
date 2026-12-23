# High-yield bonds, except while the Baa spread is wide and still widening

Draw `draw-1223181248`: a revise draw for a quarterly strategy in the bonds market, on `hyg-baa-spread-value`. It is a new trial in the family `hyg-credit-spread-value`. This thesis is committed before any test.

## In brief

- **Claim:** High yield keeps its premium and avoids its worst falls when you leave only while the Baa spread is wide and still widening.
- **Rule:** Each quarter, hold VWEHX unless the Baa spread is above its 5-year mean and wider than a quarter ago, else bills.
- **Result:** Sharpe +0.48 against VWEHX's +0.47 from 1991 to 2026, with a drawdown of 20% against 31%; rejected.

## What failed in `hyg-baa-spread-value`

`hyg-baa-spread-value` (trial 2) held `HYG` each quarter when the Baa spread (`fred/BAA10Y`) was above its five-year mean, and bills otherwise. Its Sharpe ratio was +0.37 against `HYG`'s +0.26, but it was rejected. Its write-up shows two faults:

- **It held through the 2008 fall.** The spread was already wide while it still widened, so the drawdown was 35%, the same as `HYG`'s.
- **It had few quarters to judge.** `HYG` starts in 2007, and the rule held it for 31% of the time. So the deflated Sharpe ratio could not pass.

Two later trials changed the gate and stayed on `HYG`. `hyg-baa-wide-easing` (trial 3) held only when the spread was wide and no wider than a quarter ago. That cut the drawdown to 15%, but it left the rule in the market for 14% of the time. `hyg-baa-value-momentum` (trial 4) gave half of the book to momentum, and its excess over `HYG` was below zero.

Outside the family, `vwehx-baa-spread-momentum` held `VWEHX` each month while the Baa spread had not widened over 21 days. It lost most of the premium, because a small widening in a calm month is noise.

This trial changes two things:

- **The gate.** It leaves only when both signs of trouble are present: the spread is wide, and it still widens. A small widening while spreads are tight doesn't cause an exit.
- **The fund.** It holds `VWEHX`, whose prices start before `BAA10Y` does. So the test can start when the five-year mean first fills, in about 1991, and it adds about 16 years that no trial of this family has seen.

## The claim

At the start of each quarter, hold `VWEHX` (Vanguard High-Yield Corporate Fund), except when the Baa spread is above its trailing five-year mean and also above its level one quarter earlier. Hold three-month Treasury bills then. From about 1991, this earns a higher Sharpe ratio than `VWEHX` bought and held, with a much smaller maximum drawdown.

## The mechanism

A high-yield fund earns its carry in most quarters and gives much of it back in a few. The two signals split time into three states:

- **Tight spreads.** Few holders are forced to sell. The premium is small but it is paid, so the rule keeps it. This is a change from trial 2, which held bills here.
- **Wide spreads that no longer widen.** The premium is large, and the forced selling has slowed. Trials 2 and 3 rest on this state (Fama and French, 1989; Greenwood and Hanson, 2013).
- **Wide spreads that still widen.** Holders with losses and redemptions still sell, and their capacity to bear risk still falls ([margin-based asset pricing](../../docs/literature/margin-based-asset-pricing.md)). The fund's bonds trade seldom, so its net asset value follows with a lag. The rule holds bills only here.

The holders who must sell late in a credit fall lose to the rule. That a wide spread which has widened for a quarter tends to widen more is this thesis's own assumption, not a finding of the sources.

## The sources

- Greenwood, R. and Hanson, S. G. (2013). Issuer quality and corporate bond returns. *The Review of Financial Studies* 26(6). The spec's `source`, as in trials 2 and 3, with its published year 2013. Its sample end is not given here, so it isn't stated.
- Fama, E. F. and French, K. R. (1989). Business conditions and expected returns on stocks and bonds. *Journal of Financial Economics* 25(1).
- Gârleanu and Pedersen (2011), reviewed in `docs/literature/margin-based-asset-pricing.md`, for the mechanism only.

**Hindsight.** No source tests this rule. I chose the gate after I read the results of the family and of the `VWEHX` units, all of which run to December 2026. One of them, `vwehx-lending-standards-level-or-easing`, uses the same form of gate on the Fed's survey of bank lending standards, and it is a candidate. So the span from 2007 isn't out of sample for this idea. The span from 1991 to 2007 is new to this family, but `vwehx-baa-spread-momentum` reported on it with a different gate.

## What the dependency graph says

Neither `VWEHX` nor `HYG` has a report in `docs/tickers/`. In the build as of 2020-01-01, the edges into `VWEHX` come from `SPY` and `IVV` (lag 2 days, positive) and from `CPIAUCSL` (lag 3 months, negative), as `vwehx-baa-spread-momentum` records. That build has no usable edge from `BAA10Y` to `VWEHX`. The rule uses no edge, so its spec sets no `edges`.

## The exact rule

- Ticker: `VWEHX`, from Yahoo Finance. Benchmark: `VWEHX` bought and held (the default).
- Dataset: `fred` / `BAA10Y`, read as known then.
- Rebalance: quarterly, on daily bars.
- Parameters: `spread_window: 1260` and `quarter: 63` daily values, as in trials 2 and 3. Neither is tuned.
- Condition (`when`): `series(fred.BAA10Y) <= mean(series(fred.BAA10Y), spread_window) or series(fred.BAA10Y) <= lag(series(fred.BAA10Y), quarter)`.
- Sizing: `weights: equal`, `side: long`: all in `VWEHX` when the condition holds, all in bills otherwise.
- Family: `hyg-credit-spread-value`.

## The result expected, and what refutes it

Expected: the rule holds `VWEHX` for 70% to 85% of the time. It is in bills for parts of 1998, 2000 to 2002, late 2008 to early 2009, 2015 to 2016 and the second quarter of 2020. It misses the first quarter of some rebounds, such as the second quarter of 2009, and that is its main cost.

Refuted if any of these is true:

- The net Sharpe ratio is at or below `VWEHX`'s.
- The maximum drawdown is more than two thirds of `VWEHX`'s.
- The mean excess return over `VWEHX` after costs is at or below zero.
- The deflated Sharpe ratio over the family's trials is below the harness's 0.95 level.

## The test

`uv run python scripts/backtest.py vwehx-baa-wide-widening-exit --family`, on 2026-12-23. It ran on daily bars from 1991-04-02 to 2026-12-21 (8,996 periods). Idle cash earns FRED's three-month bill rate (`DTB3`). It is the fifth trial of its family. The same command reran the four earlier trials with five trials counted, and all four stay rejected.

## The result

**Verdict: `rejected`.** Three checks that set the verdict fail:

- The deflated Sharpe ratio is 0.927 over 5 trials, below the level of 0.95.
- StepM does not reject a zero alpha at a family-wise error of 10%.
- The mean excess over `VWEHX`, after costs and tax, is −0.000028 a period. The rule's monthly Sharpe ratio is also 0.02 below the fund's.

| | The rule, net | VWEHX bought and held |
| --- | --- | --- |
| Total | +463.5% | +591.6% |
| Return a year | +5.0% | +5.6% |
| Volatility | 3.7% | 4.5% |
| Sharpe ratio | +0.48 | +0.47 |
| Max drawdown | −19.7% | −31.4% |

- **Exposure:** it held `VWEHX` for 80% of the time, inside the expected 70% to 85%. Its beta to the fund is 0.68.
- **Timing:** the exposure null puts it at the 52nd percentile of random timings with the same exposure (p = 0.48). So its choice of quarters was no better than chance. It doesn't qualify for the shared pool.
- **Costs:** 2% of its Sharpe ratio before costs.
- **Factors:** the alpha after the Fama–French five factors and momentum is +1.7% a year (standard error 0.8%). A fund bought and held also earns a credit premium that these factors don't hold, so this isn't evidence of timing.
- **After the source:** from 2014, after Greenwood and Hanson (2013), the harness gives a Sharpe ratio of +0.47 against the fund's +0.56. Before it, +1.51 against +1.10.

**By span.** These are my own computations from the record's daily series and bill rates. They use a simpler Sharpe ratio than the harness, so they differ from the table above.

| Span | Sharpe, the rule | Sharpe, VWEHX | Drawdown, the rule | Drawdown, VWEHX |
| --- | --- | --- | --- | --- |
| 1991 to June 2007 | +0.80 | +0.76 | −8% | −11% |
| July 2007 to 2009 | +1.68 | +0.18 | −9% | −31% |
| 2010 to 2026 | +0.34 | +0.68 | −20% | −20% |

**The exits.** The rule left the fund 17 times. In 10 of them the fund beat bills, so the exit lost money. The two exits of 2008 and early 2009 kept the rule out of falls of 3% and 10%. The exit from April 2000 to July 2001 earned 6.9% in bills against the fund's 0.9%. But the exits of 2010, 2011, 2012, 2019 and 2020 each came late, and the fund then gained 4% to 9% while the rule held bills.

**Did the thesis hold?** No. Two of the four refutation clauses are met: the mean excess is below zero, and the deflated Sharpe ratio is below 0.95. The Sharpe ratio is above the fund's by only 0.02, and the drawdown is 63% of the fund's, just inside the limit of two thirds.

- **The 2008 fault is fixed.** The rule was in bills for the first half of 2008 and from October 2008 to the end of March 2009. The drawdown of that cycle fell from 31% to 9%.
- **The gate is late in a fast fall.** In January 2020 the spread was tight, so the rule held the fund through the whole fall of March. It left in April and missed a gain of 9%. That is the 20% drawdown.
- **The assumption is wrong after 2009.** The thesis assumed that a wide spread which has widened for a quarter tends to widen more. From 2010, such a quarter was more often the end of the fall.
- **The new span doesn't help.** From 1991 to mid-2007, which no trial of this family had seen, the Sharpe ratio is about the same as the fund's. The gain rests on the one cycle of 2008.

One expectation was also wrong in its detail. The rule did not miss the second quarter of 2009, because the spread at the start of April 2009 was no wider than a quarter before.

## What it had to do without

- **A high-yield spread.** The Baa spread is investment grade. `wanted` records the full ICE BofA high-yield history.
- **A check inside the quarter.** The rule can't act on a fall that starts and ends within one quarter, such as March 2020. But `vwehx-baa-spread-momentum` checked monthly and lost most of the premium to noise.
- **Clean fund prices.** The harness warns about the data: `VWEHX` is quoted in cents at about five dollars, so many days show no change, and it flags large moves on some days. I did not check each one.

**The family.** Five trials have now read the Baa spread's level, its change and `HYG`'s momentum, and none passes. The longer sample shows that the gain rests on 2008. Another gate on `BAA10Y` at this horizon is more likely to fit that one cycle than to find a premium.

## Literature

#1141 and #1142 ask for reviews of Fama and French (1989) and Greenwood and Hanson (2013). `docs/literature/` already reviews Gârleanu and Pedersen (2011). So this draw opens no literature issue.
