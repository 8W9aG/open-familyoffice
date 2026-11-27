# Optimal Sports Betting Strategies in Practice

**Citation.** Matej Uhrín, Gustav Šourek, Ondřej Hubáček and Filip Železný (Department of Computer Science, Czech Technical University in Prague). "Optimal sports betting strategies in practice: an experimental review." [arXiv 2107.08827](https://arxiv.org/abs/2107.08827), July 2021. Published in *IMA Journal of Management Mathematics* (2021), [doi.org/10.1093/imaman/dpaa029](https://doi.org/10.1093/imaman/dpaa029). The journal swapped the authors' names, so this page cites the arXiv version, as the authors do. No code or data. The basketball and football odds are Pinnacle's. The football results come from the Open International Soccer Database, and the horse races from the Korean racing authority. The Czech Science Foundation (grant 20-29260S) funded the work.

**Status.** **Planned.** #11 tests a strategy's sensitivity, and #12 sets the verdict. This paper compares how much to stake on each bet, under one protocol, in three sports. No code in the repo uses it yet.

**Read.** Read on 2026-11-27 from arXiv v1, 22 pages. A subagent extracted the whole text with `pdftotext` and read it. It checked Tables 5 to 7, Figures 2 to 4 and the key equations against page images. I checked the quotes behind two errors listed below. Nobody read the journal version.

## Summary

**Claim.** The textbook staking rules, the Kelly criterion and maximum Sharpe ratio, assume known probabilities. With estimated probabilities they often ruin the bettor. Fractional Kelly, with the fraction tuned to the estimation error, is the best practical choice. A worst-case Kelly, which takes the worst probabilities near the estimates, is the safest.

**Method.**

- **The data.** 2,700 Korean horse races, 16,000 NBA games (2000–2015, Pinnacle closing odds) and 32,000 football matches worldwide (Pinnacle opening odds).
- **The probabilities.** The authors' own models: a conditional logistic regression for horses, a convolutional network for basketball, gradient-boosted trees for football. Each predicts in time order. Only the horse-racing model beats the market by cross-entropy. The basketball and football models are worse than Pinnacle.
- **The strategies.** Simple rules (bet the largest discrepancy, bet the highest expected value). Kelly. Maximum Sharpe. Fractional Kelly and fractional Sharpe, with and without a cap on each bet. Kelly with a drawdown constraint. Worst-case Kelly, which takes the worst case over a box around the estimated probabilities (the paper's `distributionally robust` Kelly).
- **The protocol.** Split each data set into training and test parts. Choose each strategy's parameters on the training part, by the highest median final wealth such that few paths fall far. Then run the test part 1,000 times, each time reshuffling the order and dropping 10% of games. Wealth is reinvested, and ruin is falling below 0.01% of the starting bank.

**Findings, as the source reports them.** Test set, 1,000 runs, starting wealth 1.

| Sport, model against market | Strategy | Median final wealth | Ruin |
| --- | --- | --- | --- |
| Horse racing, model ahead | Kelly | 4.11 | 0.6% |
| The same | fractional Kelly | 3.39 | 0% |
| The same | worst-case Kelly | 2.97 | 0% |
| The same | bet the largest discrepancy | 0.0019 | 85.2% |
| Basketball, model behind | Kelly | 9.1 × 10⁻⁶ | 100% |
| The same | fractional Kelly | 2.4 | 0% |
| The same | worst-case Kelly | 1.39 | 0% |
| Football, model behind | Kelly | 2.3 × 10⁻⁹ | 100% |
| The same | fractional Kelly | 10.05 | 0% |
| The same | Kelly with drawdown constraint | 10.25 | 0% |
| The same | worst-case Kelly | 6.2 | 0% |

In every sport, the training runs end higher than the test runs. For example, football's best strategy reaches about 16 in training and 10 in test.

## Where the claims go beyond the evidence

**Profit with a worse model is not tested.** In basketball and football the model is worse than the market, yet fractional Kelly grows wealth 2.4 and 10 times. The paper doesn't explain this, and doesn't test it. One train–test split, of unstated ratio and possibly not in time order, supports it.

**The runs reshuffle the order.** Each run reshuffles the games and drops 10%. Final wealth under proportional staking doesn't depend on order, so the spread between runs mostly reflects the dropped games. It understates the uncertainty about the edge itself.

**No statistics.** The paper reports no intervals or tests, across ten strategies, three sports and their parameter grids.

**No costs beyond the margin.** The football bets use Pinnacle's opening line, the more favourable price, without limits on stakes. The horse-racing odds take the final pool and ignore the bettor's own effect on it. The authors note that bookmakers limit stakes, but they don't model it.

**Errors in the text.**

- Page 18 says that in football, "the mean final wealth performance of MPT is slightly lower than that of the Kelly-based strategies", citing Table 4. In Table 7, the mean-variance means are higher: 13.6 against 11.8, and 13.1 against 11.2. The pattern the text describes holds in basketball.
- Example 2.1 gives 0.5 · 1.9 · 1 + 0.5 · (−1) = −0.05. That sum is 0.45. The −0.05 needs the net odds of 0.9.
- Several references point to the wrong table: ruin is "reported for the horse racing dataset in Table 2", which is Table 5.
- The abstract recommends "an adaptive variant" of fractional Kelly, which the paper never defines.

**Credit.** The authors tune parameters on training data only, and report the ruin rate. They state that their selection rule is "somewhat arbitrary" and "slightly biased in favour of the Kelly approaches". They also state that no strategy profits in every setting.

## Use in this repo

**Stake by fractional Kelly, never full Kelly.** With estimated probabilities, full Kelly and maximum Sharpe ruined every run when the model was behind the market. A betting strategy in the registry should state its staking rule and its fraction. The fraction should come from training data, as here.

**Report ruin and the path, not only final wealth.** The paper's metrics are median final wealth, the lowest point reached and the ruin rate. The harness (#87) should report the same, beside the drawdown (`docs/literature/maximum-drawdown.md`).

**Compare the model with the market first.** The paper measures each model against the bookmaker by cross-entropy. That is the proper-score comparison of #109. A strategy whose probabilities lose to the market's shouldn't pass the verdict (#12) on the strength of its staking alone.

**Keep the bets in time order.** Reshuffling runs within a fixed set hides the uncertainty about the edge. The repo's bootstrap should resample blocks in time (`docs/literature/sharpe-ratio-difference-test.md`), and its forward tests should run in order.

**Model the venue.** Opening lines, stake limits and pool effects decide whether such a strategy can work. The cost model (#9) should hold them, as the bookmaker review (`docs/literature/beating-the-bookies.md`) also argues.

**A question for the maintainer.** Should the verdict (#12) reject a betting strategy whose probabilities don't beat the market's on a proper score, whatever its backtested profit?
