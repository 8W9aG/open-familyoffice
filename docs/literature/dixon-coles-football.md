# Modelling Association Football Scores and Inefficiencies in the Football Betting Market

**Citation.** Mark J. Dixon and Stuart G. Coles (Department of Mathematics and Statistics, Lancaster University). "Modelling Association Football Scores and Inefficiencies in the Football Betting Market." *Journal of the Royal Statistical Society: Series C (Applied Statistics)* 46(2), 1997, pp. 265–280. [doi.org/10.1111/1467-9876.00065](https://doi.org/10.1111/1467-9876.00065). Received November 1995, revised September 1996. No code. The match data come from yearbooks and a weekly magazine, keyed in by colleagues at Lancaster. The odds come from "local branches of major UK bookmakers". The paper states no funding.

**Status.** **Used.** Implemented in `open_familyoffice/betting/dixon_coles.py`, evaluated through the sports-betting evaluator `open_familyoffice/betting/betting.py`, and registered as strategy `dixon-coles-football` on English divisions E0–E3 (`football.py`, #726, #742), scored against Shin de-margined closing odds (`odds.py`, `scoring.py`, #109).

**Read.** Read on 2026-11-29 from the published article, 16 pages, which the maintainer supplied on the issue. I read the whole text with `pdftotext`. The text layer lost the Greek letters, so I read equations (4.1)–(4.7) and (5.1) from the page images. I read Figure 4 from its image too, so its values below are approximate. Figures 1–3 were seen only through their captions and the text. The copy is not in the repo.

## Summary

**Claim.** A Poisson model of each team's goals has attack and defence strengths that change over time. Its match probabilities are good enough to bet against bookmakers' fixed odds at a positive expected return.

**Method.**

- **Data.** 6,629 English league and cup results from the 1992–93 to 1994–95 seasons, over the Premier League and divisions 1–3: 92 teams. The 1995–96 season, with bookmakers' odds, is the test.
- **The model** (4.1, after Maher, 1982). Take home team i against away team j. Home goals are Poisson with mean λ = αᵢβⱼγ, and away goals Poisson with mean μ = αⱼβᵢ. Here α is a team's attack, β its defence and γ the home effect. One constraint, mean α = 1, leaves 185 parameters.
- **The low-score correction** (4.2). The scores 0–0, 1–0, 0–1 and 1–1 depart from independence in the data (Table 2). A factor τ multiplies the four probabilities: 1 − λμρ, 1 + λρ, 1 + μρ and 1 − ρ. The marginals stay Poisson.
- **Fitting with past data only** (4.5). At each time t the parameters maximise a "pseudolikelihood" over matches before t. Each match is weighted by φ(t − tₖ) = exp(−ξ(t − tₖ)).
- **Choosing ξ** (4.7). The rate ξ maximises the sum of the log probabilities of the observed outcomes (home, draw, away), predicted one match date ahead. In half-weeks, ξ = 0.0065. The authors say the results hold "across a range of ξ-values". The model needs at least 60 half-weeks of data.
- **The betting rule** (§5). Bet on an outcome when the model's probability over the bookmaker's unscaled implied probability exceeds a threshold r > 1. Each bet is one unit, and the return is the mean over bets.

**Findings, as the source reports them.**

| Setting | Number | Value |
| --- | --- | --- |
| 1992–95, all matches | home wins, draws, away wins | 46 : 27 : 27 |
| 1992–95, observed over expected under independence | ratio for 0–0, 1–0, 0–1, 1–1 (home first) | 1.115, 0.937, 0.920, 1.057 |
| Division means, August 1995 | attack α, Premier to division 3 | 1.38, 1.07, 0.83, 0.73 |
| The example odds | bookmaker's take | 11% |
| Random betting | expected return per unit | −0.11 |
| 1995–96, betting rule, r = 1.2 | return | "borderline significantly different from −0.11" |
| 1995–96, betting rule | return | positive "for any r > 1.1" |
| 1995–96, Figure 4, read from the image | mean return at r = 1.0, 1.2, 1.4 | about −0.10, +0.05, +0.40 |

The time weight's half-life is ln 2/ξ ≈ 107 half-weeks, about a year. That is my arithmetic.

## Where the claims go beyond the evidence

**The profit rests on one season and an unknown number of bets.** The test is 1995–96 alone. The paper never states how many bets each r placed. Figure 4 shows a mean only "when there are more than 10 sample values", so the high ratios may rest on a few bets.

**The bootstrap band never clears zero.** In Figure 4 the lower 90% band stays below zero at every r. So the data do not show a positive return. They show, at best, a return above the bookmaker's take, and the authors call even that "borderline".

**The threshold is chosen after the test.** r is read off Figure 4, which is computed on the test season. Each r is a trial on the same data, and the paper makes no correction for the search.

**The rule's ratio is ambiguous.** §5 first rescales the bookmaker's probabilities to sum to 1, for Figure 3. The rule then divides by the unscaled probability, which includes the take. Figure 4's axis says only "ratio of model probabilities to bookmakers' probabilities". A reader cannot tell which ratio the return curve uses.

**No score of the probabilities.** ξ is chosen by the log score on outcomes, which is a proper scoring rule. But the paper never compares the model's log score with the bookmakers' own. So it does not show that the model is more accurate than the odds, which its argument needs.

**Odds from local branches, in 1995.** The odds were fixed about a week before each match, at high street prices with an 11% take. Today's online and exchange markets are sharper, and their margins are a few per cent. The authors cite Dixon and Pope (1996) for a fuller test, then still a submission.

The authors state some limits themselves. They call the result variable, and say "there is considerable variability in the plot which makes it difficult to draw definitive conclusions".

## Use in this repo

**The repo has the data to test it properly.** `football-data.co.uk` gives English results from 1993/94, pre-match odds from up to 10 bookmakers from 2000/01, and Pinnacle's closing odds from 2012/13 (`football-data.md`). That is 25 seasons against the paper's one, and against sharp prices. #742 builds the model as a strategy unit, fitted at each date on past matches only, as the paper's (4.5) already requires.

**The bet must use the odds that were on offer.** The paper bets at odds fixed a week ahead. `football.py` dates the pre-match odds as "after market opening", and keeps the closing odds apart. #742 bets at the pre-match odds, and uses the closing odds only to score.

**ξ, r and the bookmaker are trials.** The paper chose ξ on the training years, which is sound, but chose r on the test season. In the repo each choice is a trial in the ledger (#7), and the verdict deflates for the search.

**Score the probabilities, not only the profit.** The paper's own (4.7) is the log score. `scoring.py` (#109) has it and the Brier score, with a Diebold–Mariano test against a reference forecast. The reference should be the de-margined closing odds. A model that loses to them on the log score has no edge, whatever one season's profit says (`calibration-sports-betting.md`, `proper-scoring-rules.md`). Closing line value is RQ6 (#33).

**The benchmark is the take.** Random betting loses the bookmaker's margin, here 11%. #742 reports that null and the return of backing the favourite. `football-betting-efficiency.md` tests the market's own calibration over 11 leagues, and is the prior: such markets are close to efficient.
