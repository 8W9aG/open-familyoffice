# Post-S&P 100 inclusion fade on top-quintile run-ups

Built for the `SNDK` deep dive to test Petajisto's (2011, #1366) post-index-inclusion mean reversion on new S&P 100 additions that enter in the top quintile of trailing 126-day return, motivated by `SNDK`'s September 2026 inclusion and subsequent 55.6% decline.

## In brief

- **Claim:** New S&P 100 additions entering after top-quintile 126-day run-ups revert after passive index buying clears.
- **Rule:** Monthly, short new S&P 100 additions (`member(sp100) > 0` and `lag(member(sp100), 60) <= 0`) in the top quintile of trailing 126-day return (`percentile > 0.80`) in equal weights (25% cap). Idle cash earns bills.
- **Result:** 0% turnover (held Treasury bills only, +4.6%/yr, Sharpe NaN); rejected.

## The claim and mechanism

Petajisto (2011) shows S&P 500 additions average +8.8% between announcement and effective date from mechanical index-fund demand. Because `index-history` records only effective membership dates, this rule tests post-inclusion reversion on late-cycle additions.

## The sources

- Petajisto, A. (2011). The index premium and its hidden cost for index funds. *Journal of Empirical Finance* 18(2), 271–288 (`docs/literature/index-premium-hidden-cost.md`).

## The result

`scripts/backtest.py sp100-post-inclusion-fade` ran from 1962-01-03 to 2026-12-21 (16,351 periods) against cash (DTB3) with one trial.

**Verdict label: rejected.** Mean gross exposure and turnover were 0.0%: the strategy held three-month Treasury bills throughout (+4.6% a year, Sharpe NaN) and failed the minimum exposure check.

**What the result means.** Combining S&P 100's low annual addition rate with a top-quintile 126-day return gate on monthly rebalance dates produced zero qualifying trades in `index-history`. Testing index-inclusion reversion requires a broader index (S&P 500 or Russell 2000) and announcement dates rather than effective dates alone.

## Note, 2026-12-25: a purchase spends only the cash that the bar has

When the volume cap cut a sale, the purchase beside it still filled in full. So the run held more than its limit. Now the purchase waits for the sale (#4243). The rerun at the record's time also uses the units that remain after each cost (#4000). The Sharpe ratio goes from +nan to +nan, and the largest drawdown stays at 0.0%. The verdict stays *rejected*. The text above keeps the figures of the earlier run.
