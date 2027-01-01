# Hold SPY in option-expiry weeks and covered calls in other weeks

Draw `draw-1231000913`: a revise draw for a daily strategy in the options market, revising `covered-call-expiry-week` (family `covered-call-expiry-week`). This thesis was written before any test.

## In brief

- **Claim:** Holding uncapped S&P 500 shares in option-expiry weeks and a 30-delta covered call in other weeks beats holding the covered call all the time.
- **Rule:** Hold `SPY` during the monthly option-expiration week (`expiry` 2 to 6) and `CBOE-BXMD` on all other days.
- **Result:** Sharpe +0.46 against CBOE-BXMD's +0.56 from 1993 to 2026, with a drawdown of 49% against 47%; candidate.

## The claim

In `covered-call-expiry-week`, holding `CBOE-BXMD` only in the monthly option-expiration week and three-month Treasury bills in the other three weeks was rejected (net Sharpe ratio +0.15 against `CBOE-BXMD`'s +0.56, deflated Sharpe ratio 0.828). Two flaws drove that failure: sitting in bills for 76.6% of days forfeited both the equity risk premium and the variance risk premium in the other three weeks, and holding a covered call *during* the expiry week capped equity upside in the exact week that Stivers and Sun (2013) report higher stock returns.

This revision stays invested at all times and flips the call overlay to match the paper's mechanism: hold uncapped S&P 500 shares (`SPY`) during the monthly option-expiration week, and hold the 30-delta covered call (`CBOE-BXMD`) during all other weeks. Keeping full equity upside in expiry weeks while selling calls in the weaker non-expiry weeks—starting right after the monthly roll when a fresh call has the most time value—should earn a higher net Sharpe ratio than holding `CBOE-BXMD` all the time.

## The mechanism

- **Uncapped upside in expiry weeks.** Stivers and Sun (2013) report that large US stocks earn higher returns in the week ending on the month's third Friday (S&P 100 +52.80 bp a week against +10.06 bp in other weeks), linked in part to dealers buying back short-stock hedges as customer-sold calls expire. Holding `SPY` without a sold call captures those upward moves rather than capping them.
- **Call selling in weaker weeks with fresh time value.** In the three non-expiry weeks—especially the fourth-Friday week directly after expiry, where Stivers and Sun (2013) report a reversal (−31.39 bp against equal-weighted stocks)—holding `CBOE-BXMD` collects the variance risk premium (Carr and Wu, 2009) on a freshly written one-month 30-delta call while equity returns are weaker.
- **Full-time market exposure.** Staying invested in `SPY` or `CBOE-BXMD` every day eliminates the 76.6% cash drag that caused `covered-call-expiry-week` to fail the deflated Sharpe ratio check.
- **Who loses to it.** Dealers unwinding short-stock hedges pay the price impact in expiry weeks; passive option buyers overpay for index variance in the non-expiry weeks; passive covered-call holders leave upside capped in expiry weeks while earning little extra time decay on an ageing call.

There are clear reasons to expect a small or negative edge:

- The dates are public, and weekly S&P 500 options have diluted the concentration of expiries on the third Friday since 2005.
- `docs/literature/option-expiration-week-returns.md` notes that Stivers and Sun's tradable S&P 100 fund (`OEF`) earned only 8.0 bp a week in expiry weeks from 2001 to 2010, and the authors themselves caution that the pattern may not be an implementable trading opportunity.
- `covered-call-expiry-week` already noted that from 2014 to 2026 `SPY` had lower mean daily returns in expiry weeks than in other weeks. If the expiry-week equity premium has vanished or reversed after 2010, lifting the call in expiry weeks adds equity volatility and 12 round trips a year of trading costs without extra return.

## The sources

- Stivers, C. and Sun, L. (2013). Returns and option activity over the option-expiration week for S&P 100 stocks. *Journal of Banking & Finance* 37(11): 4226–4240. <https://doi.org/10.1016/j.jbankfin.2013.07.030>. Reviewed in `docs/literature/option-expiration-week-returns.md`. This is the main source. Its main sample runs from January 1988 to December 2010 (with an added test for 2011–2012), and it was published online on 1 August 2013. The spec therefore sets `sample_end: 2010-12-31` and `published: 2013-08-01`, sharper than the parent unit's `published: 2013`.
- Carr, P. and Wu, L. (2009). Variance Risk Premiums. *Review of Financial Studies* 22(3): 1311–1341. Reviewed in `docs/literature/variance-risk-premiums.md`. Sellers of S&P 500 variance earn a premium on average.
- Israelov, R. and Nielsen, L. N. (2015). Covered Calls Uncovered. *Financial Analysts Journal* 71(6): 44–57. Reviewed in `docs/literature/covered-calls-uncovered.md`. Documents the equity, short-volatility, and path-dependent delta exposures of monthly covered-call indices.

Combining Stivers and Sun's (2013) expiry-week calendar with a daily switch between `SPY` and `CBOE-BXMD` is this revision's own step.

## What the dependency graph says

`CBOE-BXMD` is not a member of `registry/graphs/all.json`. `SPY` is a member, but `registry/graphs/suggested-edges.json` names no edge for `SPY` or `CBOE-BXMD`, and `docs/tickers/` has no report on either ticker. This thesis uses no dependency-graph edge.

## The exact rule

- **Tickers:** `CBOE-BXMD` (S&P 500 with a one-month 30-delta call sold each month) and `SPY` (SPDR S&P 500 ETF Trust).
- **Signal:** `expiry` in `macro-calendar`'s `market.ahead`, the weekdays to the next monthly option expiry (known at least a year ahead).
- **Condition (`when`):**
  - Hold `SPY` while `expiry` is from `near: 2` to `far: 6` (buys `SPY` at the close of the Friday before expiry week and sells at the close of expiry Friday, holding Monday through Friday of the expiry week).
  - Hold `CBOE-BXMD` on all other days (`expiry < 2` or `expiry > 6`).
- **Sizing:** equal weight on the single selected ticker (100% `SPY` in expiry weeks, 100% `CBOE-BXMD` in all other weeks).
- **Parameters:** `near: 2`, `far: 6`, `one: 1`. These copy the parent's exact expiry-week window with no tuning. This is trial 2 in the `covered-call-expiry-week` family.
- **Benchmark:** `CBOE-BXMD` bought and held, matching the parent unit.

## The result expected, and what refutes it

- **Expected:** a net Sharpe ratio modestly above `CBOE-BXMD` bought and held over the common 1993–2026 sample, with slightly higher volatility and drawdown than `CBOE-BXMD` because the strategy holds uncapped equity for about 23% of days, and positive excess over `CBOE-BXMD` both before and after Stivers and Sun's (2013) 2010 sample end.
- **Refuted if any of these holds:**
  - The net Sharpe ratio is at or below `CBOE-BXMD`'s buy-and-hold Sharpe ratio.
  - The `excess after costs and tax` check does not reject zero excess Sharpe over `CBOE-BXMD` at the 10% one-sided level.
  - The strategy trails `CBOE-BXMD` in the out-of-sample window after `2010-12-31`.

## The test

`uv run python scripts/backtest.py covered-call-outside-expiry-week --family`, on 2026-12-31 UTC. It ran on `8,536` daily bars from `1993-02-02` to `2026-12-30` (the common span of `SPY` and `CBOE-BXMD`), with trading costs, Cboe's monthly roll cost, and UK tax. This is trial 2 in the `covered-call-expiry-week` family; rerunning the family updated `backtests/covered-call-expiry-week.json` to count both trials (its DSR fell from `0.828` to `0.593`, verdict unchanged: `rejected`). Nothing in the rule changed after the thesis.

## The result

**Verdict: `candidate`.** Staying invested all the time raised the deflated Sharpe ratio to `0.961` against the `0.95` threshold over `2` trials, passing the DSR, maximum drawdown (`49.3% <= 50%`), position (`99.97%`), and look-ahead oracle checks. Every check on whether the switch adds value over holding `CBOE-BXMD` failed:

- **Excess after costs and tax:** the rule's monthly Sharpe ratio over bills trails `CBOE-BXMD` by `-0.1704` (one-sided `p = 0.9996` over `407` months; mean excess `-0.031%` a period).
- **StepM:** does not reject zero alpha at a 10% family-wise error rate.
- **Pool candidate:** does not qualify (`8,534` in-market periods, `null p = 1.000` at the 0th percentile against `0.05`, despite `in-market PSR 0.996`).

| 1993 to 2026 | This rule, net | CBOE-BXMD held |
| --- | --- | --- |
| Total | +1,375.0% | +2,197.5% |
| Return a year | +8.3% | +9.7% |
| Volatility | 16.3% | 15.7% |
| Sharpe ratio | +0.46 | +0.56 |
| Sortino ratio | +0.63 | +0.78 |
| Max drawdown | −49.3% | −47.1% |

The rule was in the market on `99.98%` of days (`mean gross exposure 99.97%`), with `turnover 0.191`. Trading costs took `17%` of pre-cost Sharpe (passing Carver's one-third `trading speed` limit) and compounded to a `181.6%` drag. Its Fama–French five-factor plus momentum alpha is `-1.9%` a year (standard error `0.6%`, `R² = 0.940`), with benchmark beta `1.02` and market beta `0.85` (`down 0.87`, `up 0.82`).

**After the source (`2010-12-31`).** The `after the source` check passed: over the `4,022` daily bars after Stivers and Sun's (2013) sample end, the rule posted a Sharpe ratio of `+0.85` against `CBOE-BXMD`'s `+0.84` (mean excess `+0.003%` a period, before subtracting bills). Before `2010-12-31` (`4,514` bars), however, the rule lagged badly (`+0.47` against `+0.68`, mean excess `-0.011%` a period).

**Did the thesis hold? No.** Two of the three pre-test refutation tests fired:

- **Net Sharpe ratio:** `+0.46` is `0.10` below `CBOE-BXMD`'s `+0.56`.
- **Excess after costs and tax:** fails (`p = 0.9996`), with negative excess return and higher volatility and drawdown than `CBOE-BXMD`.
- **Out of sample after `2010-12-31`:** passed marginally (`+0.85` against `+0.84`), which is far too small to offset the full-sample shortfall or the switching costs.

Switching out of `CBOE-BXMD` into `SPY` twelve times a year fixes the parent's 76.6% cash drag (lifting the verdict from `rejected` to `candidate`), but it adds turnover, volatility, and drawdown without beating `CBOE-BXMD` bought and held.

## What it had to do without

- **Option-only closing.** Switching between `CBOE-BXMD` and `SPY` turns over the entire equity leg 12 times a year, rather than buying back only the 30-delta call before expiry week. Recording `cboe-spx-option-chains-1990` under `wanted` in the YAML would let a future test close only the call at its quoted bid-ask spread.
- **1986–1992 history.** `SPY` begins in January 1993, shortening the common sample by about 6.5 years compared with `CBOE-BXMD` alone.
- **Time-varying roll costs.** As in the parent unit, the harness charges one mean roll cost for `CBOE-BXMD` across the sample rather than crisis-specific option spreads.

## Literature

All three cited sources already have reviews in `docs/literature/`: Stivers and Sun (2013) in `docs/literature/option-expiration-week-returns.md`, Carr and Wu (2009) in `docs/literature/variance-risk-premiums.md`, and Israelov and Nielsen (2015) in `docs/literature/covered-calls-uncovered.md`. No new literature issues were opened.
