# On Determining Probability Forecasts from Betting Odds

**Citation.** Erik Štrumbelj (University of Ljubljana, Faculty of Computer and Information Science). `On determining probability forecasts from betting odds`. *International Journal of Forecasting* 30(4), 2014, pp. 934–943. [doi.org/10.1016/j.ijforecast.2014.02.008](https://doi.org/10.1016/j.ijforecast.2014.02.008). Crossref and the PDF's own header give the volume, issue and pages, which match the issue and the `shin` package's citation. The paper gives no funding or tool disclosure. The data are not released.

**Status.** **Planned.** RQ6 (#33) and every betting strategy need the market's probability from odds that include a margin. The repo has no code for it yet: `open_familyoffice/data/markets/football.py` keeps the raw odds. #746 adds one definition, by this paper's method.

**Read.** Read on 2026-11-29 from the PDF that the maintainer attached to the issue, 10 pages, with a text layer. I read all of it, with Tables 1 to 4 as the text layer gives them. I didn't see Figures 1 to 5, which show the methods' ranks, the calibration plots and the market-size fits. I checked the paper's formulas by running them (see *Use in this repo*). I also read the `shin` package's metadata on PyPI.

## Summary

**Claim.** Probabilities from betting odds by Shin's model are more accurate forecasts than those from basic normalisation or from regression on the odds. Bookmakers differ in accuracy, and the Betfair exchange is not always the best source, especially in small markets.

**Method.**

- **Basic normalisation.** With decimal odds $o_i$ for $n$ outcomes, take the inverse odds $\pi_i = 1/o_i$. Their sum $\beta$, the booksum, exceeds 1 by the margin. Then $p_i = \pi_i / \beta$.
- **Shin's model.** Shin (1993) assumes that a share $z$ of the money comes from insiders who know the result. The bookmaker sets odds to break even against them. Jullien and Salanié (1994) invert the model to give the probabilities, below.
- **Regression.** An ordered logit (three outcomes) or a logit (two) on the inverse odds. Logit fits it on the first third of the data, and LogitR refits it as it rolls.
- **Data.** 48,126 matches from 2008/09 to 2011/12, in 37 competitions. The sports are basketball, handball, ice hockey, football and volleyball. The odds are the final odds before the start, from 13 fixed-odds bookmakers and Betfair. Betfair's median matched volume per match measures each competition's market size.
- **Scores.** The ranked probability score (RPS), and the Brier score with a decomposition into reliability and resolution. The paper ranks the methods per bookmaker and competition, and compares the ranks with Friedman and Nemenyi tests at 1%.

Shin's probabilities, from Jullien and Salanié's inversion, are

$$
p_i = \frac{\sqrt{z^2 + 4(1 - z)\,\pi_i^2/\beta} - z}{2(1 - z)}
$$

The share $z$ is the value that makes the $p_i$ sum to 1, found by fixed-point iteration from $z = 0$. With two outcomes it has a closed form, $z = (\pi_+ - 1)(\pi_-^2 - \pi_+) / (\pi_+(\pi_-^2 - 1))$, where $\pi_+ = \pi_1 + \pi_2$ and $\pi_- = \pi_1 - \pi_2$.

**Findings, as the source reports them.**

| Result | Setting | Number |
| --- | --- | --- |
| The best method, by RPS | 412 bookmaker–competition pairs | Shin 217, basic 103, Logit 67, LogitR 25 |
| Mean rank | The same | Shin 1.75, basic 2.24, LogitR 2.98, Logit 3.03 |
| Shin against basic | Significant at 1% | Overall, and for basketball, handball and football. Not significant for volleyball, and basic is ahead, not significantly, for hockey |
| Mean RPS, basic against Shin | 33,981 matches that every listed bookmaker covers (Table 2) | Bet365 0.2110 against 0.2106, Betfair 0.2101 against 0.2100 |
| The example in the text | Odds 1.80, 3.75, 4.33 (booksum 1.06) | Basic 0.528, 0.255, 0.217. Shin 0.535, 0.250, 0.215 |
| Calibration | All methods, sports with draws | Each departs from calibration in the small (p < 0.001), and underestimates the draw |
| Shin's gain against market size | Correlation with log volume, by bookmaker (Table 4) | −0.44 to −0.66, all significant |

## Where the claims go beyond the evidence

**The gains are small.** Shin's mean RPS beats basic normalisation by 0.0001 to 0.001, a 0.35% to 1.05% improvement by the paper's own measure. The ranks are consistent, but a strategy would rarely change a bet over it.

**Shin's model is a story about insiders.** The model's $z$ is a share of insider money. In sports, that may be better forecasting or match-fixing, as the author says. The method's success shows that it removes the margin well. It doesn't show that $z$ measures insiders.

**Final odds only, from one period.** The paper uses odds recorded just before the start, from 2008 to 2012. It doesn't test earlier odds, where the margin and the favourite–long-shot bias may differ.

**No method handles the draw.** Every method underestimates the draw in football, hockey and handball. The author says this suggests that none captures how bookmakers price draws.

**Credit.** The paper ranks methods within each bookmaker and competition, so it doesn't pool unlike markets. It allows for multiple comparisons with the Nemenyi test, and it reports where Shin's method fails to win.

## Use in this repo

**One method, one definition (point 1).** The project should turn odds into probabilities with Shin's method, in one function that every betting strategy and RQ6 (#33) import. Basic normalisation is simpler, but it lost to Shin's method in most pairs and in each sport where the difference was significant. The function should take a match's decimal odds and return the probabilities and $z$. It should also accept a method name, so that a study can report basic normalisation beside it as a check. #746 holds this work.

**Two outcomes (point 2).** I checked the claim in the `shin` package's docs by running the paper's formulas. With two outcomes, Shin's probabilities equal the additive method's, $p_i = \pi_i - (\beta - 1)/2$, to every digit printed. For odds of 1.05 and 9.0, both give 0.9206 and 0.0794, where basic normalisation gives 0.8955 and 0.1045. The equality holds in each of four cases I ran, from even odds to a long shot. Take a binary prediction market whose yes and no prices sum to more than 1. The project's method there is to subtract half the excess from each. The paper itself doesn't state this equality. A price is a probability as it stands only when the yes and no prices sum to 1. That matters for the Kalshi and crowd-calibration work (`kalshi-makers-takers.md`, #77, and `crowd-wisdom-calibration.md`, #79).

**The favourite–long-shot bias (point 3).** Basic normalisation removes the margin in proportion to each price, so a long shot keeps most of its margin. Shin's method takes more of the margin from the long shot, as the two-outcome example shows. This is how bookmakers price the bias that `favourite-longshot-bias.md` reviews: bettors overpay for long shots. A strategy that bets on long shots against basic-normalised probabilities would think it has an edge that is only margin.

**The `shin` package or the formula (point 4).** The package is MIT-licensed, at version 0.2.2 (October 2025), from one author's repository. The formula is a few lines, and the paper's example gives a test (0.535, 0.250, 0.215). The project should write the formula, with that test and the two-outcome identity as a second test. That avoids a dependency for one function. The package can serve as a cross-check in the tests.

**Which bookmaker.** The paper finds Betfair best in football, the largest market, but not always in smaller ones. For RQ6, the closing odds in `registry/datasets/football-data.yaml` include Pinnacle from 2012/13 and the market average. The paper doesn't test Pinnacle, so the choice of bookmaker is itself a trial (#7) for any study that makes it.

**For the maintainer.** None. The paper suggests no change to the decision rule.
