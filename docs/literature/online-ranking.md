# A Bayesian approximation method for online ranking

**Citation.** Ruby C. Weng (National Chengchi University) and Chih-Jen Lin (National Taiwan University). *A Bayesian Approximation Method for Online Ranking*. *Journal of Machine Learning Research* 12, 267–300, published in January 2011. The [paper](https://jmlr.org/papers/v12/weng11a.html) is open. It links its [code](http://www.csie.ntu.edu.tw/~cjlin/papers/online_ranking), which I did not open. The authors thank Microsoft Research for the TrueSkill code. The paper states no funding.

**Status.** **Planned.** The study of trader skill (#3709) uses this paper's Algorithm 1 through the `openskill` package. #3761 would test a second design.

**Read.** Read on 2026-12-20 from the text layer of the open PDF, in the paper's own words. I read Sections 1 to 7 and Appendices A to C. I did not read Appendices D to F, which derive Algorithms 2 to 4. I did not look at Figure 1, or check the paper's code or data. The checks in *Use in this repo* are my own simulations. Their update gives the same ratings as `openskill` 6.2.0.

## Summary

**Claim.** Short formulas can update the ratings of players in games with many teams. The paper says that their accuracy is "competitive" with TrueSkill's, in much less time.

**Method.** Each player's skill has a normal prior with mean $\mu$ and variance $\sigma^2$. After a game, the exact posterior needs an integral. The paper evaluates the slope and the curvature of the log-likelihood at one point, the prior mean. For two players in the Bradley-Terry model, the update is:

$$c = \sqrt{\sigma_i^2 + \sigma_q^2 + 2\beta^2}, \qquad p = \frac{1}{1 + e^{-(\mu_i - \mu_q)/c}}$$

$$\mu_i \leftarrow \mu_i + \frac{\sigma_i^2}{c}(s - p), \qquad \sigma_i^2 \leftarrow \sigma_i^2 \max\left(1 - \gamma\,\frac{\sigma_i^2}{c^2}\,p(1 - p),\ \kappa\right)$$

Here $s$ is 1 for a win, 0.5 for a tie and 0 for a loss. The variance update rests on these assumptions:

- **The posterior is narrow and normal.** The paper expects it to be "concentrated" at the prior mean. The result then becomes the normal prior of the next game.
- **Opponents' uncertainty goes into the noise.** The paper adds each $\sigma^2$ to $\beta^2$. It derives this for the normal model, and extends it to Bradley-Terry by an approximation.
- **The factor $\gamma$ is a choice, not a result.** The derivation gives $\gamma = 1$. The paper adds $\gamma \le 1$, "decided by users", so that the variance doesn't fall too fast. Its main tables use $\gamma = \sigma_i / c$.
- **Skill doesn't change, and games add separate information.** The variance never rises. The paper doesn't discuss games whose results move together.

The test data are the Halo 2 games of the TrueSkill paper. The measure is the share of pairs of teams that the current $\mu$ puts in the wrong order before each game. The starting values are those of TrueSkill: 25 for $\mu$, 25/3 for $\sigma$ and 25/6 for $\beta$.

**Findings, as the source reports them.** Each cell is the share of pairs predicted wrongly:

| Games | Number | Bradley-Terry, all pairs | Plackett-Luce | Thurstone-Mosteller, all pairs | TrueSkill |
| --- | --- | --- | --- | --- | --- |
| Free for all, up to 8 players | 5,943 | 30.59% | 31.74% | 44.65% | 30.82% |
| Two small teams | 27,539 | 33.97% | 33.97% | 36.46% | 35.23% |
| One against one | 6,227 | 32.53% | 32.53% | 32.41% | 32.44% |
| Two large teams | 1,199 | 37.30% | 37.30% | 39.37% | 38.15% |

- **Time:** 1.2 seconds against 13 for TrueSkill on the free-for-all games, both in F#.
- **Few games:** one against one, with at most 5 past games on average, Bradley-Terry is wrong for 38.70% of 2,367 pairs. TrueSkill is wrong for 38.36%.
- **The choice of $\gamma$:** with $\gamma = 1/k$ for $k$ teams, Thurstone-Mosteller falls from 44.65% to 33.13% on the free-for-all games. Bradley-Terry goes from 30.59% to 31.24%.

The paper recommends Bradley-Terry with all pairs, or Plackett-Luce.

## Where the claims go beyond the evidence

**The paper gives no error for any number.** In one-against-one games, TrueSkill leads by 0.09 points. One error rate there, on 5,715 pairs, has a standard error of about 0.6 points. So "competitive" is fair, but the table can't rank the two methods there. The lead of 1.26 points for small teams is probably real.

**The uncertainty is never tested.** The tables count wrong orders, and read only $\mu$. They don't score a probability, and they don't check whether $\sigma$ fits the errors. So the paper has no evidence that $\sigma$ is calibrated.

**The factor $\gamma$ has no derivation.** The paper explains it as a way to slow the fall of the variance. It reports two choices, on the same games that it uses for the comparison.

**One game, one source.** All four sets come from the beta test of Halo 2. The authors took most of the TrueSkill errors from the earlier paper, and did not run it on games with teams.

**One sentence disagrees with its table.** The text says that Thurstone-Mosteller is "consistently worse" than TrueSkill. In one-against-one games, it is better, by 0.03 points.

**Credit.** The authors call their approximation "only a kind of heuristics". They checked the measure with TrueSkill's authors. They also show the poor results of their own third model.

## Use in this repo

**Our game is the simplest case.** #3709 rates one trader against one opponent of known strength, the price. With two teams, the paper's pairings and Plackett-Luce give the same update. So the choice of model changes nothing there.

**One update is too small for a new player.** I compared it with the exact posterior, for a win between two players with the same prior:

| Prior `sigma` | Exact rise in `mu` | The paper's rise | Exact `sigma` after | The paper's `sigma` after |
| --- | --- | --- | --- | --- |
| 8.33 (new) | 3.57 | 2.64 | 7.53 | 8.07 |
| 4.00 | 1.14 | 0.98 | 3.84 | 3.94 |
| 1.50 | 0.185 | 0.180 | 1.489 | 1.497 |

The gap nearly closes once `sigma` is small. So the approximation itself matters most for short records.

**With independent games, `sigma` is too large, not too small.** I simulated 20,000 players with skills from the package's prior. Each plays an opponent of known strength, so the exact posterior is available:

| Games | Rule | `sigma` | Real error (RMSE) | Skill inside the 95% interval |
| --- | --- | --- | --- | --- |
| 100 | Exact posterior | 1.47 | 1.52 | 95% |
| 100 | $\gamma = 1$, no `tau` | 1.53 | 1.62 | 95% |
| 100 | Package defaults | 2.34 | 2.11 | 98% |
| 1,000 | Exact posterior | 0.48 | 0.50 | 95% |
| 1,000 | $\gamma = 1$, no `tau` | 0.48 | 0.53 | 95% |
| 1,000 | Package defaults | 1.59 | 1.25 | 99% |

- **The derived rule works.** With $\gamma = 1$, it almost matches the exact posterior.
- **The factor $\gamma$ wastes data.** With $\gamma = \sigma / c$, `sigma` falls with the cube root of the number of games, and not the square root. Each later game then moves `mu` too much. For 1,000 games, this alone raises the error from 0.53 to 0.82. The package's `tau` raises it to 1.25.
- **This is right only if skill changes.** A large `sigma` helps a rating to follow a player who improves. #3709 asks about lasting skill, so it pays the cost.

**Correlated games: the interval fails slowly, then badly.** I gave the games of one event a shared shock, with 100 games a player and the package's defaults:

| Correlation inside an event | 4 games an event | 10 games an event |
| --- | --- | --- |
| 0 | 98% | 98% |
| 0.25 | 95% | 89% |
| 0.5 | 92% | 79% |
| 0.8 | 86% | 66% |
| 1 (copies) | 76% | 52% |

Each cell is the share of true skills inside the 95% interval. The last row agrees with the copies in the [review of OpenSkill](openskill.md). The extra width from $\gamma$ hides a mild correlation. So an interval that looks right can hold two errors that cancel.

**A wide prior can explain the slope in #3709.** The study finds that wins rise by only 0.19 for each 1 of predicted edge, and blames correlated markets. The prior is another cause. The package's prior `sigma` means that a player one step above average wins 80% of even games. No trader against a fair price is likely to be that good. I gave players less skill than the prior expects, with independent games:

| Spread of true skill, as a share of the prior | A player one step above average wins | Slope, 25 games | Slope, 100 games | Slope, 400 games |
| --- | --- | --- | --- | --- |
| 1 | 80% | 0.96 | 0.96 | 0.98 |
| 0.25 | 59% | 0.41 | 0.66 | 0.80 |
| 0.1 | 54% | 0.10 | 0.24 | 0.39 |

With skill as the prior expects, correlation of 0.8 in events of 4 games lowers the slope only to 0.91. So correlation alone probably doesn't give 0.19, and grouping the games may not repair it. This is a simulation at even prices, not a test on the wallets.

**What would change.** #3761 plans to group the games of one event. It should also test a smaller prior `sigma`, fitted on data before the first cut-off, and $\gamma = 1$ with `tau` at zero. Each is one more trial. I put this on #3761, and the point about the slope on #3709.

**What to cite it for.** #3709 can cite this paper for the update rules. It can't cite it for a calibrated `sigma`, which the paper doesn't test.

**For the maintainer.** None. The paper suggests no change to the decision rule.
