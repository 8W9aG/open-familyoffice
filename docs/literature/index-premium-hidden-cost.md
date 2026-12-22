# The Index Premium and Its Hidden Cost for Index Funds

**Citation.** Antti Petajisto (New York University Stern School of Business). "The Index Premium and Its Hidden Cost for Index Funds". *Journal of Empirical Finance* 18(2), March 2011, pp. 271–288. [doi.org/10.1016/j.jempfin.2010.10.006](https://doi.org/10.1016/j.jempfin.2010.10.006).

**Status.** **Planned.** Closes #1366. `docs/tickers/SNDK.md` notes that `SNDK` joined the S&P 100 on 2026-09-19 and fell 55.6% by 2026-12-17. We test a post-inclusion fade rule (`sp100-post-inclusion-fade`) using `index-history`.

**Read.** Read on 2026-12-22 from the author's public summary page (`petajisto.net`) and published abstract. The publisher gates the journal PDF, so we did not inspect year-by-year sub-period tables verbatim.

## Summary

**Claim.** Mechanical buying and selling by index funds creates large temporary price impacts around index additions and deletions. This imposes a hidden annual turnover drag on passive funds.

**Method.**

- **Sample.** Index additions and deletions for the S&P 500 and Russell 2000 from 1990 to 2005.
- **Event window.** Cumulative market-adjusted returns from the announcement date to the effective inclusion or deletion date, plus post-effective-date reversal checks.
- **Cost metric.** Lower-bound annual index turnover cost computed from event price impacts times annual index turnover.

**Findings, as the source reports them.**

| Index and event | Mean price impact | Annual index drag |
| --- | ---: | ---: |
| S&P 500 additions (1990–2005) | +8.8% | 21–28 bp/year |
| S&P 500 deletions (1990–2005) | −15.1% | included above |
| Russell 2000 additions (1990–2005) | +4.7% | 38–77 bp/year |
| Russell 2000 deletions (1990–2005) | −4.6% | included above |

## Where the claims go beyond the evidence

- **Announcement vs. effective date:** Most of the +8.8% addition premium occurs between announcement and effective date. Our `index-history` dataset records only effective dates, so only post-inclusion reversion is testable here.
- **Post-2005 compression:** Index-arbitrage desks and liquidity-providing ETFs expanded sharply after 2005. Later empirical studies show smaller S&P 500 inclusion premia.
- **Sample size in S&P 100:** The S&P 100 has far fewer annual changes than the S&P 500 or Russell 2000. That limits statistical power on single-index tests.
- **Winner selection:** Stocks entering the S&P 100 are typically large, fast-rising momentum winners, so unconditional shorting after inclusion fights strong secular trends.

## Use in this repo

- **Direct test on `index-history`:** The rule language exposes `member(sp100)`, so `member(sp100) > 0` combined with `lag(member(sp100), 60) == 0` identifies new S&P 100 additions causally without look-ahead.
- **Conditioning on run-up:** Unconditional shorting fights steady compounders. Our post-inclusion fade test (`sp100-post-inclusion-fade`) therefore conditions on additions in the top quintile of trailing 126-day return, matching `SNDK`'s September 2026 entry.
- **Dataset gap:** Capturing the pre-effective announcement-to-inclusion run-up would require registering S&P press-release announcement dates.
