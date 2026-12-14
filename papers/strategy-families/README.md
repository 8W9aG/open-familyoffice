# Which Mathematical Strategy Families Can an Open Strategy Registry Test? An Audit of Its Rule Grammar and of 616 Backtests

Many trading strategies in the literature rest on models: cointegrated pairs, principal-component factors, GARCH forecasts, hidden Markov regimes, machine learning and Kelly sizing. We ask which of seven such families an open strategy registry can already test, what each one lacks, and what the registry's own records say about them. We checked each family's building blocks against the registry's rule grammar, and sorted all 616 recorded strategies and 62 portfolios into the families by the operators that their rules use. Only 11 strategies (1.8%) have the verdict "paper trade", and no portfolio has it, whatever its weighting. No family that the grammar can already express does clearly better than the rest. Rules with more parameters have lower deflated Sharpe ratios (rank correlation −0.19, $p = 2.8 \times 10^{-5}$), and all 11 "paper trade" verdicts have four parameters or fewer. But the change in Sharpe ratio after the source's publication date does not depend on the count of parameters (rank correlation −0.01, 285 rules). We rank statistical arbitrage with a fitted hedge ratio first, principal-component factors second and GARCH forecasts third. Each needs one new operator and no new data. Machine learning, regime models and optimal execution come last, because the registry's own tests of them found no gain, or because their data are missing.

**Status:** Preprint. Work left: #2997 (a fitted hedge ratio and a cointegration gate), #2998 (principal-component residuals), #2999 (a GARCH forecast).

## Introduction

Published trading rules range from a moving average to a model with many fitted parts. The more complex rules promise more, but each fitted part is a chance to fit noise. Bailey et al. (2014) show that the more configurations a researcher tries, the longer the backtest must be before its best Sharpe ratio can be told apart from luck, and even that length is not enough on its own. So a registry that tests rules for others must choose which complex rules are worth the extra parameters, and it must count every trial. Earlier work on each family tests one model on one sample. It does not say which families a given testing system can express, or what that system's own record says about simple rules against complex ones.

The registry studied here holds each strategy as a rule in a small grammar of operators, with every number named as a parameter. A harness runs each rule after costs and tax, and gives it one of three verdicts: rejected, candidate, or "paper trade", the verdict that sends a rule to trading on paper before any real money. The maintainer observed that the rules looked basic, and asked which more mathematical families the registry could test, and what that would take.

This paper makes four contributions:

- An audit of seven families against the grammar. For each one, it lists the building blocks that exist, the ones that are missing, and the data that it can use or would need (Experiment 1).
- A census of every recorded strategy and portfolio by family, with its verdicts (Experiment 2).
- A measurement of how the count of a rule's parameters relates to its verdict, its deflated Sharpe ratio and its decay after publication (Experiment 3).
- A ranking of the families, with three follow-up issues, one for each new operator.

The question belongs to the project's first research question, how to evaluate strategies and portfolios ([research question 1](../../docs/research-questions.md)).

## Related work

Each family has a large literature, and the registry has reviewed some of it. For statistical arbitrage, Gatev et al. (2006) traded pairs of stocks whose normalised prices had moved closest together, and found excess returns that fell late in their sample (the registry reviewed their working paper, with data to 1997). Do and Faff (2010) extended that rule to 2009 and found a mean of 0.86% a month before 1989 and 0.24% after 2002, before costs. Avellaneda and Lee (2010) took the residual return of each stock after principal-component or sector-fund factors, and traded it as a mean-reverting process. Their preprint reports a Sharpe ratio of 1.44 after costs for the principal-component strategies over 1997 to 2007, but only 0.9 over 2003 to 2007. All three record a decay, which suggests that a test on data after their samples should expect less. McLean and Pontiff (2016) measure the same decay across 97 published predictors of stock returns, which earn 58% less after publication, and Falck et al. (2022) find that more complex signals decay more.

For volatility, Bollerslev (1986) generalised ARCH so that the current conditional variance depends on past conditional variances as well as past errors. Corsi (2009) forecast realised volatility with a simple regression on its daily, weekly and monthly means, the HAR model, which the grammar's rolling forecast can already fit. Moreira and Muir (2017) scaled factors by the inverse of their recent variance, and reported an alpha of 4.86% a year for the market before costs. For portfolio construction, López de Prado (2016) proposed hierarchical risk parity (HRP), which clusters the assets by correlation and splits weight by inverse variance with no inversion of the covariance matrix. Maillard et al. (2010) gave each asset an equal contribution to the portfolio's risk, a weighting between minimum variance and equal weights. For machine learning, Gu et al. (2020) compared 13 models on 94 stock characteristics, and found that neural networks gave the best long-short Sharpe ratio, 1.35 out of sample before costs for value weights. For stochastic control, Baker and McHale (2013) showed that the Kelly fraction should shrink when its edge is estimated, and Almgren and Chriss (2001) found trading schedules that minimise a combination of market-impact cost and price risk.

Two lines of work bear on the overfitting of complex rules. Bailey and López de Prado (2014) deflate the best Sharpe ratio for the number of trials, for the length of the sample and for returns that are not normal. Bailey et al. (2014) give the minimum length of a backtest for a given number of trials. This paper differs from all of the above in its object. It tests no new rule. It audits what one testing system can express, and it reads that system's own records for evidence on complex rules.

## Method

**The registry and its grammar.** A strategy is a rule over registered tickers, with a horizon, a status and named parameters. A rule has a `score` read for each ticker, an optional condition, a sizing and an optional scale. Each is a tree of operators, such as `price`, `ratio`, `zscore` or `rank`, and every number in it is the name of a parameter. A strategy that no operator can express, such as a model of football matches, has its own code. A portfolio combines strategies with fixed weights or with a weighting, such as HRP or shrunk minimum variance.

**The verdict.** The harness pays each rule's trades at its venue's fees and a spread, and applies the tax of a UK resident. It compares the returns with the rule's benchmark. A rule is a candidate when its deflated Sharpe ratio is at least 0.95, the harness catches a planted look-ahead oracle, and the rule holds a position for enough of the time. It is a "paper trade" when, in addition, a multiple-testing procedure rejects zero alpha against the benchmark at a family-wise error of 10%, and its mean return over the benchmark after costs and tax is positive. The procedure is the studentized StepM of Romano and Wolf (2005). The Sharpe ratio is the mean return over the bill rate, divided by its standard deviation, and here it is annualised. The deflated Sharpe ratio (DSR) is the probability that the true Sharpe ratio is above the best that the rule's trials would reach by chance (Bailey & López de Prado, 2014). The trials are every run of the rule's family, counted by the harness and never by the author.

**The split at publication.** When a rule names its source, the harness splits its returns at the source's sample end, or at its publication when no sample end is given. It reports the Sharpe ratio on each side. A fall across that date is a sign that the source's result was partly overfit, or that investors traded on its publication (McLean & Pontiff, 2016).

**The families.** We took the seven families of the issue: statistical arbitrage, factor models, volatility models, portfolio construction, machine-learning signals, state-space and regime models, and stochastic control. A rule belongs to a family when its tree uses that family's building blocks (Table 1). A rule may belong to several families, or to none.

**Table 1.** The rule features that put a recorded strategy in each family.

| Family | A rule belongs when it uses |
| --- | --- |
| Statistical arbitrage | another ticker's price in a ratio or a difference, or a band that opens and closes a position |
| Factor models | a rank or a percentile across tickers, index membership, or a top-$k$ choice among at least 10 tickers |
| Volatility models | a realised volatility or range, a volatility or variance target, or inverse-volatility weights |
| Machine-learning signals | a rolling or pooled regression forecast |
| Regime models | the market's hidden Markov condition, or its probability |
| Stochastic control | Kelly sizing, forecast-scaled sizing, or a no-trade buffer |
| Portfolio construction | a portfolio's weighting (portfolios only) |

**The data.** The census reads every recorded backtest in the repository at the commit of this paper, with no reruns. It counts 616 strategies, of which 468 are rules and 148 are code, and 62 portfolios. The records span markets from stocks and bonds to coins, sports bets and prediction markets, and horizons from an hour to a quarter. The script checks that every building block that the audit calls present exists in the grammar, and stops if one does not.

**The tests.** Experiment 3 groups the rules by their count of named parameters. It tests whether "paper trade" verdicts are rarer above four parameters, with Fisher's exact test. It measures the Spearman rank correlation of the count with the DSR, with the trials, and with the change in Sharpe ratio across the publication date. The change is used only where each side has at least 36 periods. A partial rank correlation of the count with the DSR holds the trials and the number of periods fixed: it correlates the residuals of the ranks after a linear fit on the ranks of the two controls.

## What can the grammar express in each family?

We first asked, for each family, which parts the grammar already has. Table 2 gives the answer, with the data that each family can use now and the data that it would need.

**Table 2.** Each family's building blocks in the grammar, what it lacks, and its data. *Added* is the number of free parameters that a typical rule of the family would add.

| Rank | Family | Present | Missing | Data needed | Added |
| --- | --- | --- | --- | --- | --- |
| 1 | Statistical arbitrage | another ticker's price, ratio, difference, z-score, band, rolling forecast | a hedge ratio fitted on the same bars, or by a Kalman filter, a cointegration test as a gate, and basket weights for more than two legs | none for daily pairs of funds | 3 |
| 2 | Factor models | rank, percentile, index membership, XBRL fundamentals, pooled forecast, top-$k$ | principal-component factors of the universe, and a ticker's residual after them | past index members and delisted prices, to remove survivorship bias | 3 |
| 3 | Volatility models | realised volatility, range and holding variance, rolling forecast, volatility and variance targets, inverse-volatility weights | a GARCH-family forecast, option tickers with implied volatility, and VIX futures | option chains as tickers, for the surface | 1 |
| 4 | Portfolio construction | HRP, shrunk minimum variance, inverse volatility and a shared pool, for portfolios | mean-variance weights with forecast returns, equal risk contributions, and HRP across one strategy's own tickers | none | 1 |
| 5 | Machine-learning signals | rolling and pooled linear forecasts | a non-linear model refitted walk-forward, and a fit in the hourly trading process or stored predictions | none | 8 |
| 6 | Regime models | the market's hidden Markov condition and its probability | a switching regression, states fitted on the ticker's own returns, and a chosen number of states | none | 3 |
| 7 | Stochastic control | Kelly sizing, forecast scaling, a no-trade buffer, a volatility target | a model of market impact, and orders split across the bars of a day | intraday volume and quotes | 2 |

The grammar can already express more than its rules suggest. A pair spread with a fixed hedge ratio is `ratio(price, ticker(B))`, and a band opens and closes a position on its z-score. Sizing by a scaled forecast, as Carver (2015) describes it, and a shrunk Kelly fraction exist in the sizing, and HRP and shrunk minimum variance exist for portfolios. What is missing is fitting inside a rule. No operator fits a hedge ratio on the same bars, extracts principal components, or fits a GARCH model, and the rolling forecast regresses an outcome only on inputs from at least one bar before. The data are mostly present. The two exceptions are a cross-section free of survivorship bias, since the S&P 100 universe holds only today's members and some departed ones, and option chains, which a registered free dataset holds to 2023 but no ticker reads yet.

## How have the families fared so far?

We then counted the recorded strategies in each family by verdict (Figure 1). Of the 616 strategies, 11 (1.8%) have the verdict "paper trade" and 66 are candidates. The 148 strategies in code, nearly all betting and prediction-market rules, are all rejected. The rules in no family, which mostly read a price trend or an outside series, have 3 paper trades in 294 (1.0%).

![Figure 1. The recorded strategies of each family, by verdict, appearing one family at a time.](media/census.svg)

**Figure 1.** The recorded strategies whose rules use each family's building blocks, by verdict. A rule can be in more than one family. The grey part of each bar is rejected, the blue part candidate and the orange part "paper trade". The families appear in turn, in the order of the paper's ranking.

No family stands out. Statistical arbitrage with a fixed hedge ratio has 1 paper trade in 39 rules (2.6%), the cross-sectional factor rules 3 in 40 (7.5%), and the volatility rules 5 in 103 (4.9%). With counts this small, the shares are not distinguishable from one another or from the base rate. The linear forecasts have none in 9, and the sizing rules of stochastic control 1 in 15. Only one recorded rule reads the regime model, because the registry's study of regimes tested its gates and scales on 49 strategies as experiments, and changed none of them (#1532).

The portfolios tell the same story (Figure 2). None of the 62 has the verdict "paper trade". HRP has 5 candidates in 13 portfolios, shrunk minimum variance 3 in 7, inverse volatility 4 in 18 and equal weights 4 in 23.

![Figure 2. The recorded portfolios of each weighting, by verdict.](media/portfolios.svg)

**Figure 2.** The recorded portfolios of each weighting, by verdict, with the same colours as Figure 1. HRP is hierarchical risk parity. No portfolio has the verdict "paper trade".

The registry's earlier studies add evidence that the census alone cannot give. In the study of regimes, no regime gate or regime scale beat a plain volatility target in any of 49 strategies ([regimes for strategies](../../docs/analyses/regimes-for-strategies.md)). A later paper found that the gate on the two calmest conditions sat 0.14 of Sharpe ratio below the median of random gates with the same exposure ([Regime Timing That Random Timing Beats](../regime-gates-random/README.md)). In the study of continuous sizing, five revisions sized by a scaled forecast raised the Sharpe ratio of 3 strategies, one of them by only 0.01, and lowered it in 2 ([continuous sizing](../../docs/analyses/continuous-sizing.md)). A gradient-boosted model that sized trades by the probability of a win lowered the Sharpe ratio of a commodity risk-parity rule from 0.54 to −0.30 under Kelly sizing ([meta-label sizing](../../docs/analyses/meta-label-sizing.md)). Volatility scaling of crypto took less risk but not better risk ([Scaling Bitcoin and Ether by Variance](../crypto-vol-managed-variance/README.md)).

## Do more parameters cost a rule its verdict?

A more mathematical family adds parameters, so we asked what each extra parameter has cost the registry's rules so far (Figure 3). The 468 rules have a median of 3 parameters. All 11 "paper trade" verdicts fall among the 376 rules with four or fewer, and none among the 92 with more. That split could arise by chance with so few paper trades (Fisher's exact test, $p = 0.13$).

![Figure 3. The median DSR and the median change in Sharpe ratio after the source's date, by count of parameters.](media/parameters.svg)

**Figure 3.** Left: the median DSR of the rules in each group of parameter counts, with the count of rules and of paper trades under each group. Right: the median change in annual Sharpe ratio from before the source's date to after it, for the rules with at least 36 periods on each side.

The DSR falls steadily with the count. Its median is 0.53 for rules with up to 2 parameters, 0.34 for 3 to 4, 0.24 for 5 to 6 and 0.14 for 7 or more. Over the 466 rules with a DSR, the rank correlation is −0.19 ($p = 2.8 \times 10^{-5}$). Part of the fall comes from the trials, because rules with more parameters are more often revisions in a large family (rank correlation 0.25, $p = 7.5 \times 10^{-8}$). But the partial rank correlation that holds the trials and the periods fixed is still −0.17. So the extra parameters went with weaker results on the same evidence, not only with more trials.

The decay after publication shows no such pattern. Of the 285 rules with a split at their source's date, the median Sharpe ratio fell by 0.21 for up to 2 parameters, 0.32 for 3 to 4, 0.14 for 5 to 6 and 0.24 for 7 or more. The rank correlation of the count with the change is −0.01 ($p = 0.82$). Every group lost part of its Sharpe ratio after its source, which agrees with the decay that Gatev et al. (2006) and Avellaneda and Lee (2010) report. The count of parameters did not make that loss larger.

## Discussion

The three experiments point the same way. The registry's simple rules are not simple because the grammar forbids anything else. The grammar already holds fixed-ratio spreads, cross-sectional ranks, realised-volatility targets, linear forecasts, a regime model, Kelly sizing and HRP. These have been tried, and none clearly beats a plain trend or an outside-series rule. What the grammar lacks is a fitted model inside a rule. So the question for each family is whether one new operator, with few new parameters, can be tested against a baseline that the registry already has.

We rank the families by four criteria. They are the data that the family needs, the evidence so far, the number of missing operators and the parameters that each would add. Statistical arbitrage ranks first. It needs no new data, its fitted hedge ratio replaces a fixed one in 39 recorded rules, and the gain can be measured against those rules in the same family of trials. Factor models rank second. One operator gives a principal-component residual, and the cross-sectional rules have the best share of paper trades. But a reversal rule on today's S&P 100 would profit from survivorship bias, so its verdict must wait for the delisted members of #663 or carry the warning. GARCH forecasts rank third. The operator adds few free parameters, and it can be compared directly with the realised-variance targets of 103 rules. The volatility surface and term structure belong to the same family, but they need option or futures tickers first.

Portfolio construction ranks fourth, because the registry already has HRP and shrunk minimum variance, and 62 portfolios have produced no "paper trade". Equal risk contributions, or HRP across one strategy's own tickers, would reuse code that exists. Machine learning ranks fifth. It adds the most parameters, the linear forecasts of the registry have no paper trade, and the hourly trading process does not fit models. It also needs the purge and embargo of cross-validation that the registry studied ([How long should a purge and an embargo be?](../purge-embargo/README.md)). Regime models rank sixth, because the registry's own tests already found that random timing beats them. Stochastic control ranks last. Kelly sizing and buffers exist, and optimal execution needs intraday quotes and a model of impact that the registry lacks. The registry's study of volume found that, at current wealth, most strategies' positions are small against their markets' volume, although crypto strategies reach a 10% share of volume first ([How Far Does a Backtest's Size Reach Into Its Market's Volume?](../order-book-depth/README.md)). A model of impact on volume would therefore matter mostly for crypto, and it belongs in the cost model before it belongs in an execution rule.

The fall of the DSR with parameters, with no extra decay after publication, has two readings. The first is that rules with more parameters are fitted to their own data and are weaker in all of it, so that the DSR penalises them correctly. The second is that rules with more parameters are newer and shorter, or trade costlier markets, and the parameters only mark them. The partial correlation holds the trials and the periods fixed, but it does not hold the market fixed. Falck et al. (2022) found that more complex signals decay more after publication, which the registry's rules do not show, perhaps because a count of parameters measures complexity less well than the count of operations in a signal, which they use. Either way, the records give no reason to expect that a complex family will pass more often. They give a reason to keep the new operators lean, to declare each grid in the rule's search, and to judge each new family against the simple rule that it extends.

## Limitations

- **The families are found from the rule's tree.** A rule that reaches a family's idea by other operators is missed. For example, a pair with the same price in a ratio of two funds counts as statistical arbitrage, but a hand-coded spread does not. The 148 strategies in code fall in no family.
- **The counts are small.** With 11 paper trades in 616 strategies, no difference between families is statistically distinguishable.
- **The records come from different protocols and dates.** Most were run under the current protocol, but each rule has its own span, market and costs. The census compares their verdicts as they stand.
- **The ranking is a judgement.** Table 2 records the criteria, but their weights are ours. A different reader could put factor models first, for example, if the survivorship bias of the universe were removed.
- **No figure here is an experiment on a new family.** The paper measures what exists. Whether a fitted hedge ratio, a principal-component residual or a GARCH forecast helps is the work of #2997, #2998 and #2999.

## Conclusion

The registry can already test much of each family's simpler form, and it has done so: 616 recorded strategies and 62 portfolios give 11 paper trades, with no family clearly ahead. What it cannot test is a model fitted inside a rule. Rules with more parameters have had lower deflated Sharpe ratios, although they decayed no more after publication. So the registry should add fitted models one operator at a time, with few parameters, and judge each against the simple rule it extends. The first three are a fitted hedge ratio with a cointegration gate, principal-component residuals and a GARCH forecast.

## References

- Almgren, R., & Chriss, N. (2001). *Optimal execution of portfolio transactions*. The Journal of Risk, 3(2), 5–39. [doi:10.21314/JOR.2001.041](https://doi.org/10.21314/JOR.2001.041).
- Avellaneda, M., & Lee, J.-H. (2010). *Statistical arbitrage in the US equities market*. Quantitative Finance, 10(7), 761–782. [doi:10.1080/14697680903124632](https://doi.org/10.1080/14697680903124632).
- Bailey, D. H., Borwein, J. M., López de Prado, M., & Zhu, Q. J. (2014). *Pseudo-mathematics and financial charlatanism: The effects of backtest overfitting on out-of-sample performance*. Notices of the American Mathematical Society, 61(5), 458–471. [scholarworks.wmich.edu/math_pubs/40](https://scholarworks.wmich.edu/math_pubs/40/).
- Bailey, D. H., & López de Prado, M. (2014). *The deflated Sharpe ratio: Correcting for selection bias, backtest overfitting and non-normality*. Journal of Portfolio Management, 40(5). [doi:10.3905/jpm.2014.40.5.094](https://doi.org/10.3905/jpm.2014.40.5.094).
- Baker, R. D., & McHale, I. G. (2013). *Optimal betting under parameter uncertainty: Improving the Kelly criterion*. Decision Analysis, 10(3), 189–199. [doi:10.1287/deca.2013.0271](https://doi.org/10.1287/deca.2013.0271).
- Bollerslev, T. (1986). *Generalized autoregressive conditional heteroskedasticity*. Journal of Econometrics, 31(3), 307–327. [doi:10.1016/0304-4076%2886%2990063-1](https://doi.org/10.1016/0304-4076%2886%2990063-1).
- Carver, R. (2015). *Systematic trading*. Harriman House. [qoppac.blogspot.com](https://qoppac.blogspot.com/p/systematic-trading-start-here.html).
- Corsi, F. (2009). *A simple approximate long-memory model of realized volatility*. Journal of Financial Econometrics, 7(2), 174–196. [doi:10.1093/jjfinec/nbp001](https://doi.org/10.1093/jjfinec/nbp001).
- Do, B., & Faff, R. (2010). *Does simple pairs trading still work?* Financial Analysts Journal, 66(4), 83–95. [doi:10.2469/faj.v66.n4.1](https://doi.org/10.2469/faj.v66.n4.1).
- Falck, A., Rej, A., & Thesmar, D. (2022). *When do systematic strategies decay?* Quantitative Finance, 22(11), 1955–1969. [doi:10.1080/14697688.2022.2098810](https://doi.org/10.1080/14697688.2022.2098810).
- Gatev, E., Goetzmann, W. N., & Rouwenhorst, K. G. (2006). *Pairs trading: Performance of a relative-value arbitrage rule*. Review of Financial Studies, 19(3), 797–827. [doi:10.1093/rfs/hhj020](https://doi.org/10.1093/rfs/hhj020).
- Gu, S., Kelly, B., & Xiu, D. (2020). *Empirical asset pricing via machine learning*. Review of Financial Studies, 33(5), 2223–2273. [doi:10.1093/rfs/hhaa009](https://doi.org/10.1093/rfs/hhaa009).
- López de Prado, M. (2016). *Building diversified portfolios that outperform out-of-sample*. The Journal of Portfolio Management, 42(4), 59–69. [doi:10.3905/jpm.2016.42.4.059](https://doi.org/10.3905/jpm.2016.42.4.059).
- Maillard, S., Roncalli, T., & Teïletche, J. (2010). *The properties of equally weighted risk contribution portfolios*. The Journal of Portfolio Management, 36(4), 60–70. [thierry-roncalli.com](http://www.thierry-roncalli.com/download/erc.pdf).
- McLean, R. D., & Pontiff, J. (2016). *Does academic research destroy stock return predictability?* The Journal of Finance, 71(1), 5–32. [doi:10.1111/jofi.12365](https://doi.org/10.1111/jofi.12365).
- Moreira, A., & Muir, T. (2017). *Volatility-managed portfolios*. Journal of Finance, 72(4), 1611–1644. [doi:10.1111/jofi.12513](https://doi.org/10.1111/jofi.12513).
- Romano, J. P., & Wolf, M. (2005). *Stepwise multiple testing as formalized data snooping*. Econometrica, 73(4), 1237–1282. [doi:10.1111/j.1468-0262.2005.00615.x](https://doi.org/10.1111/j.1468-0262.2005.00615.x).

## Appendices

### Appendix A: Reproduce

The census reads the recorded backtests in `backtests/` and `backtests/portfolios/`, and the registry in `registry/`. It runs no backtest and adds no trial. It has no random step, so it needs no seed.

```bash
uv run python scripts/strategy_families.py
uv run python scripts/paper_figures.py
uv run pytest tests/test_strategy_families.py tests/test_paper_figures.py
```

The results are in [`results.jsonl`](results.jsonl): one `audit` line for each family, one `census` line for each family and group, one `portfolios` line for each weighting, one `parameters` line for each group of counts and a last line with the tests. The code is in [`scripts/strategy_families.py`](../../scripts/strategy_families.py) and the figures in [`scripts/strategy_families_figures.py`](../../scripts/strategy_families_figures.py).

### Appendix B: The census

**Table 3.** The recorded strategies of each family and group, by verdict, with the median count of parameters.

| Family or group | Strategies | Rejected | Candidate | Paper trade | Median parameters |
| --- | --- | --- | --- | --- | --- |
| Statistical arbitrage | 39 | 34 | 4 | 1 | 3 |
| Factor models | 40 | 26 | 11 | 3 | 4 |
| Volatility models | 103 | 87 | 11 | 5 | 4 |
| Machine-learning signals (linear forecasts) | 9 | 6 | 3 | 0 | 10 |
| Regime models | 1 | 1 | 0 | 0 | 1 |
| Stochastic control | 15 | 12 | 2 | 1 | 8 |
| Rules in no family | 294 | 252 | 39 | 3 | 2 |
| Strategies in code | 148 | 148 | 0 | 0 | 4 |
| All | 616 | 539 | 66 | 11 | 3 |

**Table 4.** The rules by count of parameters.

| Parameters | Rules | Candidate | Paper trade | Median DSR | Rules with a split | Median change in Sharpe ratio |
| --- | --- | --- | --- | --- | --- | --- |
| 0 to 2 | 205 | 36 | 8 | 0.53 | 128 | −0.21 |
| 3 to 4 | 171 | 25 | 3 | 0.34 | 98 | −0.32 |
| 5 to 6 | 59 | 3 | 0 | 0.24 | 39 | −0.14 |
| 7 or more | 33 | 2 | 0 | 0.14 | 20 | −0.24 |

### Appendix C: Who did the work

The maintainer asked the question in #2760. Claude Opus 5.5, as an agent of the project, made the audit and the census, wrote the script and its tests, and wrote this paper and its figures.
