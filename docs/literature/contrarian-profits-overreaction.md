# When Are Contrarian Profits Due to Stock Market Overreaction?

**Citation.** Andrew W. Lo (MIT Sloan) and A. Craig MacKinlay (Wharton), as the working paper gives them. "When are contrarian profits due to stock market overreaction?". *Review of Financial Studies* 3(2), 1990, pp. 175–205. [doi.org/10.1093/rfs/3.2.175](https://doi.org/10.1093/rfs/3.2.175). Working paper: [NBER w2977](https://www.nber.org/papers/w2977), May 1989. The journal details come from Crossref. The data are CRSP's NYSE and AMEX daily returns, which need a licence. The front page thanks the Geewax-Terker Research Fund, the National Science Foundation, a John M. Olin Fellowship at the NBER and the Q Group for support. No code is shared.

**Status.** **Planned.** #425 lists a weekly short-term reversal strategy that rests on this paper and on Lehmann (1990, `weekly-reversal-lehmann.md`). No code in the repo uses the paper yet.

**Read.** Read on 2026-11-29 from the NBER working paper of May 1989, 41 pages. Its text is an OCR scan. I extracted it and read Sections 1 to 6, the stylised examples of Section 3, and Table 3a in the source's own text. The scan garbled the equations and Table 3a's column headings. I matched the headings to the text's own figures, such as "about 67 percent" for the central quintile at lag 1. I didn't read Tables 1, 2, 3b, 3c and 4 in full, or the appendices' proofs. I didn't read the 1990 journal version, so the numbers below are the working paper's.

## Summary

**Claim.** A contrarian strategy can profit even when no stock's own returns are negatively autocorrelated. It profits from positive cross-autocorrelations too, in which one stock's return predicts another's. In weekly US stock returns, cross-effects give about half of the strategy's expected profit, so overreaction explains at most about half. The cross-effects have a lead-lag pattern: the returns of large stocks lead those of small stocks.

**Method.**

- **The strategy.** Each week, weight stock $i$ by $w_{it}(k) = -\frac{1}{N}(R_{i,t-k} - R_{m,t-k})$, its return $k$ weeks ago less the equal-weighted market's. The weights sum to 0, so it is an arbitrage portfolio. Its profit is $\pi_t(k) = \sum_i w_{it}(k) R_{it}$.
- **The decomposition.** Expected profit is $E[\pi_t(k)] = C_k + O_k - \sigma^2(\mu)$. $C_k$ depends only on the cross-autocovariances, $O_k$ only on each stock's own autocovariance, and $\sigma^2(\mu)$ is the cross-sectional variance of mean returns. Negative own autocorrelation, which is overreaction, makes $O_k$ positive. Positive cross-autocovariance makes $C_k$ positive.
- **Stylised cases.** Section 3 shows four return processes. With independent returns, profit is negative. Overreaction gives positive profit. A lead-lag process gives positive profit with no stock predictable alone. A common factor plus bid-ask bounce gives positive profit only at lag 1, and negative profit at higher lags.
- **The data.** CRSP NYSE and AMEX weekly returns, 6 July 1962 to 31 December 1987, 1,330 weeks. Table 3a uses the 551 stocks with no missing week. Tables 3b and 3c use each half of the sample, to reduce the survivorship bias. Size quintiles are sorted once, at the middle of the sample.
- **Statistics.** The z-statistics allow for heteroscedasticity and autocorrelation, as the table's note says.

**Findings, as the source reports them.** Table 3a, weekly. Profits and terms are in units of $10^{-4}$, with z-statistics in brackets.

| Setting | Number | Value |
| --- | --- | --- |
| Equal-weighted index, weekly | first-order autocorrelation | about 30% |
| 4,786 stocks, weekly | mean first-order autocorrelation | −3.4%, cross-sectional SD 8.4% |
| All 551 stocks, lag 1 | expected profit | 1.694 [20.81] |
| All 551 stocks, lag 1 | share from cross-effects, from own effects | 49.6%, 50.9% |
| Smallest quintile, lag 1 | expected profit, share from cross-effects | 4.532 [18.81], 45.2% |
| Central quintile, lag 1 | share from cross-effects | 66.5% |
| Largest quintile, lag 1 | expected profit, share from cross-effects | 0.617 [11.22], 30.5% |
| All stocks, lag 2 | expected profit | 0.542 [10.63] |
| All stocks, lag 4 | expected profit | 0.130 [2.40] |
| All stocks | mean long position, profit a week | \$151.9, \$1.69 |
| Smallest quintile | mean long position, profit a week | \$208.8, \$4.53 |
| Large stocks' return last week, with small stocks' this week | correlation | 27.6% |
| Small stocks' return last week, with large stocks' this week | correlation | 2.0% |

The ratio of expected profit to the average long position is 1.1% a week for all stocks, and 2.2% for the smallest quintile.

## Where the claims go beyond the evidence

**No costs, and the authors say so.** The paper measures expected profit only. It says that the cost of trading so often "is not considered in this paper". It adds that 0.80% a round trip may be too low for the smallest stocks, where the profit is largest. It quotes Lehmann's finding that a one-way cost of 0.40% leaves profits positive only half the time. So the profit in the table is gross, before any cost.

**Not a risk-adjusted test.** The authors write that they "do not assert or deny the existence of 'excessive' contrarian profits". The decomposition says where the expected profit comes from. It doesn't say whether the profit is a reward for risk.

**Survivorship, by design.** Table 3a uses only the 551 stocks with no missing week in 25 years. The authors call the bias "difficult to evaluate", and repeat the test on each half of the sample, which reduces it. The size quintiles are sorted once, at the middle of the sample. So for the first half, a stock's quintile uses data from after the weeks it is tested in.

**Noisy parts at longer lags.** At lags 2 to 4, $C_k$ and $O_k$ are "generally insignificant", while their sum stays significant. The authors trace this to a negative correlation between the two estimates, which they leave unexplained. The shares above 100% at lag 3, such as 677.6% for the central quintile, come from a small total.

**Nonsynchronous trading is set aside, not tested here.** Stale prices in small stocks create exactly this lead-lag pattern. The paper cites the authors' own 1989 study that the effect "cannot be completely attributed" to it, but it runs no such test itself.

**Credit.** The decomposition is exact, and the stylised cases show which return process gives which sign. The test at lags 2 to 4 rules out the common-factor and bid-ask model, which predicts negative profit there. The authors state the survivorship bias and the missing costs themselves.

## Use in this repo

**A reversal strategy is partly a bet on the lead-lag, not on overreaction (point 1).** For all stocks at lag 1, about half the expected profit comes from cross-effects. Last week's returns of large stocks predict small stocks' returns this week. So a reversal strategy for #425 profits when small stocks catch up with large ones. It also profits when a stock's own move reverses. Two things follow for the strategy unit.

- The universe's mix of sizes changes the bet. A universe of large stocks only, which is what Yahoo serves best, keeps the least profit. The largest quintile earns 0.617 against 4.532 for the smallest, in units of $10^{-4}$ a week.
- The rule in `weekly-reversal-lehmann.md` weights by deviation from the mean, as this paper's does. So the decomposition applies to it directly.

**The decomposition is a diagnostic for the harness (point 2).** For any cross-sectional strategy whose weights are linear in past returns, the harness could report $C_k$, $O_k$ and $\sigma^2(\mu)$ from the universe's returns. That tells whether the profit comes from the stocks' own reversal or from their cross-effects, before costs. It would sit beside the stress report's factor share (`stress.py`). The z-statistics need a HAC error, which `betas.regression` and `metrics.long_run_variance` already give. Adding it is a small follow-up, and it is worth one only once #425 has a cross-sectional strategy to apply it to.

**The lead-lag and the dependency graph (point 3, #187).** The graph tests pairwise lead-lag edges. Its members include SPY and QQQ, which hold large stocks, and IWM, which holds small ones. Its final build finds no usable edge between SPY or QQQ and IWM, in either direction (`papers/dependency-graph/results.jsonl`). That doesn't contradict this paper. The paper's lead-lag is among individual stocks' size portfolios in 1962–1987, with stale prices in small stocks. The graph's members are funds that trade continuously, on daily data from the 1990s. The paper's own warning about nonsynchronous trading matches the graph paper's finding that the times of sampling can create edges.

**After costs (point 4, #9, #255).** The paper gives no net result. Its ratio of profit to the long position is 1.1% a week, gross, for all stocks. The strategy rebalances every week, and the weights move with each week's returns, so the turnover is high. The Lehmann review estimates a cost of about three times the one-way cost a week, per dollar long. At a one-way cost of 0.4%, that is about 1.2% a week, which takes the whole gross profit. The smallest stocks have the largest gross profit and the largest spreads. #425's reversal strategy must report the gross and the net results side by side, with the turnover.

**Survivorship in the repo too.** Yahoo keeps no delisted stocks, the same bias that the paper's 551 continuous stocks have by design. `weekly-reversal-lehmann.md` gives the repo's correction: a delisting loss on each delisted loser, reported with and without it.
