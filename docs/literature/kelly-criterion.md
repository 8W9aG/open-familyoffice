# The Good and Bad Properties of the Kelly Criterion

**Citation.** Leonard C. MacLean (Dalhousie University), Edward O. Thorp (E.O. Thorp and Associates, and University of California, Irvine) and William T. Ziemba (University of British Columbia, and others). "Long-term capital growth: the good and bad properties of the Kelly and fractional Kelly capital growth criteria." *Quantitative Finance* 10(7), August 2010, pp. 681–687. [doi.org/10.1080/14697688.2010.506108](https://doi.org/10.1080/14697688.2010.506108). Also a chapter of *The Kelly Capital Growth Investment Criterion* (World Scientific, 2011). No code or data, and no funding is stated. Thorp ran an investment firm, and the authors report their own bets.

**Status.** **Planned.** A betting strategy in the registry states how it sizes its bets, and the verdict (#12) judges the risk. This paper lists what Kelly sizing does and doesn't promise. No code in the repo uses it yet.

**Read.** Read on 2026-11-27. The journal version is behind a paywall, and its open copy on eScholarship refused an automated download. I read the authors' draft of 1 January 2010, "Good and bad properties of the Kelly criterion", 11 pages. A Berkeley course page hosts it ([stat.berkeley.edu](https://www.stat.berkeley.edu/~aldous/157/Papers/Good_Bad_Kelly.pdf)). It is the book-chapter version, and the journal text may differ. I extracted it with `pdftotext` and read all of it. I saw the figures only through their captions. I recomputed the blackjack table and two examples.

## Summary

**Claim.** The Kelly criterion, which maximises the expected logarithm of wealth, maximises the long-run growth rate. But its bets can be very large, so it is risky in the short term. Fractional Kelly trades growth for safety, and betting more than Kelly only adds risk.

**Method.** A list of properties, each with its source, plus observations and a short appendix. The paper reports no new data or experiment.

- **Good.** Kelly asymptotically maximises the growth rate and the median of log wealth. It minimises the expected time to a large goal. It never risks ruin. It needs only the current bet, not the future ones (a "myopic" policy). Its wealth beats any other strategy's by a factor t with probability at most 1/t.
- **Bad.** Bets can be a large share of wealth when the edge is large, such as 64% on one horse race. With a fixed fraction, equal wins and losses leave the bettor behind: W₂ₙ = W₀(1 − f²)ⁿ. The average rate of return converges to half the arithmetic rate.
- **Fractional Kelly.** Betting a fraction α of Kelly matches a negative power utility −w^δ, with α = 1/(1 − δ), for lognormal assets. Half Kelly is δ = −1 and quarter Kelly δ = −3. Betting twice Kelly gives a growth rate equal to the risk-free rate.
- **Errors in inputs.** Errors in means cost about 20 times as much as errors in variances, citing Chopra & Ziemba (1993). That paper gives about 11 at its base risk tolerance and 21 at its highest (`errors-in-means-variances.md`).

**Findings, as the source reports them.**

| Setting | Number | Value |
| --- | --- | --- |
| Blackjack, 2% edge, p = 0.51, full Kelly | probability of doubling before halving | 0.67 |
| The same, half Kelly | probability of doubling before halving, relative growth | 0.89, 0.75 |
| The same, twice Kelly | the same | 0.50, 0.00 |
| Errors in means against variances against covariances | relative cost | about 20 : 2 : 1 |
| 700 bets, each with a 14% edge, full Kelly | worst outcome from $1,000 | $18 |
| The same | chance of at least $100,000 | 16.6% |
| Two assets, means 20% and 10%, volatility 10% each | years for the first to lead with 95% confidence | 5 |
| The same, volatilities 20% and 10% | the same | 157 |
| Coin games with edges 1.0% and 1.1% | trials for an 84% chance the better one leads | 2 million |

My recomputation agrees with the blackjack table under the continuous approximation. Relative growth is 2k − k² at k times Kelly. The probability of doubling before halving is 0.67, 0.89 and 0.50 for k = 1, 0.5 and 2. For the two assets I get 5.4 years when the processes are independent. For the second pair I get about 19 years when independent, and less when correlated, not 157. The paper takes that number from Thorp (2006) without the working.

## Where the claims go beyond the evidence

**A summary, not a study.** The paper lists results from other work. Most properties hold asymptotically, for known probabilities. The paper says so: the theory is straightforward "when the underlying probability distributions are fairly accurately known", which "is usually not the case".

**The great investors are anecdotes.** "Buffett seems to act similar to a fully Kelly bettor" and Keynes like "a 80% Kelly bettor" rest on wealth graphs from another paper.

**One number I couldn't reproduce.** The 157 years for the second pair of assets doesn't follow from two geometric Wiener processes with the stated means and volatilities.

**Errors in the draft.** It refers to "this volume" and to "Section 6 of this volume", which marks it as a book chapter. The table title appears twice, a reference names "W. T. g", and "(E − M − r)" in the appendix should be (E_M − r₀).

**Credit.** The authors state the bad properties beside the good ones. They warn that "any strategy can lose substantially", and that Kelly may not be on the mean-variance frontier. They also warn that the better strategy can take a very long time to show.

## Use in this repo

**Kelly needs probabilities the repo doesn't have.** Every good property assumes known odds. With estimated probabilities, full Kelly ruined every run in the staking review (`docs/literature/sports-betting-strategies.md`). A strategy in the registry should bet a stated fraction of Kelly, and #73 (betting under parameter uncertainty) should say how small.

**Never bet more than Kelly.** Beyond Kelly, risk rises and growth falls, to the risk-free rate at twice Kelly. The verdict (#12) can reject a strategy whose sizing exceeds full Kelly at its own estimated edge.

**Errors in the edge matter most.** Errors in means cost about 3 to 21 times more than errors in variances, by the risk tolerance (`errors-in-means-variances.md`). A betting or trading strategy's estimate of its edge needs its error, as the proper-scoring and Sharpe reviews argue (`docs/literature/proper-scoring-rules.md`).

**Telling two strategies apart takes long.** Two coin games with edges of 1.0% and 1.1% need two million trials. RQ5 (#32) shouldn't expect a forward test to separate strategies with close edges. The bookmaker review (`docs/literature/beating-the-bookies.md`) reaches the same conclusion with real bets.

**Report the path, not only the growth.** The paper's safety measure is the chance of doubling before halving. The harness (#87) can report it, beside the drawdown and the ruin rate.

**A question for the maintainer.** What fraction of Kelly should a betting strategy use by default, until #73 gives a rule: half, a quarter, or less?
