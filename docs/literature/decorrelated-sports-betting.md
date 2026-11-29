# Exploiting Sports-Betting Market Using Machine Learning

**Citation.** Ondřej Hubáček, Gustav Šourek and Filip Železný (Department of Computer Science, Czech Technical University in Prague). "Exploiting sports-betting market using machine learning". *International Journal of Forecasting* 35(2), 2019, pp. 783–796. [doi.org/10.1016/j.ijforecast.2019.01.001](https://doi.org/10.1016/j.ijforecast.2019.01.001). The journal details come from Crossref. **This page doesn't review the paper's own text.** The journal is paywalled, and the group's own page failed a certificate check. So the page reviews Hubáček's PhD thesis, which draws on this paper and on its follow-up. That is Ondřej Hubáček, *Sport prediction market modeling with portfolio optimization*, Czech Technical University in Prague, February 2024, [in CTU's repository](https://dspace.cvut.cz/handle/10467/114141). Železný supervised it, and Šourek (now Šír) co-supervised. The odds come from Pinnacle for 2010 to 2014, and from several bookmakers before that. No funding is stated in the parts read.

**Status.** **Planned.** The project has no sports data registered yet. #425 builds strategies, and `sports-betting-strategies.md` covers the same group's sizing rules. No code in the repo uses this.

**Read.** Read on 2026-11-29 from the thesis PDF, 154 pages. I extracted the text. I read the front matter, the publication list, and Part IV, "Beating the Bookies", chapters 16 to 19, in the source's own text. I read Table 19.2 in full. The thesis says that "some contents of this thesis have appeared previously" in the 2019 paper and in a 2023 one. So its numbers may differ from the 2019 paper's. I didn't see the figures.

## Summary

**Claim.** A bettor beats the bookmaker by being wrong in different places, not by being more accurate. The bettor profits where its forecast disagrees with the odds and is right. So a model trained to be less correlated with the bookmaker can profit even though it is less accurate.

**Method.**

- **Data.** NBA box scores, seasons 2000 to 2014, about 985 games a season. Each team's first 10 games of a season seed its season statistics.
- **Model.** A convolutional network on player-level statistics, the top 10 players by playing time, and a team-level version. Each feature is a season-to-date average. The odds are an input in some versions and left out in others.
- **The decorrelation.** The loss is mean squared error plus $\gamma$ times the product of the model's error and the bookmaker's error. A larger $\gamma$ pushes the model away from the bookmaker.
- **Betting.** Each round of 15 games is a portfolio. The stakes maximise the Sharpe ratio of the round's expected returns (the `sharpe` strategy), or are equal (`unif`). Each round gets the same budget, so it isn't Kelly growth. A confidence threshold drops forecasts near 50%.
- **Test.** Train on all past seasons and test on the next, from 2006 to 2014. Ten runs each.

**Findings, as the source reports them.** Seasons 2006 to 2014, 9,093 games (Table 19.2). The profit column is the return on investment, $\rho$. The table doesn't state its unit, but the values read as percent.

| Setting | Number | Value |
| --- | --- | --- |
| The bookmaker's favourite | accuracy | 69% ± 2.5% |
| Models without the odds as input | correlation with the bookmaker | 0.87 |
| Models with the odds as input | correlation with the bookmaker | 0.95 |
| Player-level, no odds, $\gamma$ = 0 | ρ, `sharpe` and `unif` | 0.38 ± 0.10, −5.12 ± 0.11 |
| Player-level, no odds, $\gamma$ = 0.4 | ρ `sharpe`, accuracy | 1.74 ± 0.14, 67.15% |
| Team-level, no odds, $\gamma$ = 0 | ρ `sharpe` | −0.94 ± 0.12 |
| Team-level, no odds, $\gamma$ = 0.8 | ρ `sharpe` | 1.37 ± 0.08 |
| Any model, $\gamma$ = 1.0 | ρ `sharpe` | negative, −0.37 to −1.92 |
| `sharpe`, $\gamma$ from 0.4 to 0.8 | sign of ρ | positive for every model |

## Where the claims go beyond the evidence

**The best γ is chosen on the test seasons.** The profit is positive for γ from 0.4 to 0.8, and negative at 0 for some models and at 1.0 for all. The thesis reports the whole grid, which is honest, but a bettor would have to choose γ before the seasons. The table doesn't show a γ chosen on past seasons only.

**The odds changed source in 2010.** Before 2010 the odds come from several bookmakers, and from 2010 only from Pinnacle, with a smaller margin. The thesis notes this causes "higher profits in late seasons". So the profit isn't against one consistent market.

**Small profits, many settings.** The best results are 1 to 2 percent per round. They come from two models, two input sets, six values of γ, two strategies and several thresholds. With 10 runs, the standard errors measure training noise, not the uncertainty of nine seasons of betting.

**No limits or costs beyond the margin.** The returns use the closing odds as given. They don't model limits on stake size, or a bookmaker who closes a winning account.

**Credit.** The thesis states that the bookmaker is more accurate, and reports the full grid of γ with the losing ends. It also names the change of odds source. It separates single-round portfolio sizing from Kelly growth.

## Use in this repo

**Decorrelating from the bookmaker (point 1).** The model is trained with a penalty for agreeing with the bookmaker where both are wrong. Whether to give it the odds as input is a choice: with them, its correlation with the bookmaker is 0.95, and without them 0.87. On profit, the thesis finds the choice "inconclusive". For a strategy here, decorrelation is a training choice with one parameter, γ, which counts as a trial for each value tried (#7).

**Portfolio sizing (point 2, #72, #73).** The `sharpe` strategy sizes a round of bets for the best Sharpe ratio, and beat equal stakes in every row of Table 19.2. `sports-betting-strategies.md` (the same group) finds that Kelly and maximum-Sharpe sizing with estimated probabilities can ruin a bettor, and prefers fractional Kelly. `kelly-parameter-uncertainty.md` gives the shrink factor. A strategy here would size with fractional Kelly, as those reviews suggest, and treat the Sharpe-ratio portfolio as one more trial.

**The period, odds and profit (point 3).** NBA, 2006 to 2014, against closing odds: Pinnacle's from 2010, and several bookmakers' before. The best return is about 1 to 2 per round in the table's units, after the margin. That is small beside the margin itself, and the change of odds source lifts the later seasons. Against today's closing odds, and with stake limits, the edge would likely be smaller. That is my reading, not the thesis's.

**The follow-up (point 4).** The thesis lists "Beating the market with a bad predictive model", by Hubáček and Šourek, *International Journal of Forecasting* 39(2), 2023, pp. 691–719. An open version is [arXiv:2010.12508](https://arxiv.org/abs/2010.12508). Part IV of the thesis draws on it, so this page covers its main idea. I wouldn't review it separately unless a strategy here uses decorrelation.

**Scoring the forecasts (#109).** The thesis judges models by accuracy and profit. `calibration-sports-betting.md` finds that choosing a model by calibration gives better returns than choosing by accuracy. A strategy here would score the forecasts with proper scoring rules (`proper-scoring-rules.md`) as well as by profit.
