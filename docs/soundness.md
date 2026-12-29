# What makes a backtest and a paper trade sound

This is the checklist that the evaluator builds. Its parts are the metrics (#8), the overfitting and selection tests (#11), the splitters (#10), the trial ledger (#7) and the verdict (#12). It draws together the 47 reviews in [`literature/`](literature/). It is part of RQ1 (#5), and it specifies the harness (#87).

Every item gives what it measures, how to compute it, its error, the value that counts as a warning, and the reviews that support it. A warning value comes only from a review. Where no review gives one, the item says "none in the literature". Where the reviews disagree, the item says so, and [Where the literature disagrees](#where-the-literature-disagrees) lists them.

The checklist has six parts. The items in parts 1 to 3 hold in every market. Part 4 says what each market adds or changes, and part 5 covers costs and tax. Part 6 ranks the strategies that pass, for the pool.

## 1. Metrics to track

**M1. Sharpe ratio, with its error.**

- *Measures:* mean excess return per unit of volatility.
- *Compute:* at the strategy's own frequency. Report three errors: Lo's, which assumes normal returns, SE = √((1 + SR²/2)/T). Mertens's for non-normal returns, Var = (1 − γ₃SR + (γ₄ − 1)/4·SR²)/(n − 1). And the 2026 form, which adds the lag-1 autocorrelation ρ. γ₄ is raw kurtosis, not excess kurtosis, and `scipy.stats.kurtosis` returns excess by default.
- *Serial correlation:* report ρ̂₁ and the Ljung–Box Q with every Sharpe ratio. Use a GMM (Newey–West) error when Q shows correlation.
- *Annualise:* with η(q) = q/√(q + 2Σ(q − k)ρₖ), not √q. With ρ = 0.2, √12 overstates the annual ratio by 20%. For some hedge fund styles it overstated it by 45% to 65%.
- *Code (#2745):* `metrics.eta` takes the AR(1) closed form of η(q) (Lo's Eq. 22) at ρ̂₁ (`metrics.lag1`). Every annual Sharpe and Sortino ratio uses it. With q = 252 days, or thousands of hours, the sample ρₖ up to lag q − 1 are noise, so the code doesn't sum them. Each record keeps ρ̂₁ and the Ljung–Box p-value at 10 lags (`econometrics.serial`) of the excess over the bills. Annual volatility is still σ√q. `metrics.sharpe` still gives Lo's IID error.
- *Warning:* a Q p-value below 5% (7 of 12 hedge funds in Lo's sample). A Sharpe ratio used alone: the backtest Sharpe ratio explained 2% of the variance of the out-of-sample one in 888 strategies.
- *Reviews:* [Lo](literature/statistics-of-sharpe-ratios.md), [Bailey & López de Prado 2012](literature/sharpe-ratio-efficient-frontier.md), [López de Prado et al. 2026](literature/how-to-use-the-sharpe-ratio.md), [All That Glitters](literature/all-that-glitters.md).

**M2. Probabilistic Sharpe ratio (PSR) and minimum track record length (MinTRL).**

- *Measures:* PSR is the probability that the true Sharpe ratio exceeds a threshold SR₀. MinTRL is the number of observations needed to show that at a confidence level.
- *Compute:* PSR = Z[(SR̂ − SR₀)/σ(SR₀)]. MinTRL = V(SR₀)·(z₁₋α/(SR̂ − SR₀))². The 2026 forms take the error at SR₀, divide by T and drop the 2012 "1 +". The code uses the 2026 forms, with ρ̂₁ (`metrics.psr_from`, `metrics.min_track_record`, protocol version 9, #2745).
- *Error:* PSR is a probability. Its inputs carry the error of M1.
- *Warning:* PSR below 0.95, the level the papers use. Test value: 24 monthly returns with SR̂ 0.456, γ̂₃ −2.448, γ̂₄ 10.164 and ρ̂ 0.2 give PSR(0) 0.966 and MinTRL 19.5 months.
- *Reviews:* [2012](literature/sharpe-ratio-efficient-frontier.md), [2026](literature/how-to-use-the-sharpe-ratio.md).

**M3. Sortino ratio, at a stated target.**

- *Measures:* excess return over the target per unit of downside deviation.
- *Compute:* Y = X − MAR, Υ̂ = Ȳ/σ̂⁻, with σ̂⁻ = ((1/n)ΣYᵢ²·1{Yᵢ ≤ 0})^½. The divisor is n, all the returns, not the count below the target. Store the MAR in the registry, and compare strategies only at the same MAR.
- *Error:* De Capitani's delta-method variance, which needs four finite moments. Add autocovariances by Newey–West for dependent returns.
- *Warning:* fewer than about 400 to 800 observations, where the interval's coverage is poor at realistic ratios. With fat tails (t₃) the interval is invalid.
- *Note:* software's usual "Sortino" divides by the count below the target, which the authors call "seriously flawed". Inference for the Sortino ratio is RQ2 (#29).
- *Reviews:* [Sortino & Price](literature/sortino-price-downside-risk.md), [De Capitani](literature/sortino-omega-intervals.md).

**M4. Omega ratio, at a stated threshold.**

- *Measures:* expected gains above the threshold against expected losses below it.
- *Compute:* Ω(r) = E[(R − r)⁺]/E[(r − R)⁺]. State r with every value, or plot the curve.
- *Error:* De Capitani's interval for ω = Ω − 1, which needs two moments only. It is good from about 400 observations. Use a block bootstrap for autocorrelated returns.
- *Warning:* none in the literature. Omega is unstable with few losing periods, such as Ω(0) = 43.98 from 100 months.
- *Note:* Omega ranks strategies much as Sharpe does (Spearman 0.97). Use it for skewed payoffs or a clear break-even, such as a betting margin.
- *Reviews:* [Keating & Shadwick](literature/omega-ratio.md), [De Capitani](literature/sortino-omega-intervals.md).

**M5. Maximum drawdown, with its period and its expected value.**

- *Measures:* the worst loss from a peak.
- *Compute:* report it with the length of the record. Normalise the Calmar ratio to one year. Compare it with the expected drawdown of a Brownian motion with the same μ, σ and T: E(MDD) = 1.2533σ√T when μ = 0.
- *Error:* none in the paper. Use a block bootstrap.
- *Warning:* an observed drawdown far below its expected value suggests smoothed or stale returns. One fund showed 0.42% against 2.49% expected. The review gives no formal threshold.
- *Note:* drawdown persists from backtest to forward period better than return metrics do (R² 0.34, and 0.67 for volatility, against 0.02 for Sharpe). That is drawdown as a forecast of drawdown. A low drawdown isn't a sign of a higher Sharpe ratio later: Huang's result on it changes sign with the screen.
- *Reviews:* [Magdon-Ismail & Atiya](literature/maximum-drawdown.md), [All That Glitters](literature/all-that-glitters.md), [Huang](literature/38-performance-metrics-on-trial.md).

**M6. Down-market and up-market beta, and returns in the worst months.**

- *Measures:* exposure to crashes that a Sharpe ratio hides.
- *Compute:* regress excess returns on the benchmark's, with a kink at a stated threshold. Report returns in the months the benchmark falls most.
- *Error:* regression errors. They don't allow for a threshold chosen in sample.
- *Warning:* a down-market beta far above the up-market beta. Merger arbitrage had 0.49 against 0.02, with a Sharpe ratio of 0.57 above the market's 0.40.
- *Reviews:* [Mitchell & Pulvino](literature/merger-arbitrage-risk.md).

**M7. Against a benchmark.**

- *Measures:* whether the strategy beats a passive alternative.
- *Compute:* buy-and-hold of the strategy's own universe and 1/N, over the same window. Test the Sharpe difference with Ledoit & Wolf's studentized circular block bootstrap (`open_familyoffice/evaluation/stats/sharpe_test.py`), with its block size from their Algorithm 3.1. HAC errors are a fast first check on long series.
- *Error:* the bootstrap interval.
- *Warning:* the JKM test, which rejects a true null up to 14.5% of the time at a nominal 5%. In one paper trade, no LLM agent beat equal weights.
- *Reviews:* [Ledoit & Wolf](literature/sharpe-ratio-difference-test.md), [LiveTradeBench](literature/livetradebench.md), [Gençay](literature/llm-strategy-honest-evaluation.md).

**M8. Path risk and sizing.**

- *Measures:* whether the stake rule can ruin the strategy.
- *Compute:* report the ruin rate, the lowest point of wealth and the chance of doubling before halving, beside the final wealth. State the staking rule. Size at a stated fraction of Kelly, never above full Kelly at the strategy's own estimated edge. In `rule.sizing` (#1429), optional `leverage` lets volatility targeting scale up within venue margin caps. Optional `weights: forecast` scales positions by Carver's signal strength, and `buffer` skips small rebalances. A portfolio's `buffer` does the same on its net weights, so a small drift between its sleeves sends no order (#1640). Optional `kelly` applies Baker and McHale's shrunk fractional Kelly only for strategies that already pass the verdict.
- *Error:* the shrinkage factor k* = s*²/(s*² + ((b + 1)/b)²σ²) uses the error σ of the estimated probability.
- *Warning:* full Kelly with estimated probabilities ruined every run in one study. At twice Kelly, growth falls to the risk-free rate. Test each stake formula on hand-worked bets: one paper's "Kelly" was not Kelly.
- *Reviews:* [Kelly criterion](literature/kelly-criterion.md), [Baker & McHale](literature/kelly-parameter-uncertainty.md), [Uhrín et al.](literature/sports-betting-strategies.md), [Walsh & Joshi](literature/calibration-sports-betting.md).

**M9. Proper scores, for betting and prediction markets.**

- *Measures:* the skill of stated probabilities over every forecast, not only the bets.
- *Compute:* the Brier and log scores. Decompose the Brier score into calibration and resolution. Report the calibration slope b of logit P(y = 1) = a + b·logit(p). Compare scores on exactly the same events as the market's probabilities, and standardise within each question or market.
- *Error:* cluster by event. Event-clustered errors were about 50 times the naive ones on Kalshi. Compare with a Diebold–Mariano-type test.
- *Warning:* b ≠ 1. A hit rate, a linear score or a skill score used to pass or fail, none of which is proper. Brier scores averaged across different base rates.
- *Reviews:* [Gneiting & Raftery](literature/proper-scoring-rules.md), [Le](literature/crowd-wisdom-calibration.md), [Mellers et al.](literature/forecasting-tournament.md), [Paleka et al.](literature/llm-forecaster-pitfalls.md).

**M10. CVaR, and capital efficiency.**

- *Compute:* CVaR as the mean of the worst ⌈αn⌉ returns, with no kernel smoothing. Its error comes from the long-run variance of the exceedances over the sample VaR, about $\mathrm{LRV}(Z)/(n\alpha^2)$. `metrics.cvar_estimate` computes it, and `metrics.exceedances` gives the effective sample size.
- *Warning:* a CVaR resting on few exceedances. Its effective sample size is $n\alpha$: about 12 days for one year at 5%, and 3 at 1%. Report $n\alpha$ beside it.
- Capital efficiency (return on margin) has no review yet. RQ3 holds it, and #8 uses a bootstrap for its error.
- *Reviews:* [Chen](literature/expected-shortfall.md).

## 2. Overfitting signals

**O1. A complete trial ledger.**

- *Measures:* the true number of trials N, which every correction needs.
- *Compute:* one row for each run, through one evaluation entry point. Count parameter sets, design choices (dates, cleaning, frequency, weighting), candidate signals, sign and weight rules, window lengths and agents' reruns. A rerun of an unchanged strategy, on newer data or under a newer decision rule, tests nothing new, so it replaces its trial (#3954). Store each trial's return series on a common index.
- *Warning:* a count that the author types. Gençay: a ledger that relies on authors or agents to log their runs misses trials. A backtest without N "can't be judged".
- *Reviews:* [Gençay](literature/llm-strategy-honest-evaluation.md), [Wiecki et al.](literature/all-that-glitters.md), [Coqueret](literature/forking-paths.md), [Menkveld et al.](literature/nonstandard-errors.md), [Novy-Marx](literature/novy-marx-multiple-signals.md), [PBO](literature/probability-of-backtest-overfitting.md).

**O2. Deflated Sharpe ratio (DSR).**

- *Measures:* the probability that the selected Sharpe ratio beats the expected maximum of N trials with no skill.
- *Compute:* SR₀ = √V[{SRₙ}]·((1 − γ)Z⁻¹[1 − 1/N] + γZ⁻¹[1 − 1/(Ne)]), then a PSR against SR₀. N and V come from the ledger. Use per-period values.
- *Error:* DSR is a probability.
- *Warning:* below 0.95. Test value: SR 2.5 a year, T = 1,250, N = 100, V = 1/2, γ̂₃ = −3, γ̂₄ = 10 gives DSR 0.9004. The 2026 version gives a different value on the same inputs.
- *Code (#2745):* the 2014 threshold SR₀, then the 2026 PSR against it, with the selected trial's ρ̂₁. So the 2014 test value no longer holds. The 2026 paper's revised DSR takes its error from the trials' spread and K only. It would drop the selected trial's autocorrelation, which is what this protocol version adds.
- *Note:* DSR misses leakage. A planted look-ahead oracle passed DSR and PBO completely.
- *Reviews:* [DSR](literature/deflated-sharpe-ratio.md), [2026](literature/how-to-use-the-sharpe-ratio.md), [Gençay](literature/llm-strategy-honest-evaluation.md).

**O3. The effective number of trials.**

- *Measures:* how many independent trials a correlated family is worth.
- *Compute:* first estimate n/(1 + (n − 1)ρ̄), so 100 trials at ρ̄ = 0.05 count as about 17. Then clustering (ONC) of the trials' correlation matrix. Count the trials inside the chosen cluster too. For a composite of the best k of n signals, simulate the k-of-n critical value.
- *Warning:* N too small for a composite. The best 3 of 20 signals is worth about 1,250 single signals, so N = 20 understates the search by a factor of 60.
- *Reviews:* [Kolari & Pynnönen](literature/event-study-cross-correlation.md), [López de Prado 2019](literature/multiple-testing-clustering.md), [Novy-Marx](literature/novy-marx-multiple-signals.md). #89 holds the method.

**O4. Minimum backtest length (MinBTL).**

- *Measures:* the years needed so that the best of N trials with no skill doesn't reach the target Sharpe ratio by luck.
- *Compute:* MinBTL ≈ (E[maxₙ]/target)², with the bound 2 ln N/target².
- *Warning:* a backtest shorter than MinBTL. With 45 trials and a target of 1, that is 5 years. MinBTL is necessary but not sufficient, so DSR stays the test. Finer data don't shorten it.
- *Reviews:* [Bailey et al. 2014](literature/pseudo-mathematics-backtest-overfitting.md).

**O5. Probability of backtest overfitting (PBO).**

- *Measures:* the chance that the trial best in sample ranks below the median out of sample.
- *Compute:* CSCV on the T × N matrix of trial returns, with S = 16 blocks (12,870 splits). Also report the performance degradation, the probability of loss and stochastic dominance.
- *Error:* the paper's bound assumes independent splits, so the true error is larger. On simulated trials, one estimate had an SD of up to 0.054. Where a real edge sits, CSCV ran 13% to 82% above the true PBO.
- *Warning:* the paper's PBO > 0.05 would reject its own planted edge (13%), so the level is not calibrated. PBO and DSR correlate at −0.03, so report both.
- *Reviews:* [PBO](literature/probability-of-backtest-overfitting.md), [its appendices](literature/cscv-accuracy.md), [Arian et al.](literature/backtest-overfitting-ml-era.md).

**O6. Tests across the family of trials.**

- *Measures:* whether any strategy, or which strategies, beat the benchmark after the search.
- *Compute:* Hansen's SPA_c for "any", with a stationary bootstrap. The studentized Romano–Wolf StepM for "which", with HAC errors and a block bootstrap. Bonferroni, Holm or BHY adjusted p-values, and the Harvey–Liu haircut, for a family of reported results.
- *Warning:* White's Reality Check, whose power falls when poor models join. The basic StepM on time series, which had a family-wise error of 15% to 18% at a nominal 10%. A fixed t-statistic cutoff (see the disagreements).
- *Reviews:* [White and Hansen](literature/reality-check-and-spa.md), [Romano & Wolf](literature/stepwise-multiple-testing.md), [Harvey & Liu 2015](literature/backtesting-haircut-sharpe.md), [Harvey & Liu 2020](literature/false-and-missed-discoveries.md).

**O7. Sensitivity to parameters and to analytical choices.**

- *Measures:* whether the result sits on a plateau or on a peak, and how much the design choices move it.
- *Compute:* over the parameter grid, report the share of sets that beat the baseline. Report the mean and SD of the metric, and the best set's distance from the mean. Over the full grid of design choices, the range of the result (the hacking interval). Over analytical forks, the interquartile range of the estimates (the nonstandard error), beside 1.35 × SE.
- *Error:* none in the literature for the grid statistics. Paths are not independent.
- *Warning:* Pardo's guideline is that at least 20% of sets are profitable, with no null behind it. One-at-a-time checks understated the range by more than half (4.1 against 9.1). The nonstandard error was about twice the standard error in one study.
- *Reviews:* [Pardo](literature/pardo-evaluation-optimization.md), [Coqueret](literature/forking-paths.md), [Menkveld et al.](literature/nonstandard-errors.md).

**O8. The gap from in sample to out of sample.**

- *Measures:* how much the result decays.
- *Compute:* the ratio q = SR_OOS/SR_IS, the walk-forward efficiency, and each third of the sample's Sharpe ratio with its interval.
- *Error:* none in the literature for q or the walk-forward efficiency.
- *Warning:* expect q near 0.5. Published equity factors gave a slope of 0.57 and a median of 0.55. A filter or a revision that saw the test period makes the test in-sample again.
- *Reviews:* [Falck et al.](literature/strategy-decay.md), [McLean & Pontiff](literature/post-publication-decay.md), [Pardo](literature/pardo-evaluation-optimization.md), [Coqueret](literature/forking-paths.md).

**O9. Splitters, purges and windows.**

- *Measures:* whether the test period leaks into training.
- *Compute:* walk-forward, purged k-fold or CPCV. A CPCV with N groups and k test groups has (k/N)·C(N, k) paths. Keep each path's returns apart. Fix the window lengths before the run, or count each length as a trial.
- *Warning:* none in the literature. CPCV's lead over the other splitters is small (η² = 0.01). The purge and embargo length for each horizon is RQ4 (#31).
- *Reviews:* [Arian et al.](literature/backtest-overfitting-ml-era.md), [Pardo](literature/pardo-evaluation-optimization.md).

**O10. Leakage.**

- *Measures:* look-ahead, which no statistic catches.
- *Compute:* signals at t use data up to t and trade from t + 1. Plant a look-ahead oracle as a test. Use only data with a first-seen date. For a strategy that calls a language model, count only evidence after the model's release date.
- *Warning:* a result that a planted oracle also passes. Between 3.8% and 10% of questions leaked in two LLM forecasting benchmarks.
- *The harness's timing (#1001, #1235, #1262):* at the start t of each bar, the rule reads the bars closed by t. Its order fills at the close of the bar that starts at t. The position is held to the close of the next bar. So the fill is always one bar after the newest data. This is the same for each horizon. A rule's `clock` reads t (`registry/README.md`). The hourly tick records the same decision and fill after the bar closes for every horizon and for portfolios (`tick.act_strategy`, `tick.act_portfolio`). A prediction-market strategy's paper record replays its recorded orders through the backtest's contract replay, so its fills and settlements follow the same rules (`contract_paper.act`, #1755).
- *A dependency-graph edge (#2437):* the graph is a search, so its edges are hypotheses. A strategy that rests on an edge is judged on a holdout in time, not by counting the graph's tests as its trials. The latest build tested 759,040 edges, so that count would deflate any Sharpe ratio to nothing and hide whether the edge works. The spec names the edge in `edges`, and sets `source` with `published` at the build's date. From protocol version 8 (#2744), the verdict's DSR, StepM and excess checks read only the window after the build. The whole span stays as a report (`out_of_sample`, #1342). Only that window is evidence: the build saw every day before its date, through its fit and its held-out check. Expect decay. A build as of 2020-01-01 found usable Granger edges onto tradable tickers. Of those, 20% replicated from 2020 to 2026, at a median 30% of their size ([the paper](../papers/graph-edges-out-of-time/README.md)). A refit after the build can't find a fault in the timing of the data. Take the daily edges whose source closes later in the day than their target. They replicated 63% of the time, and 6% with the source one more day back. So they aren't usable (`open_familyoffice/research/closes.py`, #3882). The other daily edges replicated 9% of the time, against 7% for edges that were not discoveries ([the paper](../papers/graph-edges-clock/README.md)). A slower edge has the same kind of fault when its source is released after the target's period starts, as consumer prices are. No strategy could trade the whole of it, so it isn't usable either (`open_familyoffice/research/releases.py`, #4111). Nor is a daily or weekly edge onto a stale price, such as the net asset value of a fund whose bonds trade seldom. Such a price takes in the stock market's move over the next days, so many series seem to lead it (`open_familyoffice/research/stale_prices.py`, #4112).
- *Reviews:* [Gençay](literature/llm-strategy-honest-evaluation.md), [Paleka et al.](literature/llm-forecaster-pitfalls.md), [Hou et al.](literature/replicating-anomalies.md), [Levy & Merchant](literature/scaling-past-memorization.md), [Liu](literature/llm-trend-chasing.md), [Engelberg et al.](literature/lookahead-bias-mitigation.md), [Chen & Pu](literature/agentic-ai-real-time.md).

**O11. Fragility to outliers and complexity.**

- *Compute:* the Sharpe ratio without the top 0.1% of contributions, and its spread when 10% of the assets are dropped at random. The number of operations in the signal.
- *Warning:* signals with more than two operations decayed more. Sensitivity to the top 0.1% predicted decay (t = −2.99).
- *Reviews:* [Falck et al.](literature/strategy-decay.md).

**O12. The gross edge against the costs.**

- *Compute:* charge both legs of each round trip, by size and venue, before any other test.
- *Warning:* an edge within its round-trip costs. Post-earnings drift of 3% to 5% a quarter met costs of about 3% to 6%.
- *Reviews:* [Bernard & Thomas](literature/post-earnings-drift.md), [Mitchell & Pulvino](literature/merger-arbitrage-risk.md), [Hou et al.](literature/replicating-anomalies.md).

## 3. Paper trading

**P1. What forward evidence shows.**

- A paper trade shows that the strategy runs, fills and earns after costs on data it never saw. A re-simulation over later dates measures overfitting only, not costs, fills or capacity.
- Charge the backtest's cost model forward. Record buy-and-hold of the strategy's universe and 1/N from the same start date.
- The forward record starts after the decision to promote. Promoting the best of several private trials biases the record: incubated funds earned 3.50% four-factor alpha in incubation and 0.03% after.
- Score at each update, and keep the bets in time order. Forward tests over separate periods guard against one lucky period.
- A live result outside 50% to 150% of the evaluation value needs an explanation (Pardo, with no null). A live PSR against the backtest Sharpe ratio flags a break with an error.
- *Reviews:* [Wiecki et al.](literature/all-that-glitters.md), [Evans](literature/mutual-fund-incubation.md), [LiveTradeBench](literature/livetradebench.md), [Pardo](literature/pardo-evaluation-optimization.md), [2026](literature/how-to-use-the-sharpe-ratio.md), [Paleka et al.](literature/llm-forecaster-pitfalls.md).

**P2. How long to run it.** No review gives a length in months for every horizon. That is RQ5 (#32). The reviews give rules:

- **Returns:** MinTRL (M2), counted in observations. Telling an annual Sharpe ratio of 2 from 1 at 95% takes 2.7 years of daily data under normal returns. With hedge fund moments, it takes about 5 years of monthly data. A true Sharpe ratio of 0.6 needs about 11 years for t ≈ 2. Fifty days can't tell 2.6 from 0.6.
- **Bets:** count settled bets, not months. The error of the return is about 1.15/√n at odds near 2.3. So a 3% edge needs over 4,000 bets to show at two standard errors. One season of about 1,000 bets can't separate a 3% edge from zero.
- **Events:** at σ = 2%, about 60 events detect a 0.5% abnormal return half the time. Doubling σ raises the count about fourfold.
- **Close edges:** two coin games with edges of 1.0% and 1.1% need two million trials. Don't expect a forward test to separate them.
- **Floors:** Wiecki et al. used at least 6 months out of sample. Bailey et al. praise a six-month sequestration. Neither is a test.

**P3. How much decay to expect.**

- Start from about half the backtest Sharpe ratio (q ≈ 0.5). Equity predictors lost 26% after their sample and 58% after publication. Decay was larger for later and more complex signals.
- Decay can arrive late. After publication, it was largest in years 3 and 4, and near zero in the first year after the sample.
- A smaller forward return is not a failure by itself. The verdict compares the shrunk return with the hurdle.
- *Reviews:* [Falck et al.](literature/strategy-decay.md), [McLean & Pontiff](literature/post-publication-decay.md).

## 4. Each market

### Equities

- Use point-in-time fundamentals: annual data from July, quarterly items after 4 months, earnings after the announcement date. Include delisting returns. Rank on the prior period's cut-offs.
- State the method of a sort: NYSE breakpoints, value weights and a microcap floor, with the variants as trials. Microcaps are 61% of firms and 3.28% of market value, and they carry most of the published edges.
- Keep delisted firms. A universe of names that still trade is survivor-only.
- Expect the decay of P3, which the equity evidence measures.
- *Reviews:* [Hou et al.](literature/replicating-anomalies.md), [Falck et al.](literature/strategy-decay.md), [McLean & Pontiff](literature/post-publication-decay.md), [Bernard & Thomas](literature/post-earnings-drift.md).

### Bonds, FX, commodities, futures and options

- Compute a future's return from the contracts held, rolled on a stated date. Interpolate prices only for a signal, never for a return.
- Split a future's return into carry and the change in spot. A buy-and-hold benchmark of a future must roll the same way as the strategy.
- Scale by trailing volatility only. Full-sample weights are look-ahead that the oracle can't see.
- Carry strategies across bonds, FX and commodities lose together in global recessions, and currency carry has negative skew. Report the down-market beta (M6) and the crisis windows (#219).
- Charge each market's costs and each roll. #317 (bonds), #318 (FX) and #319 (commodity rolls) hold those reviews.
- Credit a currency pair with its carry. A held pair earns its base currency's short rate less its quote currency's, each day, and a short pays it (#1081). The pair is a forward: it posts no capital, so idle cash earns the bill rate on its notional. The rates are the OECD's monthly 3-month interbank rates, read as known at the time from FRED's vintages. Their first vintage is 2013-06-04. A value from before then counts from its estimated first release, the date plus the series' usual lag, as every FRED series does (#1102, #1130). This is a model of the past, not a record. The bill rate (DTB3) follows the same rule. A period with a rate not known yet earns no carry, and the "FX carry" check warns. Buy and hold of a pair sets it back to its newest equal share once in each period of the strategy's horizon (#1459). That share is new at the start and at each later listing (#1422, #4138). This keeps the pair's notional at the book's value, as a rolled forward does. Without it, the pair's share falls as the book earns the bills and the carry.
- Treat a futures position as unfunded (#1129). A future posts only margin, and most venues pay the bill rate on cash posted as margin. A future's price change is an excess return. So `harness.simulate` leaves futures out of the funded weights and out of `cash.financing`. The book's cash earns the bill rate on a future's notional. A futures book over 1× pays no margin spread, and a short future pays no stock borrow fee. Buy and hold resizes each future back to its newest equal share once per horizon period, at most once a day, as for currency pairs.
- *Reviews:* [Koijen et al.](literature/carry.md).

Futures, options and futures options became markets of their own in #133. A strategy that sells options is short volatility, as merger arbitrage is. It needs the down-market beta (M6), the PSR with its skew and kurtosis (M2), and CVaR (#207). A future's backtest states its roll, and an option's states how it picks contracts from the chain (`registry/README.md`).

### Crypto

- Keep delisted coins, or flag the dataset as survivor-only. 1,222 of 3,904 coins delisted, and 76.3% of them went to −100%. The bias was 0.93% a year with value weights and 62.19% with equal weights.
- State the delisting return. Report the cautious case of −100%.
- Record each dataset's venue and whether it is regulated. About 70% of the volume on unregulated exchanges was wash trading in 2019, against under 5% on regulated ones.
- Take prices from regulated venues or a composite. Don't take depth or slippage from an unregulated exchange's volume.
- Check stale or bad prices before trusting a reversal. Flag equal weights and small coins.
- *Reviews:* [Ammann et al.](literature/crypto-survivorship-bias.md), [Cong et al.](literature/crypto-wash-trading.md).

### Sports betting

- Report the yield per unit staked with its error, not the return on the bankroll. A 2% yield over a few hundred bets is indistinguishable from zero.
- Record the price at the time of the bet and the closing price, for closing line value (RQ6, #33). The edge in one study fell from 9.9% hours before kick-off to 3.5% at the close.
- Bet only at a price a bettor could take. In one live test, about 30% of odds moved before the bet was placed. Model each venue's stake limits.
- Test the market's calibration first, with the forecast-error regression clustered by match.
- Score the strategy's probabilities against the market's on a proper score (M9). A model behind the market can't be rescued by sizing.
- Convert odds to probabilities by stating the method: removing the margin, or a fitted weighting such as Prelec's (a ≈ 0.93).
- Treat many bets on one match as one observation. Many leagues or markets form one family of tests.
- Warning: value bets on almost every game (87.55% in one study) mean the model is miscalibrated against the market.
- *Reviews:* [Kaunitz et al.](literature/beating-the-bookies.md), [Walsh & Joshi](literature/calibration-sports-betting.md), [Angelini & De Angelis](literature/football-betting-efficiency.md), [Uhrín et al.](literature/sports-betting-strategies.md), [Snowberg & Wolfers](literature/favourite-longshot-bias.md).

### Prediction markets

- Charge the fee. On Kalshi it is 0.07·p(1 − p) per contract, rounded up per order: 6.8% of the stake at 5c on 100 contracts.
- State the fill: a taker at the best offer plus the fee, or a maker at the limit with a chance of no fill. Takers lost 31.46% and makers 11.99% after fees.
- Report the return per dollar staked, with its error, not per contract.
- Report returns and calibration by time to resolution, not pooled. The calibration slope rose from 0.99 under an hour to 1.32 over a month.
- Charge the cost of capital on money locked until resolution. One edge vanished at a 15% discount rate.
- Choose the markets before they resolve: every market open at a given time. Allow for errors in resolution, 1% to 5% for retrieved resolutions.
- Check capacity against the order book. The best offer in one example held $33.60.
- Don't read a payout as the agency's print. The contract's terms decide what it pays, and an event can settle with no print (#4436). After the US shutdown of October and November 2025, Kalshi paid two events on a substitute:
  - The BEA cancelled its advance estimate of GDP for 2025 Q3 on 24 November 2025, and Kalshi paid `KXGDP-25OCT30` that day at 3.8%. The [terms](https://assets.kalshi.com/contract_terms/GDP.pdf) then use the previous quarter's most recent estimate, and 2025 Q2 was 3.8%. The BEA's [first estimate](https://www.bea.gov/news/2025/gross-domestic-product-3rd-quarter-2025-initial-estimate-and-corporate-profits) for Q3 was 4.3%, on 23 December. So the threshold of 4.0% paid no, and the print would have paid yes.
  - The BLS [cancelled](https://www.bls.gov/bls/2025-lapse-revised-release-dates.htm) the CPI of October 2025, and Kalshi paid `KXCPI-25OCT` on 22 November (UTC) at 0.2%. The [terms](https://assets.kalshi.com/contract_terms/CPI.pdf) then turn the last 12-month change into a monthly rate. September's 3.0% gives 0.25%.
  - `KXCPI-25NOV` was paid on its release at 0.2%, but that is the change over the [two months](https://www.bls.gov/news.release/archives/cpi_12182025.htm) from September. No one-month change exists.
  - The payrolls events of September to November 2025 fit their prints. October's was paid on 16 December, with November's report.

  A backtest keeps these payouts, because a holder got that money. On 2026-12-27, all 1,135 stored payouts of Kalshi's GDP, CPI and payrolls markets were Kalshi's final ones. We found no notice from Kalshi on these events. The reasons above are our reading of the terms, in a file dated 29 September 2026.
- *Reviews:* [Bürgi et al.](literature/kalshi-makers-takers.md), [Page & Clemen](literature/prediction-market-calibration.md), [Le](literature/crowd-wisdom-calibration.md), [Paleka et al.](literature/llm-forecaster-pitfalls.md).

### Event-driven and catalyst strategies

- Measure the abnormal return against a stated normal-return model, with its CAR and θ₁. A raw return around the event mixes the market's move with the event's.
- Allow for events on shared dates. A nominal 5% test rejected 43% of the time with 100 firms and an average correlation of 0.05. Use ADJ-BMP or an event-time portfolio. The rank test is a fair alternative for short windows.
- Classify each event only by what was known before it. Classifying by the realised surprise is look-ahead.
- Build the strategy's return from a calendar-time portfolio, not event-time averages.
- Open the day after the announcement. Cap positions, charge commissions and impact, and state the interest on short proceeds, worth 2% a year in one study. State the capital the backtest assumes: a $10 million start cut the return by 3.79 points.
- Report the down-market beta (M6). Merger arbitrage is short a crash.
- Use daily data or finer. Power fell from 0.94 with daily data to 0.12 with monthly.
- *Reviews:* [MacKinlay](literature/event-studies.md), [Kolari & Pynnönen](literature/event-study-cross-correlation.md), [Mitchell & Pulvino](literature/merger-arbitrage-risk.md), [Bernard & Thomas](literature/post-earnings-drift.md).

### Execution timing

A backtest can credit a trade with a close that its decision already saw. That is same-close execution, and it overstates the returns of rules that read closing prices (#1001). The harness uses next-close execution:

- **The decision.** `harness.simulate` calls the policy at each bar's start, with only the data public by then.
- **The fill.** Each change of weight fills at that bar's close, which the decision didn't see.
- **The return.** The new weights earn from that close to the next.

So each decision acts on the last close it saw, at the first close after it. QuantCortex's contract is the same (`docs/literature/quantcortex.md`). Next-open fills would be later still, and would change every result, so they are a decision for the maintainer.

The rule rests on when each price became public (`records.known_times`). A line is public at the earlier of its `seen_at` and its time plus the dataset's back-fill delay, unless it carries `KNOWN`:

- A late bar takes no delay, so it is public at its `seen_at` (#4181). It is a bar that a later pull adds between bars that the series held before that pull, because the source had left it out. With the delay, a rerun pinned before that pull read a bar that its record never had. A bar before the first one held extends the history, so it keeps the delay. So does a bar of a dataset with a delay of 0, whose time is when the source published it. On 2026-12-26, 125 bars in 30 series were late, and all but four by less than two days. No record of a sample of eight strategies changed.
- Yahoo's and Coinbase's daily bars take a day, and their hourly bars an hour (`fetchers.BACKFILL`, `fetchers.HOURLY_BACKFILL`, #1229). Spin-co prices take a day.
- The Volume of a Yahoo continuous future (`=F`) comes later than its bar (#3290). The tick pulls after New York's 18:00 reopening. So the newest bar often has about the first hour of the next session's Volume at first. A session later it has the Volume of the bar before: 226 of 245 bars from 20 November to 18 December 2026 did. With two later weekday bars, 265 of 267 had their own Volume. A stock's first Volume is close to its final one, with a median of 99.9%. No strategy reads Yahoo's Volume, and `tests/test_volume_guard.py` fails when one starts to. The harness reads it for the fill cap, the price impact and the capacity. It takes the values known at the run's end, so only the last two sessions of a run can have a wrong one.
- A Yahoo continuous future's daily bar counts only once a later weekday bar exists (#3741). Its first Close is the next session's price at the pull, or another contract's price. Over 267 bars from 24 November 2026, 11 first Closes were the last known one. Once a later weekday bar existed, 262 were. So each read leaves out what was seen of the bar before then (`storage/settled_bars.py`). The settled value counts as public a day after the bar's start, because the exchange publishes its settlement that evening. Paper trading records a futures decision one session later, at the same bar. A unit that mixes futures with other tickers waits for its futures' bars.
- Kalshi, Polymarket, football-data and Norgate have no delay. Their lines count from `seen_at`, which comes after the bar starts.
- No price fetcher stamps `KNOWN`.
- A ticker that isn't tradable, such as the FOMC calendar on `macro-calendar`, may be public at its own time, since the harness never fills at it.

`tests/test_execution_timing.py` fails if the dataset of a tradable ticker's closes has a delay of 0, or if a policy ever sees the close it fills at.

## 5. Costs and tax

The cost models and the tax regimes are code, so that every evaluation charges and taxes the same way (#9).

- **Costs.** `open_familyoffice/costs/costs.py` has one model per venue: IBKR US stocks, Kalshi, Polymarket, Polymarket US, Betfair Exchange, Coinbase Advanced and a bookmaker. Each names its source and the date read.
  - The spread comes from the data's bid and ask, never from the model. A maker fill pays the fee only.
  - `round_trip` charges both legs (O12), and `carry` charges margin, a borrow or cash locked until a market resolves.
- **Depth.** No dataset holds an order book. So each fill is cut to 10% of its bar's volume (`fills.capped`, #383). From protocol version 15, each fill also pays the square-root law's price impact (#699, #3492), as *Price impact* below says. The rest of a cut fill trades at the next bar (#1069, #1414). The paper [How Far Does a Backtest's Size Reach Into Its Market's Volume?](../papers/order-book-depth/README.md) counts where the cap binds, by market (#2436).
  - A bar of volume 0 has two meanings. The harness tells them apart by the ticker's first volume above 0 (#2646). From that bar on, the ticker reports volume, so a bar of 0 means that nothing traded in it. A fill there trades nothing, pays nothing, and waits for the next bar. It counts as a fill that the cap cut.
  - A cut fill leaves the run at other weights than its rule wants. The record has the warning "cut fills" when the cap cuts a ticker's fills in more than 1% of the periods (#4191). It gives the count for each such ticker. It doesn't change the verdict.
  - A purchase uses only the cash that the bar has (`fills.afford`, #4243). When the cap cuts a sale, or a maker sale does not fill, its position stays in the run. So each purchase of the bar is cut by one factor, and the gross exposure keeps to the strategy's `leverage`. The rest waits for the sales that the cap holds back. A book that drifted above its cap between two actions is not sold (#1089).
  - Before that bar, or in a ticker with no volume above 0, such as a spot currency pair, the source reports no volume. The same is true of each bar of 0 in a provider's continuous future (`futures.reported`, #4191). Yahoo gives some futures a 0 for years in which they traded. `SI` has 745 such daily bars, and 739 of them have a new close. A fill there trades in full, with no cap, and counts in the "fills with no volume" stress.
  - A portfolio of price strategies is one run of the harness (`portfolios.py`). It sums its strategies' weighted targets in each ticker, then trades the net change. So the cap and the costs apply once, to the portfolio's net order in each ticker.
  - A portfolio that mixes kinds runs each price strategy alone, at the full capital (`price_sleeves.py`). Each run's fills are cut at 10% of a bar, so the weighted sum of the runs in one ticker stays within the cap. Their trades don't net, so the costs can be a little higher than the net order's. A shared pool of sleeves (`pooling/sleeve_pool.py`, #3482) scales each run by its share of the capital. That share is at most 1, so the cap still holds. Each run's costs scale with it.
- **Price impact.** From version 15 (#3492), each fill pays impact = Y × σ × √(Q / V) as a share of its price (`fees/impact.py`, #699). Y is 0.5. Tóth et al. find Y "of order unity" ([the handbook](literature/price-impact-handbook.md), #497), and Webster's magnitudes fit 0.5 to 1 (#498). This is one trial of Y: no other value is run (#7).
  - Q is the day's whole order in the ticker. Each fill adds to it, and pays the cost of the order after it less the cost before it. So an order split over a day's bars pays what one fill pays. V is the mean daily volume, and σ the standard deviation of the daily returns, over the 20 days before the fill's day. The model reads no bar of the fill's day.
  - The capital that sizes Q is the harness's $100,000. A larger book pays more, as √Q.
  - The two fills of a futures roll pay it, against the continuous contract's volume. A mixed portfolio's move of money in or out of a price sleeve pays it too, after the sleeve's own fills on that day.
  - A ticker with no volume or fewer than 3 closes before the day pays none. The "fills with no impact" stress counts those fills. A spot currency pair is one.
  - Each day is charged alone. The model has no memory of the days before. So it undercharges a strategy that trades the same way for several days in a row. Bucci et al. (2018) find that impact decays over about 50 days (#498).
- **Tax.** `open_familyoffice/costs/tax.py` has a regime for each of the UK, the US, Australia, New Zealand and the UAE, for an individual resident. `open_familyoffice/costs/matching.py` matches sells with buys under each regime's rules.
  - It applies the US wash-sale rule, the UK's same-day and 30-day matching, the US long-term rate and Australia's 50% discount.
  - It applies each regime's loss offsets and carry-forward, and its treatment of bets.
  - No government has guidance on prediction-market contracts. Each regime takes the reading that charges tax, and the result says so.
- **Checked or extract.** Some official pages refuse automated reading. A model or a regime marked `extract` rests on search extracts of them. Check it in a browser before a verdict rests on it.

## 6. Scoring strategies for the pool

The verdict is a gate: rejected, candidate or paper trade. It doesn't rank the strategies that pass. This part ranks them, so that the best can join the pool (#591). The pool is the portfolio of strategies that trade together (`portfolios.py`, #299). The score depends on the pool, so each score names its pool and its date.

**S1. Score every strategy, and keep the verdict's label (#598).**

- The maintainer decided on 2026-11-28 that the score covers every strategy, whatever its verdict label. A rejected strategy is scored, can join the pool, and is published with its label.
- The verdict stays as it is. It labels each evaluation rejected, candidate or paper trade. `PROTOCOL_VERSION` stayed at 2 for this. It moved to 3 for flat runs (#882), 4 for empty runs (#861) and 5 for named benchmarks (#961). It moved to 6 for statistics over the bills (#1562) and 7 for the harder of buy-and-hold and the horizon-reset benchmark (#1903). It moved to 8 for the window after the graph build (#2744), and 9 for the PSR and DSR with autocorrelation (#2745). It moved to 10 for futures without roll gaps (#2836), and 11 for the excess check on the Sharpe ratio (#2948). It moved to 12 for bets in place of exposure in a discrete event run (#3123). It moved to 13 for a cap on the maximum drawdown of a paper trade (#3118). It moved to 14 for a tested monthly Sharpe gap in the excess check (#3583), and 15 for price impact on each fill (#3492). Version 16 caps a result-selected portfolio at "candidate" until returns after the choice pass on their own (#4253). Version 17 drops off-contract hourly futures bars and aligns hourly rolls to the daily series (#4350). Version 18 moves a future's daily roll to the near session that has the jump (#4029).
- A passive strategy buys and holds, so it has no edge to test. Its label is `reference` (#3933). It writes no trial to the ledger, and no DSR counts it. The label changes no other strategy's verdict, so `PROTOCOL_VERSION` stayed as it was.
- Any part that should also become a gate in the verdict, such as a cap on beta, is a decision for the maintainer (below).

**S2. The score: the pool's achievable return (#596).**

- *Measures:* how much a strategy raises the return that the pool can earn at a set risk and a set leverage. It covers the risk-return metric, the correlation with the pool and the use of capital in one number.
- *Compute:*
  - Fix two numbers before any run: the pool's risk target $\sigma^*$ and its cap on leverage $L$.
  - Weight the pool's strategies by inverse volatility, on a trailing window, as `harness.inverse_volatility` does.
  - Scale the pool by $k = \min(\sigma^*/\sigma_P,\ L/\hat c_P)$. Here $\sigma_P$ is the pool's volatility and $\hat c_P$ is its peak capital use (S5).
  - The achievable return is $A(P) = k\,\mu_P$, with $\mu_P$ the pool's mean return over the bill rate. The strategy's score is $\Delta_s = A(P \cup \{s\}) - A(P)$.
- *Why one number:* a weighted sum of four parts needs weights, and each set of weights is a trial (#7). This score has no weights, only $\sigma^*$ and $L$, which are set in advance.
- *How to read it:*
  - When risk binds, $A = \sigma^* \cdot SR_P$. A small weight of $s$ then raises the pool's Sharpe ratio only if $SR_s > \rho_{s,P}\,SR_P$, where $\rho_{s,P}$ is the correlation with the pool. That condition is our own derivation, from the derivative of $SR_P$ in the weight. So a strategy with a modest Sharpe ratio and a low correlation can rank above a better one that the pool already resembles. At inverse-volatility weights the weight isn't small, so the bar is higher. Two uncorrelated strategies with the same volatility take equal weights, and the pool's Sharpe ratio becomes $(SR_P + SR_s)/\sqrt{2}$. The newcomer then raises it only if $SR_s > (\sqrt{2} - 1)\,SR_P$, about $0.41\,SR_P$.
  - When capital binds, $A = L\,\mu_P/\hat c_P$. A strategy whose capital use peaks with the pool's then scores less.
- *Why inverse volatility:* it uses no estimate of mean returns. Out of sample, the error in estimated inputs costs more than optimised weights gain.
- *Warning:* $\Delta_s \le 0$, or a 5% bootstrap quantile at or below 0 (S6).
- *Code:* `open_familyoffice/evaluation/pool_score.py`, with $\sigma^*$ and $L$ as required arguments until the maintainer sets them.
- *Reviews:* [DeMiguel et al.](literature/optimal-versus-naive-diversification.md). No review gives the achievable return as a score. It is this checklist's own.

**S3. Beta, and beta in falling markets (#593).**

- *Measures:* how much of the strategy's return is the market's.
- *Compute:*
  - The beta against the strategy's own benchmark: the $\hat\beta$ that the verdict's alphas already estimate (`verdict.alphas`).
  - The beta against one market for every strategy: the French market factor, `ff3.Mkt-RF` (#330). It makes the strategies' betas comparable.
  - The down-market and up-market betas of M6, against the market factor, with the kink at an excess return of 0. A strategy can have a beta near 0 overall and still fall with the market in a crash.
- *Error:* a HAC error with the checklist's lags (M1).
- *Code:* `open_familyoffice/evaluation/betas.py` reports each beta with every evaluation and in the tearsheet. The down and up betas need 2 periods or more on each side of 0.
- *In the selection:* a band on the pool's beta and downside beta, not a term in the score. A strategy may join only if the pool stays inside the band. The band's width is a decision for the maintainer. Until then, the betas are reported, not used.
- *Warning:* a down-market beta far above the up-market beta, as M6 gives. The band itself has no value in the literature.
- *Reviews:* [Mitchell & Pulvino](literature/merger-arbitrage-risk.md).

**S4. Correlation with the pool in a crash (#594).**

- *Measures:* whether the strategy falls when the pool falls. The score uses the covariance over all periods. So a strategy that is uncorrelated on average can score well, and still fall with the pool in crashes.
- *Compute:*
  - The correlation with the pool on the pool's worst 5% of periods.
  - The correlation in each market condition (`stress.by_condition`).
  - The change in the pool's CVaR at 5% (M10) when the strategy joins.
- *Error:* the block bootstrap (S6).
- *In the selection:* reported beside the score. It breaks ties (S6).
- *Code:* `crash.report` gives the three, and the correlation over all periods. It takes the labels from `stress.condition_labels`. Each error comes from a paired stationary bootstrap.
- *Warning:* none in the literature.

**S5. Capital use, and its overlap with the pool's (#595).**

- *Measures:* how much capital the strategy needs, and whether it needs it when the pool does.
- *Compute:*
  - Capital use: each period's gross exposure $g_t = \sum_i |w_{i,t}|$, from the weights that the run held (`Run.held`). The harness records no margin, so gross exposure stands in for it.
  - The pool's capital use is its strategies' weighted sum, and $\hat c_P$ is its peak.
  - The overlap: $O_s = (\hat c_{P \cup \{s\}} - \hat c_P) / (w_s\,\hat g_s)$, with $\hat g_s$ the strategy's own peak. $O_s = 0$ means that its capital is used only when the pool's isn't. $O_s = 1$ means that the two peak together. Both peaks take the other strategies at the same weights, those of the pool with $s$ in it, so $O_s$ is between 0 and 1.
  - The return on capital, `metrics.capital_efficiency`, with gross exposure as the margin.
- *Error:* the block bootstrap (S6). #30 asks for a better inference on capital efficiency.
- *Code:* `open_familyoffice/costs/capital.py`. A portfolio's evaluation reports its peak, and each holding's overlap and return on capital.
- *Warning:* none in the literature.

**S6. Errors, ties and the order of selection (#596).**

- *The bootstrap:* draw the periods with the stationary block bootstrap (`bootstrap.stationary`), with the same periods for every strategy and the pool. That keeps their correlations. Recompute every part on each draw.
- *Ties:* rank $s$ above $s'$ only if $\Delta_s > \Delta_{s'}$ in at least 95% of draws. Otherwise they tie. Between tied strategies, take the lower crash correlation (S4), then the lower downside beta (S3).
- *Greedy selection:* add the best strategy, recompute the weights and the scores, and repeat. Stop when no score's 5% quantile is above 0. A choice of the whole pool at once tries every subset, which is a much larger search. A greedy pool depends on the pool it starts from, so the record names that pool.
- *The ledger:* each strategy scored at each step is a trial of the pool, in its own family. The pool's own verdict counts them.
- *Point-in-time:* each part uses only the out-of-sample returns that the verdict used, from the periods before the scoring date (`splits.py`).
- *Code:* `pool_score.select` and `pool_score.record`. A draw in which a member has no spread is left out of that candidate's draws.

**S7. The climb, and how it is kept off the backtest (#598).**

- *What is climbed:* the pool score (S2), by the greedy selection of S6, over every registered strategy with code (`open_familyoffice/climb.py`, the `climb` command).
- *When a step counts:* only when the step's score has its 5% bootstrap quantile above 0, as S6 says. Any rise at all would accept noise.
- *What is recorded:* every candidate at every step, with its label, its score, the score's error and its quantile. That includes the candidates that would lower the score. Each one is a trial of the pool in the ledger (`pool-<name>`), and the site shows each one.
- *The search is the risk.* Climbing on a backtest is the overfitting that parts 1 to 3 guard against. Two things keep the climb honest:
  - The climbed pool's own evaluation counts every trial of its climb. So its DSR is deflated by the whole search, as a strategy's is by its own trials.
  - The climbed pool is then paper traded. That forward record is on periods that the climb never saw, and it is the held-out test (P1).
- *A rejected strategy may join:* its label is shown, and it takes no penalty in the score. A penalty, such as one for a DSR under 0.95, would be a weight that someone chooses, and so one more trial. The pool's deflation and its paper trade carry that check instead.
- *The climb over every kind (#3483):* `open-familyoffice climb-pool` reads each strategy back from its record (`backtests/<id>.json`), which keeps each period's exposure. So betting and contract strategies are candidates beside price strategies, with no new simulation.
  - A family's control isn't a candidate. It trades by its family's rule with a random choice, so a pool that holds it would hold luck. Its id ends in `-hashed` or `-random`.
  - Each strategy is first sized to the risk target, by its own volatility. This sizing reads no mean return.
  - The members then share one budget of capital, the cap on capital use (`pooling/sleeve_pool.py`, #3482). A strategy holds capital only while it is in the market.
  - The score is the achievable return of S2 on that pool. The maintainer set the risk target at 10% a year, and asked for one climb at each cap up to 10 (2026-12-18).
  - Each candidate at each step of each climb is a trial of the pool, `pool-<name>-x<cap>`.
  - *Regimes (#3484):* `registry/regimes.yaml` fixes four regimes before any climb: high or usual VIX, and a rising or falling 10-year yield. Each strategy is also a candidate gated by each regime, as `<id>@<regime>`. Outside its regime, a gated strategy asks for no capital, so the pool gives that capital to the others.
  - A gated strategy keeps its own size. A label reads only the values known by 00:00 UTC on the day that the period starts. The climb holds at most one variant of each strategy, and each variant is a trial.
- *What the floor lets in (#4823):* the 5% quantile tests one candidate, and the climb tries hundreds. With a null twin of each strategy among the candidates, 20% to 39% of the climbed members are null, and about half without the floor ([`null-twins.md`](analyses/null-twins.md)). So a member is a candidate for the paper trade, and not a finding.
- *What goes live:* the climbed pool's members, as a live portfolio that is paper traded, each with its label shown. A person still sets `status: live` in the registry (`registry/README.md`), so the lifecycle rules don't change. A live strategy that no live portfolio holds follows its verdict (`registry/README.md`, *Status and verdict*, #3942).
- *Ties:* a tie goes to the lower crash correlation with the pool at that step (#609). Next comes the lower down beta on the market factor, and then the id. The crash correlation changes as the pool grows, so it is found again at each step. The pool's return for it is the mean of its members' returns over the bill rate. The score's own weights change with each candidate, so they give no one pool to compare against. A value that can't be found, as at an empty pool's first step, ranks last.

## Where the literature disagrees

- **Formula versions.** PSR, MinTRL and DSR each have a 2012 or 2014 version and a 2026 version. On the same inputs, DSR is 0.45 under one and 0.410 under the other. #8 must choose one and record it.
- **A fixed t-statistic cutoff.** Harvey, Liu & Zhu give t = 3, and Menkveld et al. agree. Harvey & Liu (2020) find that neither 2.0 nor 3.0 was right for either data set. Falck et al. find that t < 3 doesn't predict decay.
- **The PBO level.** The paper's 0.05 against its own planted edge at 13%. One strategy passed PBO at 0.01 and failed out of sample.
- **Which splitter.** Arian et al.'s abstract favours CPCV, and their own effect size is small.
- **Frequency.** Finer data shorten MinTRL while returns stay independent. They don't shorten MinBTL.
- **Where decay is larger.** McLean & Pontiff find more decay in cheap, liquid stocks. Falck et al. find less in the largest stocks.
- **The effective N.** Correlated trials make the raw count too large. Composites of the best k signals make it too small.
- **The length of a paper trade.** Months (Wiecki et al., Bailey et al.) against counts of observations, bets or events (MinTRL, Kaunitz et al., MacKinlay).
- **Event tests.** Kolari & Pynnönen favour ADJ-BMP, and their own results show the rank test is stronger for short windows.
- **Odds to probabilities.** Removing the margin, or a fitted weighting.
- **What "out of sample" means.** Wiecki et al.'s out-of-sample period is simulated, and LiveTradeBench's live test charges no costs.

## Decisions for the maintainer

The maintainer set the verdict's rule on 2026-11-28 (#12), and moved it to version 2 the same day (#324). Version 3, on 2026-11-30, rejects a run whose returns never vary, which version 2 couldn't judge (#882). Version 4, the same day, rejects a run whose mean gross exposure is under 1% (#861). Version 5, on 2026-12-01, lets each strategy name `cash` or a tradable ticker as its benchmark (#961). It also reports excess over the market's main competitor as a non-gating warning. Version 6, on 2026-12-03, takes the PSR, the DSR, PBO and the trials' Sharpe variance over each trial's excess over the bill rate (#1562). Version 5 took them over the raw returns. A run that sat in bills most of the time had passed the DSR on the bill rate alone. StepM with a ticker benchmark regresses the trial's excess over the bills on the benchmark's. Version 7, on 2026-12-04, runs two benchmarks (#1903). One is buy-and-hold, and the other resets the same starting weights at the strategy's horizon. The verdict reads the one with the higher compounded return. Buy-and-hold leaves dividends in cash, so a fully invested strategy on a dividend payer beat it with no signal. Version 8, on 2026-12-11, judges a strategy that names dependency-graph edges on the periods after the graph's build only (#2744). The build saw every day before its date, so a verdict over the whole span counted years that the graph's search chose. Version 8 changes the rule only for those strategies, so the other strategies' records stay current. Version 9, on 2026-12-12, takes the PSR and the DSR in the 2026 form, with the judged returns' lag-1 autocorrelation (#2745). Stale prices, as in VWEHX, give positive autocorrelation, which made the 2012 error too small, so such a fund passed the DSR too easily. The DSR's threshold is still the 2014 expected maximum. Version 10, on 2026-12-13, back-adjusts a provider's continuous futures at each roll, for a unit that trades or reads a future (#2836). Version 11, on 2026-12-14, makes the excess check read the Sharpe ratio, not the mean return (#2948). The check passes when the trial's Sharpe ratio over the bills, after costs and tax, beats each benchmark's. A mean excess passed a levered rule whose unlevered twin, with the same Sharpe ratio, failed. Version 12, on 2026-12-15, judges a discrete event run on its bets, not on its mean gross exposure (#3123). Version 13, on 2026-12-16, keeps a unit whose maximum drawdown is over 50% from a paper trade (#3118). Version 14, on 2026-12-20, tests the excess check's Sharpe gap (#3583). The gap is taken on returns compounded by calendar month, and a one-sided test must find it above 0 at 10%. Up to version 13, any gap per period above 0 passed. One unit passed by 1.6% of its own Sharpe ratio, a gap that a bootstrap put at −0.02 [−0.33, +0.28] a month. Version 15, on 2026-12-20, charges each fill the square-root law's price impact, with Y = 0.5 (#3492, §5). Version 16, on 2026-12-25, caps any portfolio with `chosen_by_results` at `"candidate"` (#4253). It stays capped until its periods after that date pass the paper-trade checks on their own. Version 16 changes the rule only for those portfolios (`CHOSEN_ONLY`), so every other unit's record stays current. Version 17, on 2026-12-26, drops Yahoo's off-contract hourly futures bars and aligns hourly rolls to the daily series (#4350). It drops bars more than 3% outside the session's daily `[Low, High]`, or 5% on flat daily bars. Version 17 changes the rule only for hourly strategies that trade or read a future (`HOURLY_FUTURES_ONLY`), so every other unit's record stays current. Version 18, on 2026-12-27, moves a future's daily roll to the near session that has the jump between two contracts (#4029, below). Version 18 changes the prices only for a strategy on daily bars of such a future (`MOVING_ONLY`). It is `PROTOCOL_VERSION` 18 in `open_familyoffice/evaluation/verdict.py`.

From 2026-12-19, each strategy in a price portfolio decides at its own horizon (#3552). Before, the portfolio asked every strategy for new targets each time it acted, which is at its finest strategy's horizon. So a monthly strategy beside an hourly one decided each hour. Now the portfolio keeps a strategy's last target weights until the strategy's own horizon is due, as the live tick does. The verdict's rule did not change, so `PROTOCOL_VERSION` stays 13. The returns changed only for price portfolios whose strategies have more than one horizon, and those records were rerun.

From 2026-12-20, a strategy's book in a price portfolio drifts with its tickers' prices between its own decisions (#2068). Its weights drift in the same way when it runs alone. Before, the portfolio rebalanced the book to the strategy's last targets each time the portfolio acted, in the backtest and in the paper trade. So a monthly strategy in a daily portfolio traded each day. The verdict's rule did not change, and the mixed-horizon records were rerun.

From 2026-12-23, a pool that holds price strategies beside bets or contracts is judged after tax (#3970). Before, its check "excess after costs and tax" took no tax off, although its name said so. `pooling/sleeve_tax.py` scales each sleeve's trades, dividends and payoffs to the money that the pool had in it. It taxes them in one return, as one person pays. A change in a sleeve's share is a purchase or a sale. A bet pays no tax in the UK. A sleeve that held a short position stays before tax, and the record's `tax` check names it. The verdict's rule did not change, so `PROTOCOL_VERSION` is still 15. The eleven mixed records were rerun, and no verdict changed.

From 2026-12-24, the tax reads the units that a run holds, and each roll's costs (#4000). A weight stands for fewer units after each cost, but the harness kept the count from before it. So the tax counted gains that the run did not make. An exit also paid a fee on units that the run did not hold. Now `fees/ledger.py` adds a trade with no fee for the units that each cost took. It also adds each roll's sale and purchase, with their costs. The trades' profit is then the profit that prices made in the returns. The old and the new contract of a roll stayed one asset until #4033, below. The verdict's rule did not change, so `PROTOCOL_VERSION` is still 15. The futures strategies and the portfolios that hold them were rerun, and no verdict changed.

Later on 2026-12-24, each delivery contract of a future became its own asset for the tax (#4033). [TCGA 1992 s143(5)](https://www.legislation.gov.uk/ukpga/1992/12/section/143) treats the closing out of a futures contract as a disposal. The asset is "his outstanding obligations under the first-mentioned contract". HMRC's [CG56079](https://www.gov.uk/hmrc-internal-manuals/capital-gains-manual/cg56079) taxes the whole profit on that day. The contract for a later month isn't reciprocal to the one sold, so its purchase isn't matched with that sale. No page of HMRC's names a roll, so this is a reading of the rule. Now a roll realises the gain made since the last roll. Before, the UK's same-day rule left only the roll's costs, and the gain waited for the exit. That deferred the tax of a strategy that holds a future through its rolls, and of a buy-and-hold benchmark of futures. So the correction can move the "excess after costs and tax" check either way. The verdict's rule did not change, so `PROTOCOL_VERSION` is still 15. The futures strategies and the portfolios that hold them were rerun, and no verdict changed. One strategy, `platinum-cheap-against-gold`, now passes that check. It stays "candidate" because of its drawdown.

From 2026-12-25, a purchase spends only the cash that the bar has (#4243). Before, the volume cap could cut a sale while the purchase beside it filled in full. So a run without leverage could hold up to twice its equity, and its costs and bill return were wrong. Now the harness cuts each purchase of the bar by one factor, and the rest waits for the sale. The verdict's rule did not change, so `PROTOCOL_VERSION` is still 15. The records that the correction can move were rerun, and no verdict changed. A record kept its first run where each excess was below 1% of the equity. The reruns also bring the units of #4000 into the records of stocks, ETFs and coins, which #4000 did not rerun.

From 2026-12-27, a future's daily roll can move to a near session (#4029). Each future states its roll day by a count of bars. When a weekday has no bar, that count can miss the day on which Yahoo changed contract. The harness then took out a normal night's move, and the gap between two contracts stayed in the returns. Seven such gaps in `HE` added 0.445 to its log return over 26 years. Now the roll moves to the largest jump within 2 sessions, under three conditions. The jump is above 5%. It is more than 5 times the gap at the stated bar. And it lasts to the close, because one open of `ZB` was false. The maintainer chose this rule, and its limits were set before any rerun. It moves 27 rolls in seven futures: `HE`, `NG`, `PL`, `KC`, `HG`, `CT` and `ZW`. A move can take out a real night's move, because only single contracts can prove a roll. `CL` states `moves: false`, because its two such jumps are real moves of one contract. Hourly series keep their stated rolls, because their bars change between two contracts near a roll (#4350).

- **The error rate:** family-wise, with the studentized StepM at 10%.
- **Candidate:** DSR ≥ 0.95, and the harness caught its planted look-ahead oracle.
- **A position:** the run's mean gross exposure, Σ|w|, is at least 1% (#861). Idle cash earns the bill rate. So a run that held nothing has a steady return, and the DSR passed it as skill. A strategy that is rarely in the market, such as `pre-fomc-drift`, still has some of that lift, because the DSR and StepM read total returns. From version 12 (#3123), a discrete event run passes this check when it placed at least one bet or filled at least one contract order (`MIN_BETS`). That run is a sports-betting strategy, a prediction-market strategy, or a portfolio of only such sleeves. A bet holds a small share of the bankroll for a short time. So `football-flb-calibration-portugal` placed 1,530 bets at a 1% stake, but its mean gross exposure was 0.56%. The DSR, StepM and the excess check read its excess over the bills from version 6, so the bill rate gives it no lift. A strategy on continuous markets keeps the 1% limit, also when it trades on calendar events, such as `pre-fomc-drift`.
- **Pool candidates (#1535):** on 2026-12-03, the maintainer kept `MIN_EXPOSURE` for the standalone verdict (`PROTOCOL_VERSION` stays 6). On 2026-12-15, the maintainer exempted discrete event runs from it (#3123, version 12). A separate `pool candidate` verdict judges low-exposure runs for the shared pool (#1427). It checks the look-ahead oracle and an exposure-matched null (`p <= 0.05`). It also requires a positive in-market excess return over bills and an in-market PSR of at least 0.95. When gross exposure is constant, the null shifts per-ticker weights instead, or returns none when weights are absent or constant (#4158). From 2026-12-25, the null needs at least 1,000 distinct placements of the active blocks, as many as its draws (`MIN_PLACEMENTS`, #4251). A run with fewer periods than that needs one for each period. Below that, it shifts the gross exposure circularly, or the weights when that exposure is constant while in the market. A unit with one idle period had two placements, so its percentile was close to 0, 0.5 or 1 whatever its timing. From 2026-12-26, the null also shifts the weights of a unit whose gross exposure is almost constant (#4282). Its standard deviation while in the market is then below 10% of its mean (`MIN_MOVED`). Shifts of an almost constant exposure all give almost the same mean, so their percentile said whether the unit beat the benchmark's mean. It shifts the weights of every unit that holds a short too, because gross exposure drops the sign and the choice of ticker. With few placements, a book whose weights also spread by less than 10% has no null. From 2026-12-25, each exit's cost counts in the spell that it closes (#4221). The harness charges an exit at the start of the next period, which holds nothing. So the in-market figures had paid each entry and no exit. The verdict doesn't read these figures, so `PROTOCOL_VERSION` is still 15.
- **PBO:** reported with its spread, not gated on, until #5 calibrates a level.
- **The benchmark:** buy-and-hold of the universe, and the same starting weights reset at the strategy's horizon (#261, #1903). The primary benchmark is the one with the higher compounded return. With two or more assets, 1/N joins them. All of them pay costs on the same times. A non-gating `benchmark` check names which of the two the verdict read and gives both total returns. A strategy may name `cash` (the bill rate) or a tradable ticker instead (#961). A named ticker uses the same buy-and-hold and reset pair. The harness also reports excess over the market's main competitor (`SPY`, `BTC-USD`, `GLD`, `AGG` or `cash`) as a non-gating warning. It also reports excess over buy-and-hold at the run's average gross exposure, with the rest at the bill rate (#837). That number does not gate the verdict.
- **A backtest's Sharpe ratio:** not halved. DSR and a paper trade stand in for it.
- **Betting and prediction markets:** judged on returns, like the others.
- **Strategies that call a language model:** they may be backtested. The verdict says that the backtest has a large amount of leakage, and that the paper test should run longer.
- **The alpha after the factors:** reported only. It is not a verdict check and not a warning (#1941). The maintainer decided this on 2026-12-04. The harness fits each run on the Fama–French five factors plus momentum (#1842), and the page shows the fit beside the verdict. On 2026-12-04, no US equity candidate had an alpha after these factors with a t-statistic of 2 or more. So a rule that only tilts an S&P 100 book to size, value or momentum can be a candidate. The reader sees the tilt in its loadings.
- **Paper trade:** a candidate whose alpha StepM rejects against zero, whose Sharpe ratio over the bills after costs and tax beats each benchmark's (#2948). From version 14, that gap is on monthly returns, and a one-sided test must find it above 0 at 10% (#3583). Up to version 10, this was a positive mean excess return after costs and tax. The alpha is the trial's return less β̂ times the benchmark's, so holding more of the benchmark isn't an edge (#324).
- **The maximum drawdown (#3118):** from version 13, on 2026-12-16, a paper trade's maximum drawdown is at most 50% (`MAX_DRAWDOWN`). The check reads the judged out-of-sample returns after costs, the same series as the DSR. It doesn't read the walk-forward or regime splits. A unit over the cap still passes when it is at or under the cap once vol-targeted (`cash.drawdown_check`). That follows `sizing.target_volatility`: unlevered and scale-down only, and the capital that is scaled out earns the bill rate. The target is the benchmark's volatility over the same periods. So the scaled return is `b + k·(r − b)`, with `k = min(1, σ(m − b) / σ(r − b))`, where `b` is the bill return and `m` the benchmark's. A scale under 1 doesn't change the Sharpe ratio over the bills. A unit that fails the check is a candidate, not rejected, so the pool can still use it. With a `cash` benchmark, there is no volatility to target, so there is no exemption. The maintainer chose the cap, the window, the exemption and the effect on #3118. A fixed annual target was not taken: the registry's targets go from 10% to 40%, and a low one would exempt almost every unit.
- **The tested Sharpe gap (#3583):** from version 14 (2026-12-20), "excess after costs and tax" reads the monthly Sharpe gap over bills after costs and tax (`open_familyoffice/bootstrap_blocks/gap_test.py`). Each calendar month's excess is Π(1 + r) − Π(1 + b). Stale prices on short bars and bar-length changes do not decide it. The check passes when the gap is above 0 and its one-sided p-value is at most 10% (`GAP_LEVEL`, matching StepM). Against a benchmark that varies, the test is Ledoit and Wolf's (2008) studentized circular block bootstrap (`sharpe_test.bootstrap_test`). It uses half of that symmetric two-sided p-value. Against `cash`, the benchmark's Sharpe ratio is 0, so the test is a studentized circular block bootstrap of the mean monthly excess against 0. The block is the larger Politis–White block of the two series. With two or more benchmarks, the check reads the largest p-value. A record under 6 months can't be tested, so it fails the check and stays a candidate. The per-period gap stays in the record as `sharpe gap after tax`. The maintainer chose monthly returns and the level on #3583 (option 4). A test on the per-period returns was not taken, because stale prices inflate it. A warning only was not taken, because it would leave such a unit a paper trade.

Still open:

1. Which formula versions #8 uses for PSR, MinTRL and DSR.
2. The default MAR for Sortino and threshold for Omega.
3. **The pool's risk target and leverage cap**, $\sigma^*$ and $L$, which the pool score needs (S2).
4. **The beta band:** how far the pool's beta and downside beta may move from 0 (S3). Until it is set, the betas are reported only.
5. **Any part as a gate:** whether a cap on beta, or on crash correlation, should join the verdict, with a `PROTOCOL_VERSION` bump (S1).
6. **The benchmark of a market-neutral strategy:** buy-and-hold, cash, or a benchmark scaled to its own beta (`literature/betting-against-beta.md`). The verdict now compares its return with buy-and-hold.
