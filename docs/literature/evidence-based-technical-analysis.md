# Evidence-Based Technical Analysis

**Citation.** David R. Aronson. *Evidence-Based Technical Analysis: Applying the Scientific Method and Statistical Inference to Trading Signals*. Wiley Trading series. John Wiley & Sons, Hoboken, New Jersey. The copyright page says 2007, and the issue and most citations say 2006, the year the book came out. ISBN 0-470-00874-1, 978-0-470-00874-4. [Publisher's page](https://www.wiley.com/en-us/Evidence+Based+Technical+Analysis%3A+Applying+the+Scientific+Method+and+Statistical+Inference+to+Trading+Signals-p-9780470008744). The author taught technical analysis at Baruch College. He was also vice-president of Hood River Research, a firm that develops signal filters and predictive models. He earlier ran Raden Research Group, which built the data-mining software PRISM. The book says the full case-study results are at evidencebasedta.com. It releases no code, and its bootstrap test came from Quantmetrics, which the book calls "a patented product".

**Status.** **Planned.** #11 tests the best of many strategies after the search, and this book is the practitioner's case for that test. #7 must keep every rule that is tried. No code in the repo uses the book yet.

**Read.** Read on 2026-11-27 from the maintainer's PDF, 544 pages, a scan with OCR'd text. I read the introduction and the copyright page myself. Two subagents read chapters in full from the OCR'd text. One read chapters 5 and 6. The other read chapters 8 and 9, with the appendix and their endnotes. I checked their quotes and their headline numbers against the text, and dropped one quote that I couldn't find. I didn't read chapters 2 to 4 and 7, on psychology, philosophy, statistics and market theory. I read chapter 1 only on trading costs. Most figures didn't survive the OCR, so I use no number that appears only in a figure. Page numbers below are the book's.

## Summary

**Claim.** Subjective technical analysis makes no testable claim. Objective rules can be tested, but the search biases the best of many backtested rules upward. A test must allow for that search. On 6,402 rules on the S&P 500, such tests find no rule with significant returns.

**Method.**

- **One rule (chapter 5).** The null is that the rule's expected return on *detrended* data is not above zero. Detrending subtracts the market's mean daily change, so that a long or short bias earns nothing (p. 391, proved in the appendix). There are two tests:
  - a bootstrap of the rule's daily returns, centred on zero, which resamples days with replacement.
  - Masters' Monte Carlo permutation test, which pairs the rule's +1 and −1 positions with shuffled market changes.
- **Data-mining bias (chapter 6).** "The expected difference between the observed performance of the best rule and its expected performance" (p. 256). The book simulates it with artificial rules on 900 months of S&P 500 returns, with 10,000 replications for each case. It varies the number of rules, the number of observations, the correlation between rules and the spread of true merit.
- **Tests after a search (chapter 6).** White's Reality Check bootstraps the dates, the same dates for every rule, and takes the maximum mean. Masters' permutation version uses one shuffle for all rules, to keep their correlation. Both need the daily returns of every rule tried.
- **The case study (chapters 8 and 9).** 6,402 binary rules, always long or short, on the S&P 500 daily from November 1980 to July 2005. They enter at the next day's open. There are 858 trend rules, 2,808 extreme and transition rules and 2,736 divergence rules, built from 40 input series. Half of the rules are inversions of the other half. The parameters "were chosen without optimization on the basis of intuition" (p. 429). The rules pay no trading costs. The tests are White's Reality Check, with 1,999 replications, with and without the Romano–Wolf stepwise method, and Masters' test with it. The level is 5%.

**Findings, as the source reports them.**

| Setting | Number | Value |
| --- | --- | --- |
| Chapter 5, one rule (TT-4-91, a 91-day breakout on the Dow Transports) | return on detrended data, a year | +4.84% |
| The same | bootstrap p-value, 5,000 resamples | 0.0692 |
| Chapter 6, 50 useless rules | best observed return, and p against the best-of-50 null | +37% and 0.45 |
| Chapter 6, useless rules, 24 months | data-mining bias of the best of 2, 10, 50 and 400 | +8.5%, +22%, +33% and +48% |
| Chapter 6, mean absolute monthly S&P 500 change, 1928 to 2003 | percent a month | 3.97 |
| Chapter 9, the best of 6,402 rules (E-12-28-10-30) | return on detrended data, a year | 10.25% |
| The same | p-value, Reality Check and Masters' test | 0.8164 and 0.8194 |
| The same | centre of the best-of-6,402 null | about 11% |
| The same | return needed for p < 0.05, and for p < 0.001 | over 15% and over 17% |
| The same, uncorrected test | p-value of the best rule | 0.0005 |
| The same | rules "significant" at 0.05 without correction | about 320 |
| Chapter 9, Hsu and Kuan's study | complex rules among 39,832, and among the 229 significant | 8% and 82% (188) |

My checks agree with the text. 858 + 2,808 + 2,736 = 6,402. 5% of 6,402 is 320, which matches the book's "exactly what would be predicted to occur by chance". 3.97% a month is 47.6% a year, not compounded.

**Out-of-sample tests (chapters 6 and 9).** The book says one held-out test gives an unbiased estimate, but the held-out data loses its "virginal status" once used. The split is arbitrary: "Often it's a seat-of-the-pants call" (p. 321). It describes walk-forward folds, and training, test and validation sets, with the validation set used once. It prefers randomization tests, because they use all the data. The case study itself has no held-out period.

## Where the claims go beyond the evidence

**The resampling drops serial dependence.** The book's bootstrap resamples single days, and its Reality Check example resamples single dates. The permutation test shuffles single days. Each method destroys autocorrelation and volatility clustering, and neither chapter discusses it. White's own method uses the stationary bootstrap, with blocks (`reality-check-and-spa.md`).

**The permutation test needs detrended data.** Under a shuffle, a rule's mean is its net long share times the market's mean. So the null centre is zero only on detrended data. Chapter 5 detrends, but chapter 6 describes the test on "the market's raw returns". The claim that the bootstrap and the permutation test agree rests on Masters' simulations, which the book cites and doesn't show.

**A p-value of 0.0692 is called a rejection.** Chapter 5's heading reads "H0 Rejected—Rule Possibly Has Predictive Power". The book's own rule makes 0.05 the largest p-value that permits a rejection.

**The p-value and the interval are misread.** The book says the p-value "can also be interpreted as the probability Ho will be erroneously rejected when Ho is in fact true". That is α, the level, not p. It reads a 90% interval as "a probability of 0.90" that the expected return is inside it. That contradicts its own correct account of coverage over repeated samples.

**The null is not a trader's question.** The test asks whether a rule beats zero on detrended data, before costs. Chapter 1 says this is deliberate: the rules are tested for predictive power, not as trading strategies. So a significant rule would still need a test against buy-and-hold after costs. Short-look-back rules that flip daily would pay large costs.

**Some chapter 6 claims are wider than the experiments.**

- The claim that the penalty for more rules stops growing past "a rather low threshold" (pp. 311–312) comes from one invented distribution of merit. With equal merit, the bias keeps rising with log N.
- The summary says the spread of merit "was not explored experimentally" (p. 318). Yet the text calls the curve for that factor experimental (pp. 288–289).
- The outlier experiment gives no numbers.
- The power test against Hansen's critique gives no numbers, though half the case study's rules are inversions.

**One market, one period, one kind of rule.** All the rules are simple, always in the market, and on one index. The author says the lack of complex rules is "perhaps the biggest deficiency" (p. 450). He adds that he expected a few significant rules: "Clearly, I was overconfident."

**Inconsistencies in the text.**

- The text and Figure 9.3 give the best rule an uncorrected p-value of 0.0005. Table 9.1 gives 0.0015 and 0.002 for the same rule.
- Chapter 5 says each resample draws "exactly 6,800" returns, "the number of observations in the original sample". November 1980 to June 2005 has about 6,200 trading days.
- Chapter 5 calls the one-rule bootstrap "White's Reality Check". Chapter 6 uses that name for the test after a search.
- Note 2 of chapter 9 says the chance of a type I error "was lower than 0.10", with the level set at 0.05.
- The input count is 39 on p. 405 and 40 in Table 8.2. The quality spread is AAA − BAA on p. 417 and BAA − AAA in Table 8.2.
- Hsu and Kuan's study appears in the *Journal of Financial Economics* in one note and the *Journal of Financial Econometrics* in another.

**Credit.** The author tests his own field and reports a null result. He set his rules before the test, and left out rules from earlier studies to limit snooping. He admits that his reading may still have shaped them. He states that his own earlier work fails these standards. He reports both the uncorrected and the corrected results, so the reader sees the size of the bias.

## Use in this repo

**#7: the ledger must keep returns, not only counts.** Both of the book's tests after a search need the daily returns of every rule tried, on the same dates. A count of trials alone can't run them. This matches what DSR, PBO and SPA need from #7.

**#11: the book's case study is the test the repo plans.** Of 6,402 rules, 320 look "significant" and none survive correction. That is the clearest worked case for #11's test of the best strategy against the best-of-N null. The book's tests are the older forms, though. `docs/soundness.md` O6 already prefers Hansen's SPA_c and the studentized Romano–Wolf StepM, with a block bootstrap. The book adds no reason to change that, and its single-day resampling is a reason not to copy its versions.

**#11: Masters' permutation test is an extra check.** One shuffle shared by every rule keeps their correlation, and it needs no block length. Its null is that positions carry no information, which is clear for rules that go long or short. It requires detrended returns, and it destroys serial dependence, so #11 could report it beside SPA, not in place of it.

**#89: correlated rules.** The book says correlation between rules reduces the bias, and its 6,402 rules include exact inversions and close parameter neighbours. The best-of-N tests allow for this through the shared resampling. Any count of trials for DSR must allow for it too, which #89 estimates.

**#12 and #87: the benchmark.** The book's benchmark is a rule with no information on detrended data, which it calls "the lowest reasonable benchmark" (p. 448). The verdict needs that test and also one against buy-and-hold after costs (#9). A strategy that passes only the first has information but no edge.

**Nothing on paper trading.** The chapters I read don't discuss paper or forward trading, or how long to run it. RQ5 (#32) still holds that question. The book's rule for a held-out set, used once and then spent, applies to a forward test too. Once someone changes the strategy after looking at a forward period, that period is no longer out of sample.

**Nothing on sample size in months.** The book gives charts, not a rule: "there is no simple answer" (p. 307). Its simulations show the bias falling sharply between 100 and 1,000 months. `pseudo-mathematics-backtest-overfitting.md` gives the minimum backtest length as a formula, which #11 can use instead.
