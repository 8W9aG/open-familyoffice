# Efficiency of Online Football Betting Markets

**Citation.** Giovanni Angelini and Luca De Angelis (Department of Economics, University of Bologna). "Efficiency of online football betting markets." *International Journal of Forecasting* 35(2), 2019, pp. 712–721, [doi.org/10.1016/j.ijforecast.2018.07.008](https://doi.org/10.1016/j.ijforecast.2018.07.008). I read the authors' revised manuscript ("REV1"), which thanks the editor and the referees. The odds and results are from football-data.co.uk. No code. The paper states no funding.

**Status.** **Planned.** #11 tests strategies for selection across many trials, and this paper tests 11 leagues at once. RQ6 (#33) asks whether beating the price predicts profit, and this paper's test is a check of the market's own calibration. No code in the repo uses the paper yet.

**Read.** Read on 2026-11-27 from the authors' revised manuscript, 23 pages, which the maintainer supplied. Elsevier's site refused automated fetches, and the Bologna repository holds no file. I read all of it in the authors' own words, with Tables 1 to 4. I read Figures 1 and 2 only for which curves cross zero. I didn't compare the manuscript with the printed article. I checked Table 4's odds against its probability ranges, the sample sizes, and the standard error of each mean return.

## Summary

**Claim.** A forecast-error regression tests whether bookmaker odds are efficient. With mean odds, all 11 European leagues are efficient. With the best odds across 41 bookmakers, three leagues show a favourite–longshot bias large enough to profit from. They are Italy, Greece and Spain, in and out of sample.

**Method.**

- **The data.** Home and away win odds from 41 online bookmakers, recorded on Friday or Tuesday afternoons, for 11 leagues from August 2006 to February 2017. That is 33,060 matches. The paper drops draws, whose odds showed no predictive content.
- **The test.** The forecast error is εᵢ = yᵢ − pᵢ, with pᵢ = 1/odds. A weighted least-squares regression of εᵢ on pᵢ has an intercept for each season (the margin) and a slope β. Its weights are pᵢ(1 − pᵢ), with standard errors clustered by match. β ≠ 0 means bias. The season intercepts never differ jointly, so the paper fits one intercept per league.
- **Efficiency curves.** The fitted error α + βp for each p, with a pointwise 95% band. Where the band's lower edge is above zero, a bettor profits on average.
- **The strategy.** Bet every match whose odds fall in the range where the band's lower edge is above zero. "In sample" fits on all seasons and bets on them. "Out of sample" fits up to 2015/16 and bets on 2016/17.

**Findings, as the source reports them.**

| Setting | Number | Value |
| --- | --- | --- |
| Mean odds, β significant | leagues (p) | Italy (0.041), Portugal (0.026), Greece (0.006) |
| Mean odds | margin α, range across significant leagues | 2.19% (Spain) to 5.24% (Portugal) |
| Best odds, β significant | leagues (p) | Italy (0.017), Portugal (0.014), Greece (0.003) |
| In sample, Italy: odds ≤ 1.67 | bets, hit rate and mean return | 896, 70.76% and 2.09% |
| In sample, Spain: odds 1.09 to 3.12 | the same | 3,618, 55.20% and 2.12% |
| In sample, Greece: odds ≤ 2.08 | the same | 1,451, 65.75% and 2.71% |
| Out of sample 2016/17, Spain: odds ≤ 3.22 | the same | 380, 44.69% and 2.25% |
| Out of sample 2016/17, Greece: odds ≤ 2.30 | the same | 171, 63.74% and 1.35% |
| RESET test, England (squares and cubes) | p | 0.024 |

Table 4's odds ranges match its probability ranges (1/0.5988 = 1.67, 1/0.4808 = 2.08, 1/0.3105 = 3.22 and 1/0.4348 = 2.30).

## Where the claims go beyond the evidence

**No mean return is significant.** Table 4 gives each strategy's bets and hit rate, so the average odds and the standard error of the mean return follow. In sample, the t-statistics are 0.95 (Italy), 1.39 (Spain) and 1.39 (Greece). Out of sample they are 0.39 (Spain) and 0.23 (Greece). The paper calls these "abnormal positive returns" with no test.

**"In sample" isn't a test.** The in-sample strategy picks its odds range from the same seasons it then bets on. Only the single 2016/17 season is out of sample, with 380 and 171 bets.

**Spain's inefficiency rests on a pointwise band.** With best odds, Spain's β is 0.0327 (p = 0.14), not significant. The paper still counts Spain as inefficient, because its efficiency curve's pointwise band clears zero over a range. A pointwise band isn't a test over a range of p, and the range was chosen where the band clears.

**Eleven leagues, two odds series, no correction.** The paper runs 22 slope tests and reports the significant ones. At a Bonferroni level of 0.05/11 = 0.0045, only Greece with best odds survives (p = 0.003). With mean odds, none does.

**The best odds may not be bettable.** The maximum of 41 bookmakers' quotes picks up stale or mistaken prices. Those bookmakers may also limit stakes or close winning accounts. The odds are Friday-afternoon quotes, not closing prices. The paper doesn't discuss whether a bettor could bet at these prices.

**Inconsistencies in the text.**

- Table 2's caption says Nⱼ is "the number of matches". The Nⱼ sum to 66,118, about twice the 33,060 matches. They count home and away observations.
- The data span 11 seasons (2006/07 to 2016/17), but the model has 10 season intercepts.
- Section 1 has a garbled sentence: "all the markets either are and may allow extra profits for bookmakers only".

**Credit.** The authors test the linear form with RESET tests, and report the England and Italy rejections at 5%. They allow for heteroskedastic errors and clustering within a match. They name non-linear efficiency curves as future work.

## Use in this repo

**The regression is a calibration test of the market.** Regressing outcome minus implied probability on implied probability tests the calibration of the market's probabilities. A betting strategy in the repo should first run this on its market and period. A strategy that bets against a calibrated market needs a better reason than a backtest. This complements calibration against the market (`calibration-sports-betting.md`).

**Report each betting result with its standard error.** As in the Walsh and Joshi review, the per-bet error makes a 2% return over a few hundred bets indistinguishable from zero. #8 should report yield per unit staked with its standard error for every betting strategy.

**Testing many markets is a multiple-testing problem.** 11 leagues and two odds series are 22 trials, and #7's ledger should count them as such. #11's corrections (`reality-check-and-spa.md`, `stepwise-multiple-testing.md`) apply.

**Best odds are a cost assumption.** Betting at the best of 41 quotes assumes accounts at every bookmaker, no limits and no stale prices. The repo's sports backtests should state which price they bet at, and use a price that a bettor could take at the time. That bears on RQ6 (#33): closing line value needs the price at bet time and the closing price, both recorded.

**One out-of-sample season isn't a forward test.** 171 bets can't separate a 1.35% edge from zero. A paper trade in a sports market should run until the per-bet error is small against the claimed edge.

**A question for the maintainer.** Should a sports betting strategy in the repo first show that its market fails a calibration test like this one? Or should its backtest count without that?
