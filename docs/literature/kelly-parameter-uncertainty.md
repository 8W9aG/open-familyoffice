# Optimal Betting under Parameter Uncertainty: Improving the Kelly Criterion

**Citation.** Rose D. Baker and Ian G. McHale (Centre for Sports Business, Salford Business School, University of Salford). "Optimal Betting Under Parameter Uncertainty: Improving the Kelly Criterion." *Decision Analysis* 10(3), 2013, pp. 189–199, [doi.org/10.1287/deca.2013.0271](https://doi.org/10.1287/deca.2013.0271). I read the authors' manuscript dated 21 March 2013. It thanks the editor and referees, so it is probably the accepted version. The tennis data are from tennis-data.co.uk. No code. The paper states no funding.

**Status.** **Planned.** #8 lists what a strategy reports, and a betting strategy's stake rule is part of that. #74 reviews Kelly's good and bad properties. This paper gives a rule for shrinking a Kelly stake by the error in the estimated probability. No code in the repo uses Kelly sizing yet.

**Read.** Read on 2026-11-27 from the authors' manuscript, 20 pages, which the maintainer supplied. The publisher's site and the Salford repository both refused automated fetches. I read all of it in the authors' own words, with Tables 1 to 3 and Figures 1 and 2. I didn't compare it with the printed article. I checked Eq. 5, the paper's closing formula, the die probabilities, Table 1's known-probability utilities and Figure 2's starting stake.

## Summary

**Claim.** The Kelly stake plugs in an estimated win probability, and so it overbets. When the probability has an error σ, shrinking the stake by a factor k < 1 raises the expected log utility out of sample. A simple formula gives the factor.

**Method.**

- **The problem.** With fractional odds b and win probability p, Kelly bets s*(p) = ((b + 1)p − 1)/b of the bankroll. With an estimate Q of p, which has mean p and variance σ², the bettor stakes k·s*(Q). Theorem 1 proves that the expected log utility rises as k falls below 1, for any non-degenerate Q.
- **The factors.** The "beta" method solves for k* exactly, taking Q as beta-distributed. The approximate method (Eq. 5) is k* = s*(p)² / (s*(p)² + ((b + 1)/b)² σ²). Half-Kelly is optimal when σ ≈ p − 1/(1 + b). The paper's proposed stake is ((b + 1)p − 1)³ / (b{((b + 1)p − 1)² + (b + 1)²σ²}).
- **Other utilities** (Section 4). Shrinkage holds for log and isoelastic utilities. For exponential utility and very good odds, the best stake can grow instead.
- **A simulation.** Even-money bets on throwing a six in five tosses of a die, and in three. There are 10,000 runs of 100 bets each. In half the runs the bettor knows p. In the other half the bettor estimates it from 8 to 20 sets of tosses.
- **Tennis.** ATP matches from 2005 to 2008 fit a logistic model on the log ratio of ranking points. The model bets on 2009 matches. σ comes from half the variance of the gap between the model's and the bookmaker's log-odds.

**Findings, as the source reports them.**

| Setting | Number | Value |
| --- | --- | --- |
| Table 1, favourable bet, p known | mean log utility, Kelly and half-Kelly | 1.98 and 1.47 |
| Table 1, p estimated | mean log utility: Kelly, half-Kelly, approximate, beta, binomial | 0.682, 1.238, 0.936, 1.061 and 1.090 |
| The same | median final bankroll: Kelly and half-Kelly | 2.1 and 3.5 |
| Table 2, unfavourable bet, p estimated | mean log utility: Kelly, half-Kelly, approximate, beta, binomial | −0.698, −0.253, −0.296, −0.322 and −0.313 |
| Table 3, tennis 2009 | mean log utility: Kelly, half-Kelly, approximate, beta | −0.0482, −0.0161, −0.0024 and −0.0027 |
| The same | Brier score: model and bookmaker | 0.2271 and 0.1886 |

I checked Eq. 5 against its first form and against the half-Kelly condition, and both agree. Kelly's expected log growth over 100 even-money bets is 1.93 at p = 0.598, which matches Table 1's 1.98. Figure 2's stake at σ = 0 is 0.234 for p = 0.599 and b = 1.1, which matches the figure.

## Where the claims go beyond the evidence

**Half-Kelly beat the proposed methods.** With p estimated, half-Kelly had the highest mean log utility in both simulations: 1.238 against at most 1.090, and −0.253 against at most −0.296. The paper says that its method "dominates the Kelly method" and that half-Kelly "is not adaptive". Neither table shows the method beating the fixed rule that bettors already use.

**The rule needs σ, and σ is the hard part.** The simulation gives the bettor a binomial standard error. The tennis study splits the model–bookmaker disagreement equally between them, which the authors call "crude". They also note that σ is hardest to estimate when it is largest.

**The tennis study can't show a gain.** The model's Brier score is 20% worse than the bookmaker's, which the paper calls "slightly larger". Every method has a negative mean utility, and the authors state that no excess is significant. So the data show that shrinking loses less with a weak model, not that it wins.

**No errors on the simulations.** The tables give means over 10,000 runs, with no standard error. The gaps between the shrinkage methods (0.936 to 1.090) may be within noise.

**Inconsistencies in the text.**

- The chance of a six in five tosses is 1 − (5/6)⁵ = 0.598, not "≃ 0.57". Table 1's utilities match 0.598.
- The text says that Kelly's mean utility "was less than unity, so it would have been better not to bet". With log utility and a starting bankroll of 1, not betting has utility 0 (Table 2's known-p rows). Kelly's 0.682 beats not betting.
- The paper writes the uniform distribution's σ as (1/12)^−1/2 ≈ 0.289. (1/12)^½ is 0.289.
- The tennis text says the beta method's best k "was negative, so the optimum feasible value was zero". Table 3 still shows it betting on 46% of matches.

**Credit.** The authors state that σ is hard to estimate, that the tennis gains aren't significant, and that the model is weaker than the bookmaker's. Theorem 1 is a clean result: with any unbiased error in p, full Kelly overbets.

## Use in this repo

**Full Kelly on an estimated edge overbets.** Theorem 1 holds for any strategy that sizes positions from an estimated probability or edge. The repo should never size at full Kelly from a backtest estimate. A fixed fraction, such as half-Kelly, did at least as well as the paper's own method in its tests.

**Shrinkage needs the edge's error, which #8 already plans.** Eq. 5 shrinks by the ratio of the edge to its standard error. A strategy that reports its Sharpe ratio with an interval (#8) has that ratio. The harness (#87) could report the Eq. 5 factor beside the strategy's suggested size, as a check on how much the stake should shrink.

**The same idea applies to portfolios.** The paper cites Kan and Zhou (2007), who show the same overbetting for mean–variance weights. That bears on #25, combining strategies, where estimated weights also overreach.

**A weak model can't be rescued by sizing.** The tennis result shows that shrinkage only reduces losses when the model is worse than the market. Calibration against the market (`calibration-sports-betting.md`) comes first.

**Nothing on overfitting or paper trading.** The paper studies one source of error, the noise in p. It says nothing on trials, model choice or forward tests.

**A question for the maintainer.** Should the repo's betting and position sizing default to a fixed fraction of Kelly, such as one half? Or should it use a shrinkage factor from each strategy's estimated edge and its error?
