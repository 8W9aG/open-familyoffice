# Sports Sentiment and Stock Returns

**Citation.** Alex Edmans (Wharton School, University of Pennsylvania). Diego García (Kenan-Flagler Business School, University of North Carolina at Chapel Hill). Øyvind Norli (Norwegian School of Management). "Sports Sentiment and Stock Returns." *The Journal of Finance* 62(4), August 2007, pp. 1967–1998. [doi.org/10.1111/j.1540-6261.2007.01262.x](https://doi.org/10.1111/j.1540-6261.2007.01262.x). Open copy of the published article on [Edmans's site](https://alexedmans.com/wp-content/uploads/2024/06/Soccer.pdf). The paper is chapter 2 of Edmans's MIT Sloan thesis. It joins two earlier papers, "Football and Stock Returns" (García and Norli) and "Soccer, Sentiment, and Stocks" (Edmans). The paper names no funding. Soccer results come from www.rdasilva.demon.co.uk, ratings from www.eloratings.net, and index returns and volume from Datastream. The paper links no code or data. The citation in #812 was correct.

**Status.** **Used.** #1912 tested the loss effect out of sample, from 2005, on 38 country funds and 28 local indices. The paper is [Does the Soccer Loss Effect Survive Out of Sample, on Country Funds, After Costs?](../../papers/soccer-loss-effect/README.md). The loss effect was +1.7 bp over 198 date portfolios (one-sided p = 0.60), and the harness rejects both registered strategies (`soccer-loss-both-short`, `soccer-loss-short`). #2063 holds the close qualifiers and the Elo test.

**Read.** Read on 2026-12-04 from the 32-page published PDF, through its text layer. I read all five sections, the Appendix, Tables I–VIII and Table AI verbatim. I read the Appendix's country selection for soccer and cricket, but not the rest of its sport-by-sport notes. The reference list I did not read. The paper has no figures. A web-fetch subagent found the PDF but could not read it, so I extracted the text myself.

## Summary

**Claim.** A loss by a country's national soccer team lowers that country's stock index on the next trading day, and a win has no effect. The authors read the loss effect as a change in investor mood, not as news about cash flows.

**Method.**

- **Events.** 1,162 soccer matches by 39 countries, 1973–2004: 638 wins and 524 losses. They are all World Cup and continental-cup games (European Championship, Copa America, Asian Cup), and 406 "close" qualifying games. A qualifier is close when the two Elo ratings differ by less than 125 points, after 100 points go to the home team. The authors leave out the US and Canada, because club sports dominate there. A second sample has 1,550 cricket, rugby, ice hockey and basketball matches for 24 countries.
- **Returns.** Datastream total-return indices (price indices where no total-return index exists), as daily log returns in local currency. The event day is the first trading day after the match.
- **Abnormal return.** Model (1) regresses each country's return on its own lag, the world index return at `t − 1`, `t` and `t + 1`, weekday dummies and holiday dummies. The residual is the "abnormal raw return". A GARCH(1,1) fit, then a scaling to mean zero and unit variance per country, gives the "abnormal normalized return".
- **Test.** Model (2) regresses the residuals on win and loss dummies, by game type, with panel-corrected standard errors. These allow heteroskedasticity and correlation across countries on the same day. The null is that match results don't move markets. The alternative, set in advance from the psychology literature, is a positive win effect and a negative loss effect.
- **Checks.** Date portfolios against the clustering of games on a few dates (Table IV, Panel A). 10% trimmed means against outliers (Table IV, Panel B). Top Seven soccer nations against the rest (Table III). Elo win probabilities against an economic explanation (Table VI). Small against large and growth against value indices (Table VII). Abnormal volume against a liquidity explanation (Table VIII).

**Findings, as the source reports them.** Coefficients on raw returns are in percent a day (0.212 is 21.2 bp). Panel B of Table II, Table IV and Table VII use the abnormal normalized returns. A GARCH model scales these to unit variance for each country, so their coefficients are in standard deviations. The text calls Table IV A's −0.149 "−14.9 basis points" (p. 1981), but the caption of Table IV describes normalized returns. The t-statistics are in brackets.

| Setting | Measure | Reported value |
| --- | --- | --- |
| Table I, 39 countries, days with no game | Mean and SD of daily log return | 0.058%, 1.449% (`N = 181,796`) |
| Table I, all soccer games | Mean return after wins / after losses | 0.050% (638) / −0.184% (524) |
| Table II A, raw abnormal returns, all games | `βW` / `βL` | 0.016 [0.27] / −0.212 [−3.27] |
| Table II A, elimination games | `βW` / `βL` | 0.046 [0.43] / −0.384 [−3.24] |
| Table II A, World Cup elimination games | `βW` / `βL` | 0.090 [0.53] / −0.494 [−2.71] (56 losses) |
| Table II A, World Cup group games | `βL` | −0.380 [−2.23] (81 losses) |
| Table II A, continental-cup group games | `βL` | −0.022 [−0.14] (117 losses) |
| Table II A, close qualifying games | `βW` / `βL` | −0.049 [−0.52] / −0.131 [−1.29] |
| Table II B, normalized returns, all games | `βW` / `βL` | −0.019 [−0.47] / −0.157 [−3.68] |
| Table III, Top Seven, all games / World Cup | `βL` | −0.217 [−2.59] / −0.374 [−3.30] |
| Table III, other 32 countries, all games | `βL` | −0.139 [−2.89] |
| Table IV A, date portfolios, all games | `βW` / `βL` | −0.033 [−0.79] (389 dates) / −0.149 [−3.33] (358 dates) |
| Table IV B, 10% trimmed means, all games | `βL` | −0.126 [−3.50] |
| Table V A, other sports, all games | `βW` / `βL` | −0.013 [−0.39] / −0.084 [−2.21] |
| Table V A, cricket / basketball / ice hockey | `βL` | −0.187 [−1.85] / −0.208 [−2.11] / 0.083 [1.02] |
| Table VI A, Elo model, all games, 1993–2004 | `α0` / `α1` / `α2` | −0.162 [−3.06] / 0.142 [2.18] / −0.004 [−0.03] |
| Table VI B, rational restrictions, all games | Kodde–Palm Wald-D | 9.274 (p = 0.018) |
| Table VII, 1990–2004, small / large indices | `βL` | −0.245 [−3.32] / −0.093 [−1.33] |
| Table VII, small / large indices | `βW` | −0.141 [−2.50] / −0.007 [−0.12] |
| Table VII, growth / value indices | `βL` | −0.149 [−2.83] / −0.141 [−2.58] |
| Table VIII, abnormal volume, all games | `βW` / `βL` | −0.045 [−0.90] / −0.018 [−0.33] |

The Elo win probabilities correlate at 0.929 with betting odds, which exist for "slightly less than 60%" of the games. A footnote gives a rebound of 7.2 bp on the second day after all soccer losses, "close to 5%" one-sided, in no table. The authors put 40 bp of the UK market at $11.5 billion, about three times the value of all Premier League clubs.

## Where the claims go beyond the evidence

**Many subsamples, and no correction for multiple tests.** Tables II–VIII report more than 100 coefficients. Many loss coefficients are near zero or not significant: close qualifiers (−0.131 [−1.29]), continental group games (−0.022 [−0.14]) and ice hockey (0.083 [1.02]). The paper makes no correction. The claim "increasing in game importance" rests on ordered point estimates. The authors could not reject that the Top Seven and the other countries have equal coefficients (footnote 13, test not shown).

**The abnormal-return model uses the full sample.** Model (1), the GARCH fit and the normalization each use every country's whole series. An investor in 1990 did not have those coefficients. The effect is large next to the model's fit, so this is unlikely to create it. But a tradable test must fit the model on past data only.

**Wins have an effect in small stocks.** Table VII gives a win coefficient of −0.141 [−2.50] for small-cap indices and −0.096 [−2.10] for growth indices. A mood story predicts a positive or zero effect after a win. The text does not discuss these two negative win effects.

**A proxy, not prices, rejects the economic explanation.** Table VI uses Elo win probabilities, not prices. The paper does not say if each rating is as of the match date. Odds exist for less than 60% of games, and the paper reports no Table VI on the odds. The Wald test rejects the rational restrictions for all games (p = 0.018), but not for elimination games (p = 0.358).

**The trading claim is not tested.** The conclusion suggests "shorting futures on both countries' indices before an important match". The paper shows no such strategy, no costs and no out-of-sample period. The authors say that the events are too rare for a dedicated portfolio, and that small stocks and shorting make the effect hard to trade. "In monthly terms ... exceed 7%" scales a one-day coefficient. It is not a monthly return that an investor earns.

**The data stop in 2004, and the rules came from the same data.** The definition of a close qualifier (125 Elo points, 100 for home) and the Top Seven list came from the authors. The paper does not test other cut-offs.

**Small inconsistencies in the published text.** Section II gives 905 other-sport wins, but Tables I and V give 903. Table I's Panel B says 25 countries, but Table V and Table AI give 24. The text gives the daily volatility as "1.449 basis points" and the small-stock loss effect as "−0.245 basis points". Table I shows that the units are percent. The caption of Table VI says that Panel A is World Cup games and Panel B all cups. The panels are the unrestricted and the restricted model, on 1,118 games that include qualifiers.

**Credit.** The authors state a one-sided hypothesis in advance, and criticise studies that do not. They report date portfolios, trimmed means and a volume test. They also report the null win effects, the weak qualifier results and the ice hockey result against their hypothesis.

## Use in this repo

**A mood event with a sign stated in advance (#812).** The paper is a clear example of the registration that #812 asks for. The event is outside the market, the sign comes from psychology, and the test is one-sided. #812's emotion series read emotion from text. A match result shows mood with no text to classify, so it has no leakage risk from a language model.

**The repo has neither the events nor the instruments.** `registry/datasets/football-data.yaml` holds club leagues and their odds, not national teams. No single-country equity ETF is in `registry/tickers/`, only `EFA`, `EEM` and `ES`. #1912 needs an international results dataset, pre-match Elo ratings and country ETFs, and lists each one.

**Expect a smaller effect in what the repo can trade.** US-listed country ETFs hold mostly large caps. Table VII gives the large-cap loss effect as −0.093 [−1.33], not significant, against −0.245 for small caps. A US-listed ETF also trades in another time zone, so its next close is not the local next close. #1912 records both points in its registration.

**Costs and capacity decide it, as the authors say.** A few dozen losses a year among liquid markets are a short, rare, one-day trade. It must pay the spread twice and a borrow fee through `open_familyoffice/evaluation/harness.py` and `open_familyoffice/costs/costs.py`. Every variant of #1912 goes in one trial family in `open_familyoffice/evaluation/trials.py`.

**Elo and odds already link to the betting work.** The paper's Elo probability, equation (5), has the same form as the expected score in `open_familyoffice/strategies/football/pricing/football_elo_disagreement.py`. That strategy uses a goal-based Elo built from past results only. Its 0.929 correlation with odds supports Elo as a free proxy where odds are missing.

**Later tests of the effect.** #1913 reviews two later papers that tested the loss effect again, on European indices and on the US market.
