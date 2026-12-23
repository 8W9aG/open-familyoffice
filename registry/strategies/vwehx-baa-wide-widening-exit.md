# High-yield bonds, except while the Baa spread is wide and still widening

Draw `draw-1223181248`: a revise draw for a quarterly strategy in the bonds market, on `hyg-baa-spread-value`. It is a new trial in the family `hyg-credit-spread-value`. This thesis is committed before any test.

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
