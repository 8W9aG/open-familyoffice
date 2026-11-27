# Event Study Testing with Cross-sectional Correlation of Abnormal Returns

**Citation.** James W. Kolari (Texas A&M University) and Seppo Pynnönen (University of Vaasa, Finland). "Event Study Testing with Cross-sectional Correlation of Abnormal Returns." *The Review of Financial Studies* 23(11), November 2010, pp. 3996–4025, [doi.org/10.1093/rfs/hhq072](https://doi.org/10.1093/rfs/hhq072). Advance Access 21 September 2010. The Academy of Finland and the OP-Group research foundation funded it. The data are CRSP daily returns, which need a licence. No code.

**Status.** **Planned.** #11 tests strategies across many assets, and #89 estimates the number of independent trials. This paper's correction for correlated returns on a common date bears on both. No code in the repo uses it yet.

**Read.** Read on 2026-11-27 from the published PDF, 30 pages, which the maintainer supplied. Oxford Academic sells it to subscribers only. I read all of it in the authors' own words, with Tables 1 to 7 and Figure 1. I didn't see the online appendices, which hold the single-industry results and the survey of 76 studies. I recomputed Table 2 from the paper's variance formula, and checked the other numbers below.

## Summary

**Claim.** When firms share an event date, even small correlation between their abnormal returns makes the usual tests reject far too often. An adjusted version of the Boehmer, Musumeci and Poulsen (BMP) test fixes this, and stays valid when the event also raises volatility.

**Method.**

- **The key result.** For n scaled abnormal returns with average correlation ρ̄, the variance of their mean is σ²(1 + (n − 1)ρ̄)/n. So one number, the average correlation, carries the whole correction.
- **The ADJ-BMP test.** Multiply the BMP t-statistic by √((1 − r̄)/(1 + (n − 1)r̄)), where r̄ is the average correlation of the estimation-period residuals. The factor is the same for cumulative abnormal returns over several days. ADJ-PATELL applies 1/√(1 + (n − 1)r̄) to the Patell test.
- **The simulation.** 1,000 random portfolios of 50 CRSP stocks, 1990 to 2005, each with a common random event day. Abnormal returns come from the Fama–French three-factor model, the market model, market-adjusted or mean-adjusted returns. The event can raise variance by an average factor of 1.5, 2 or 3. The paper tests size with no event and power with an added abnormal return of ±0.5% to ±3%.
- **The rivals.** An unadjusted cross-sectional t-test, the Patell and BMP tests, the portfolio test, and Corrado and Zivney's rank test.

**Findings, as the source reports them.**

| Setting | Number | Value |
| --- | --- | --- |
| Table 2: 10 firms, ρ̄ = 0.05, nominal 5% | true rejection rate, BMP and Patell | 0.11 and 0.10 |
| Table 2: 100 firms, ρ̄ = 0.05 | the same | 0.43 and 0.42 |
| Fama–French residuals, 50 firms | average residual correlation, mean and median | 0.022 and 0.003 |
| Table 4: no event-induced variance | rejection rate: unadjusted, Patell, BMP | 0.124, 0.156 and 0.153 |
| The same | rejection rate: portfolio, ADJ-PATELL, ADJ-BMP, rank | 0.055, 0.063, 0.051 and 0.055 |
| Table 4: event variance ×3 | rejection rate: portfolio, ADJ-PATELL, ADJ-BMP, rank | 0.255, 0.285, 0.051 and 0.055 |
| Table 5: abnormal return +1% | power: portfolio, ADJ-BMP, rank | 0.372, 0.665 and 0.705 |
| Table 7: 21-day window, abnormal return +3% | power: ADJ-BMP and rank | 0.414 and 0.286 |
| Table 7: 21-day window, no event | ADJ-BMP rejection rate | 0.065 |

I recomputed Table 2 from the paper's formula. Under the null, the Patell statistic has variance 1 + (n − 1)ρ̄, and BMP has that divided by 1 − ρ̄. All 48 cells I checked (n = 5, 10, 100 and 200, both tests) match to two decimals. The 95% band for a 5% rate over 1,000 replicates is [0.036, 0.064], as stated. The log-return correction for 40% annual volatility is 0.032% a day, as stated.

## Where the claims go beyond the evidence

**One correlation for all pairs.** The correction uses the average residual correlation, and assumes the event leaves it unchanged. The authors state that if an event changes correlations, the result "may be as dramatic as ignoring cross-correlation". Market-wide events, such as rate decisions, are the likely case.

**A few portfolios carry most of the correlation.** With Fama–French residuals, the mean correlation is 0.022 but the median is 0.003. So a few portfolios carry most of the correlation, and the average hides that.

**US equities, one period.** The evidence is CRSP daily returns from 1990 to 2005, with 1,000 replications per cell. The paper doesn't test other markets, crises or intraday data.

**The rank test is not dominated.** For single days and short windows the rank test has slightly more power than ADJ-BMP (0.705 against 0.665 at +1%). ADJ-BMP wins only for windows of 11 days or more.

**Inconsistencies in the text.**

- Equation 14 defines z with √(1 − (n − 1)ρ̄) in the denominator. It must be √(1 + (n − 1)ρ̄), as in Equation 13.
- Section 5.1.2 lists the tests that hold their size as "PORT, ADJ-PATELL, ADJ PORT, and RANK". There is no ADJ-PORT test, and the context means ADJ-BMP.
- Section 5.1 says the market-model and market-adjusted residuals cut correlation by "about 65%". The market-model cut is 64%, but the market-adjusted cut is 52% (0.064 to 0.031).
- The reference for Fama and French (1993) gives the title of their 1992 paper.

**Credit.** The authors show that their own ADJ-PATELL fails when the event raises volatility, and that ADJ-BMP edges past the band at 21 days. They name changing correlations as an open problem, and survey 76 published studies to show how common the issue is.

## Use in this repo

**The same factor gives the effective number of trials.** The variance of a mean of n correlated items is σ²(1 + (n − 1)ρ̄)/n. That makes n/(1 + (n − 1)ρ̄) the effective number of independent items. #89 can use this for correlated trials in the ledger: 100 trials with ρ̄ = 0.05 count as about 17. It is a simple first estimate beside clustering methods (`multiple-testing-clustering.md`).

**Pooled tests across assets need the correction.** Any test that averages a strategy's returns across assets on the same dates assumes independence. With 100 assets and ρ̄ = 0.05, a nominal 5% test rejects 42% to 43% of the time. #11's tests should either work on the portfolio's return series or apply this correction.

**Event-driven strategies need ADJ-BMP or the rank test.** For a strategy that trades on scheduled events, such as earnings or central-bank meetings, the paper's recommendation carries over directly. Use ADJ-BMP or Corrado and Zivney's rank test, with residuals from a factor model to cut the correlation. MacKinlay (#80) covers the event-study method around it.

**Betting on one event is one observation.** The same arithmetic applies to many bets on one match or one election. That matches the event clustering in the prediction-market reviews (`crowd-wisdom-calibration.md`).

**Nothing on overfitting or paper trading.** The paper concerns the size and power of one test. It says nothing on trials, parameter search or forward tests.

**A question for the maintainer.** Should #89 start from the n/(1 + (n − 1)ρ̄) estimate of independent trials, before anything more complex?
