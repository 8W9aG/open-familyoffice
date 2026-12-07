# Good Day Sunshine: Stock Returns and the Weather

**Citation.** David Hirshleifer (Fisher College of Business, Ohio State University) and Tyler Shumway (University of Michigan Business School). "Good Day Sunshine: Stock Returns and the Weather." Working paper, 28 March 2001, [SSRN 265674](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=265674). The paper was later published in *The Journal of Finance* 58(3), 1009–1032, June 2003, [doi.org/10.1111/1540-6261.00556](https://doi.org/10.1111/1540-6261.00556). Crossref gives the same journal, volume, issue, pages and date, so the citation in #812 is right. The weather data are the International Surface Weather Observations (ISWO), which the authors bought from NOAA's National Climatic Data Center. The returns are from Datastream. The paper gives no funding and links no code or data.

**Mismatch.** The text read here is the 2001 working paper, not the 2003 journal article that #924 names. The two abstracts differ in two places:

- The 2001 abstract says "If transactions costs are assumed to be minor, it is possible to trade profitably on the weather."
- The 2003 abstract says "Substantial use of weather-based strategies was optimal for a trader with very low transactions costs. However, because these strategies involve frequent trades, fairly modest costs eliminate the gains."

The 2003 abstract also says "morning sunshine". The 2001 text uses morning sky cover only in its trading test. This page takes its numbers from the 2001 text, and does not check the journal's tables.

**Status.** **Planned.** #812's paper reports the 14 emotion tests of #1986. This paper is the case of mood with no news in it, which those tests cannot isolate. No code or strategy depends on it. A weather strategy is not planned, for the reasons in *Use in this repo*.

**Read.** Read on 2026-12-04 from the 31-page SSRN PDF that the maintainer attached to #924. `pdftotext` gave a clean text layer. I read all four sections, the footnotes, the references and Tables I to VI in that text. Some minus signs were lost in the extraction of Section III.C. There, I took the signs from the sentences around the numbers. There are no figures. The 2003 abstract is from Crossref. No subagent read the paper.

## Summary

**Claim.** Sunny weather puts people in a good mood, and people misattribute that mood to their economic prospects. So the market index of a country rises more on days when the city of its main exchange is sunny. Given sunshine, rain and snow do not predict returns. No rational model explains the effect.

**Method.**

- **Sample.** 26 exchange cities, daily, from 1982 (or later) to 1997. A city enters only with returns from at least 1988 to 1997. The authors dropped nine cities whose sky cover records were incomplete, Tokyo, Frankfurt and Toronto among them. The panel has 92,445 city-days.
- **Weather.** Total sky cover (SKC) from ISWO, from 0 (clear) to 8 (overcast). The main measure is the mean from 6 a.m. to 4 p.m. local time. The authors subtract each city's mean for that week of the year, over all 16 years. The result has a global standard deviation of 2.19. Rain and snow are the share of each day's observations that report them, with the same adjustment.
- **Returns.** Daily index returns in local currency, nominal. Datastream's index for most cities, and a local index with a longer history for eight of them, such as the Bovespa for Rio de Janeiro.
- **Tests.** For each city, an OLS regression of the return on SKC, and a logit of the return's sign on SKC. A binomial test on the count of negative coefficients. A pooled OLS and a pooled logit, which assume independent errors. A regression with a constant for each city and panel-corrected standard errors (PCSE), which allow correlation across cities, different variances, and autocorrelation in each city. A linear probability model with a constant for each city and PCSE. The same tests with rain and snow added.
- **Trading test.** Sky cover from 5 a.m. to 8 a.m., with the same weekly adjustment. Each day, a "sunny" portfolio holds the cities with less cover than usual, with equal weights. A "cloudy" portfolio holds the others. The test is Britten-Jones (1999): it regresses a vector of ones on the market portfolio and a weather portfolio. A significant weight means that the weather portfolio adds to the mean-variance efficient portfolio. There are no costs.

**Findings, as the source reports them.**

| Setting | Measure | Value |
| --- | --- | --- |
| Table III, OLS, 26 cities | Cities with a positive SKC coefficient | 8 of 26, binomial p = 0.038 |
| Table III, OLS, 26 cities | Significant at 5%, two-tailed / one-tailed | 3 / 6 |
| Table III, logit, 26 cities | Cities with a negative SKC coefficient | 25 of 26, binomial p = 4 × 10⁻⁷ |
| Table III, logit, 26 cities | Significant at 5%, two-tailed | 5 |
| Table III, pooled OLS, 92,445 days | SKC coefficient (t) | −0.011 (−4.42) |
| Table III, PCSE, 92,445 days | SKC coefficient (z) | −0.010 (−3.97) |
| Table III, pooled logit | SKC coefficient (χ²) | −0.019 (41.3) |
| Section III.B, linear probability, PCSE | SKC coefficient (t) | −0.005 (−5.95) |
| Section III.B, pooled logit | Share of days with a positive return | 53.2% |
| Table IV, with rain and snow, pooled OLS / PCSE | SKC coefficient (t) | −0.010 (−3.84) / −0.009 (−3.38) |
| Table V, with rain and snow, pooled logit | SKC / rain coefficient (χ² for SKC) | −0.016 (26.66) / −0.207, significant |
| Section III.C, linear probability, PCSE | SKC / rain coefficient (z) | −0.0042 (−4.86) / −0.052 (−3.31) |
| Section III.A, New York logit, 1982–1989 | SKC coefficient (p) | −0.0136 (0.41) |
| Section III.A, New York logit, 1990–1997 | SKC coefficient (p) | −0.0578 (0.0007) |
| Section III.D, pooled OLS | Overcast day against a clear day | 0.088 percentage points of return |
| Section III.D, all cities | Mean / standard deviation of the daily return | 0.103% / 1.58% |
| Section III.D, pooled OLS | R² | 0.02% |
| Table VI, model 1 | Weight on the sunny portfolio (t) | 11.31 (2.95) |
| Table VI, model 2 | Weight on the cloudy portfolio (t) | −14.13 (−2.86) |
| Table VI, model 4 | Weight on sunny minus cloudy (t) | 6.86 (3.04) |

Returns are in percent. Every coefficient is per unit of sky cover, on the scale of 0 to 8.

## Where the claims go beyond the evidence

**The main tests aren't a forecast.** Tables III to V set the mean cover from 6 a.m. to 4 p.m. against that day's return. Part of that cover comes after the open, and in some cities after the close. Only Table VI uses morning cover, from 5 a.m. to 8 a.m. The 2003 abstract says "morning sunshine", so the journal version may have changed this.

**The seasonal adjustment uses the future.** Each week's mean cover comes from all 16 years. So the mean for a day in 1983 includes 1997. The bias is likely small, but no trader in real time could run the test of Table VI.

**The sign test treats correlated cities as independent.** The binomial p of 0.038 counts 26 independent draws. Table II shows cloud correlations of 0.74 between Amsterdam and Brussels, and 0.64 between Brussels and Paris. Return correlations reach 0.63 between Amsterdam and London. So the effective count of cities is smaller, and the true p is larger. The PCSE tests address this, and the authors present the sign test only as a "simple" check.

**"Rain and snow are unrelated to returns" is not what Table V shows.** In the pooled logit, the rain coefficient is −0.207 and "statistically significant". In the PCSE linear probability model, its z is −3.31. Only the OLS tests of Table IV find rain insignificant. So rain predicts the sign of the return, not its size. The abstract and the conclusion leave this out.

**The paper says it is free of data snooping, but it has choices.** The hypothesis came from psychology, and Saunders (1993) had already found the effect in New York. Then the authors chose the hours of 6 a.m. to 4 p.m., an adjustment by week, the cities with complete data, and eight local indices. They say other measures give "very similar results", but they show no table for them.

**The trading test has no costs and no test out of sample.** The weights of Table VI are in sample. The portfolios change each day, so they trade often. The returns are nominal and in local currency, so Rio de Janeiro has a mean of 0.806% a day from inflation. The 2003 abstract concedes that "fairly modest costs eliminate the gains".

**The effect is small.** An overcast day against a clear day is 0.088 percentage points, about 5% of a day's standard deviation. The R² is 0.02%. Only 3 of 26 cities are significant on their own in OLS.

**Credit.** The authors state the hypothesis and its sign before the tests. They test 26 markets, not one. They use PCSE to allow for correlation across cities, and show that the result holds. They add rain and snow as controls. They repeat Saunders' subperiods for New York, and say that eight years is too short to tell a stable effect from a decay. They say that a low R² is to be expected.

## Use in this repo

**Weather is mood with no news in it, and the emotion series is not.** The emotion scores in `docs/emotions.md` come from words in news about a ticker. A jump in fear is usually news about that ticker. So a return after the jump can be information, not mood. Sky cover is the reverse: it carries no news about a stock index. #812's paper should state this limit when it reports the 14 tests of #1986. Those tests can show that emotional news predicts a return, but not that mood does.

**#1986's pooled test already has the paper's honest form.** The emotion strategies in `docs/emotions.md` hold the tickers with equal weights against SPY. So each strategy has one return a day, as in Table VI. Correlation across tickers is inside that return, and needs no correction. A count of tickers with the expected sign would repeat this paper's binomial test, which assumes independent units. Keep the portfolio form.

**The repo's seasonal baseline is trailing, and the paper's is not.** `docs/emotions.md` scores a jump against the ticker's previous 60 days with a mention. The paper's weekly means use all 16 years. A weather series in this repo would need a trailing seasonal mean, for the same reason.

**A weather strategy isn't worth a trial.** The effect is at most 0.088 percentage points a day. The strategy changes its holdings every day, in 26 markets. The authors' own 2003 abstract says that modest costs remove the gain. Each test counts against the trial ledger (#7). So this review opens no issue for a weather strategy.

**The data would also be hard to get point-in-time.** The registry has no weather dataset. `noaa.md` finds that NOAA replaces real-time observations "45 to 60 days after the end of a month". A backtest would read the final values, not the cover known at 8 a.m. Morning cover from before 1997 also needs ISWO-type hourly data, which the authors bought.
