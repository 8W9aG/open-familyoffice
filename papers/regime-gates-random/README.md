# Regime Timing That Random Timing Beats: A Market-Condition Gate on 49 Strategies

A regime gate holds a strategy only in calm markets, so it changes both how much the strategy holds and when. A test against a volatility target cannot separate the two. We take the 49 strategies of this repository's regime study. Each runs as it is, gated to the two calmest of four market conditions from a hidden Markov model, scaled by the probability of the calmest condition, and with a volatility target and that scale together. Each regime variant is then compared with 100 random gates that hold as much as it does and are open for spells of the same lengths, but at other times. All runs are net of costs and use only data published before each decision. The regime variants do worse than their random gates. The mean Sharpe ratio of the gate is 0.14 below the median of its random gates (90% interval −0.19 to −0.08), and the two scaled variants are 0.26 and 0.25 below. The gate falls below that median in 37 of 49 strategies, and the scales in 39 and 40. One strategy, which holds stocks in few quarters, beats its random gates, and none beats the volatility target. The loss is largest in crypto. On average, the strategies earned 64.3% a year over bills in the second-calmest condition and only 14.0% in the calmest. The model's probability of calm also has almost no rank correlation with the volatility forecast of the target (median −0.06). The regime model's timing is therefore worse than chance for these strategies, and not only worse than a volatility target.

**Status:** Published 2026-12-15. Changes since are in the addenda at the end.

## Introduction

A regime model labels each day with a market condition, such as calm or crisis, and a portfolio can then hold less in the conditions that it fears. Such a rule has two parts that a single backtest cannot separate. It holds less overall, which changes its risk whatever the timing. It also chooses when to hold less, which is the part that the model claims to supply. If the timing carries no information, a rule that holds as much at random times should do as well.

This repository's regime study (#1532) tested a hidden Markov model of four conditions on 49 strategies that had passed its harness. Each strategy ran as it is (A), gated to the two calmest conditions (B), scaled by the probability of the calmest condition (C), with a 10% volatility target (D), and with the target and the scale together (E). The study set the bar before the run. A regime variant counts only if it beats D, because most of what a regime model gains could come from holding less in volatile spells, and a volatility target does that directly. No regime variant beat D in any strategy, and none beat A. The study left one question open. Its records kept each variant's returns, not each period's weights. So it could not ask whether the regime model's timing was worse than no timing at all, or only worse than a volatility target. It used D in place of a random gate.

This paper answers that question. It runs each variant again with its weights kept, and compares B, C and E with 100 random gates each. Each random gate holds as much as its variant and is open for spells of the same lengths, at other times. The paper also gives each variant's returns in each market condition, and asks whether the model's probability of calm reads the same risk as D's volatility forecast.

The contributions are these:

- A randomisation test of three regime variants against exposure-matched random gates, in 49 strategies, net of costs. The gates are the real regime sequence shifted in time, so they trade about as often as the real gate.
- A check that the random gates run on the same simulation as the real variants. A gate given the real sequence reproduces C and E to within $1.3 \times 10^{-5}$ a period. It reproduces B in every period in each of the 15 strategies that we checked (#2679, #2888).
- Each variant's returns in each of the four conditions, which show where the regime gate loses.
- The rank correlation of the model's probability of calm with the volatility forecast that D's scale implies, for each strategy.

The paper bears on research question 1 in [`docs/research-questions.md`](../../docs/research-questions.md), on how to evaluate strategies. It asks what a control must hold fixed for a test of timing.

## Related work

Botte and Bao (2021, [review](../../docs/literature/regime-modeling-gmm.md)) fit a Gaussian mixture to 17 factors and find four conditions in US markets since 1971. They state that their "model is not predictive". They propose the conditions mainly for stress tests, and mention tactical shifts on short horizons without testing them. This repository's model uses four states, as they do. Unlike theirs, it is a hidden Markov model fitted to two public factors on past data only, so that it can gate a strategy in real time. This paper therefore tests a use that Botte and Bao did not test.

Moreira and Muir (2017, [review](../../docs/literature/volatility-managed-portfolios.md)) scale a factor by the inverse of last month's variance and find a large spanning alpha, with the scale set on the full sample, because volatility predicts volatility but barely predicts returns. Cederburg et al. (2020, [review](../../docs/literature/volatility-managed-portfolios-reply.md)) find that, across 103 strategies, scaling alone helps about as often as it hurts. They also find that the mix of the scaled and the unscaled factor, built in real time, usually does worse than the unscaled factor. D is a related rule: a volatility target, built in real time from the strategy's own book, with a cap on its gross exposure. Harvey et al. (2018, [review](../../docs/literature/impact-of-volatility-targeting.md)) find that a volatility target raises the Sharpe ratio of equities and credit, but not of bonds, currencies or commodities. A regime model reads the stock and bond markets instead of the strategy. The comparison of the probability of calm with D's forecast therefore asks how much of the same risk the two read.

The random gates follow the randomisation tests of trading rules that Aronson (2006, [review](../../docs/literature/evidence-based-technical-analysis.md)) describes. In Masters' permutation test, which Aronson presents, a rule's positions are paired with shuffled market changes. Shuffling single days destroys autocorrelation and volatility clustering. A gate that holds for long spells would then be compared with gates that no real rule could trade, and that would pay far more costs. Our gates instead shift the whole sequence in time and wrap it around at the end, the device of the circular block bootstrap (Politis & Romano, 1992, [review](../../docs/literature/circular-block-bootstrap.md)). This keeps each spell and its order, and changes only when the spells fall. White (2000, [review](../../docs/literature/reality-check-and-spa.md)) shows that the best of many rules needs a test that counts the whole search. We do not apply his test. We use a Bonferroni correction within each strategy, and compare the count of rejections across strategies with the count that independent tests would give by chance. An earlier paper in this repository, [A Trend Condition That Random Gates Match](../crypto-vol-managed-trend/README.md), compared one trend condition with 5,000 random gates that close as often. This paper applies the same idea to a market-wide gate across many strategies.

Baitinger and Hoch (2024, [review](../../docs/literature/hmm-vs-hsmm-regimes.md)) fit hidden Markov models to the S&P 500's own returns. Out of sample, on daily data and after costs, their allocations have Sharpe ratios of 0.44 to 0.60, against 0.41 for buy-and-hold, with a risk-free rate of zero. Their model reads the asset that it trades. Ours reads the stock and bond markets and gates strategies in other assets, so the two results do not conflict.

## Method

**The strategies.** The sample is the 49 strategies of the regime study. Each has a rule, a daily, weekly, monthly or quarterly horizon, and had the verdict "candidate" or "paper trade" when that study began. The study fixed the sample before it ran, and this paper keeps it, although nine more strategies have since earned those verdicts. Of the 49, 26 trade spot cryptocurrencies on Coinbase, 9 trade US stocks, and 14 trade exchange-traded funds, futures and a mutual fund. Each strategy's market, horizon and datasets are on its page in the registry, and its rule is unchanged here.

**Terms.** A period's *excess return* is the strategy's net return less the return on three-month Treasury bills. The *Sharpe ratio* is the mean excess return over its standard deviation, times the square root of the number of periods in a year in the sample. *Gross exposure* is the sum of the absolute weights. All returns are net of each venue's fees and spreads, of financing, and of UK tax, from the harness of this repository. The harness lets a rule see only the data that was published before each decision.

**The market's condition.** The condition is the most likely state of a hidden Markov model with four states, fitted to two daily factors from FRED: the VIX (`VIXCLS`) and the spread of the 10-year over the 2-year Treasury yield (`T10Y2Y`). The states are sorted so that state 0 is the calmest. The model is first fitted on 252 factor rows, and refitted every 63 rows on all earlier rows. Each row's probabilities are filtered, so they use only the rows up to it. A decision at time $t$ reads the last factor row that was published by $t$. The rows that it can read are those whose values were all published by $t$. FRED published one value late: the VIX of 16 April 2021 came out on 4 June 2021, after the values of later days. Until then, a decision reads the later rows without it. From then on, the model is fitted again from the first row, with that row in it, as the harness's own reading of the rule does (#2679). We write $s_t$ for the condition at $t$, and $\pi_t$, which the project calls `calm`, for the filtered probability of state 0.

**The variants.** For each strategy, five variants run with the settings that #1532 fixed before the regime study ran.

- A is the strategy as it is.
- B holds A's weights only when $s_t \le 1$, and holds bills otherwise. We call it the regime gate.
- C multiplies each of A's weights by $\min(1, \pi_t)$, and holds nothing when $\pi_t < 10^{-6}$.
- D scales A's book to a volatility target of 10% a year, from the book's volatility over the last 63 bars, up to a gross exposure of 2 where the market's margin allows. A strategy that targets a volatility already keeps its own target, and gains only the scale-up. D is the control.
- E multiplies each of D's weights by $\min(1, \pi_t)$.

**What is new here.** The regime study ran each variant through the harness's full evaluation, and kept only its returns. Here each variant runs again through the harness's own simulation of fills, costs and financing, on the same market data, and each period's weights are kept. A random gate is a policy that wraps the targets of B with its gate open, for B, of A, for C, or of D, for E. B's `when` drops a ticker that has no price before it ranks the tickers, so A's targets are not always B's targets with the gate open (#2888). At each decision, it passes on the wrapped variant's targets, gated or scaled by a value from a sequence that is not the real one. The random gates therefore pay the same kinds of costs as the real variants.

**Random gates.** A random sequence is the real sequence of $s_t$ (for B) or of $\pi_t$ (for C and E), shifted in time by $k$ decision times and wrapped around at the end. With $s(t)$ for $s_t$,

$$
\tilde{s}(t) = s\big(t_0 + ((t - t_0 - k) \bmod n)\big),
$$

where $t_0$ is the first decision time with a value, and $n$ is the number of decision times from $t_0$. A shift keeps the share of time that the gate is open, and the length and the order of its spells. So a random gate trades about as often as the real one, and only the timing moves. A gate drawn afresh each day would trade far more, so its costs alone would make the regime gate look good. The shift $k$ is at least one year of decision times, and at most $n$ less one year.

**Matched exposure.** A shift counts only when its exposure is within 10% of the real one, as a share of the real one. For B, the exposure is the share of the decisions at which B with its gate open holds something and the gate is open. For C and E, it is the mean of $\min(1, \tilde\pi_t)$ over the decisions at which the wrapped variant holds something. The shifts are drawn in a random order with seed 2597, and the first 100 that match are kept. We set the number, the tolerance and the seed before the run. In 4 of the 147 tests, fewer shifts match: 58 to 96.

**The test.** For each strategy and regime variant $V$, the randomisation p-value is

$$
p_V = \frac{1 + \#\{j : \mathrm{SR}_j \ge \mathrm{SR}_V\}}{1 + N},
$$

where $\mathrm{SR}_V$ is the Sharpe ratio of the real variant, from the rule itself, and $\mathrm{SR}_j$ is that of the $j$-th of $N$ random gates, on the same periods. As in the regime study, a variant beats its random gates at $p_V < 0.05/3$, a Bonferroni correction over B, C and E. Across strategies, the *gap* is $\mathrm{SR}_V$ less the median of the $\mathrm{SR}_j$, and its 90% interval comes from a bootstrap that resamples strategies. A variant beats D when the regime study's paired block-bootstrap test gives $p < 0.05/3$. The issue that set this test (#2597) fixed its reading. If a regime variant beats its random gates but not D, the model times the market but adds nothing that a volatility target does not.

**Results by condition.** Each period takes the condition at its start. For each variant and condition, we give the mean excess return a year over that condition's periods. We do not give a Sharpe ratio there, because a variant that holds bills has tiny excess returns that can give any ratio.

**Calm and the volatility forecast.** D scales A's book by $\min(L / g^A_t,\ \tau / \hat\sigma_t)$, where $g^A_t$ is A's gross exposure, $L$ the largest gross, $\tau$ the target and $\hat\sigma_t$ the forecast volatility of A's book. So where A holds something and the cap does not bind, $\hat\sigma_t = \tau\, g^A_t / g^D_t$. We give the Spearman rank correlation of $\pi_t$ with $\hat\sigma_t$ for each strategy. A strongly negative correlation would mean that the probability of calm and the volatility target read the same risk.

**The trials.** This paper adds no trial to any strategy's family. The variants are those of #1532, with the same settings, and the random gates are a null distribution, not candidate rules. Every figure and table reads `results.jsonl`, and one figure moves (Figure 2).

## Do the regime variants beat random gates that hold as much?

The question is whether the regime model chooses better times to hold less than chance does. Table 1 gives the answer across strategies, and Figure 1 gives it for each strategy. Each regime variant has a lower mean Sharpe ratio than the median of its random gates, and each 90% interval lies wholly below zero.

**Table 1.** Each regime variant against its exposure-matched random gates, across 49 strategies. The gap is the variant's Sharpe ratio over bills, net of costs, less the median of its random gates. The interval resamples strategies. "Below the median" counts the strategies in which the variant is below the median of its random gates.

| Variant | Strategies | Mean Sharpe ratio | Mean median of random gates | Mean gap | 90% interval | Below the median | $p < 0.05/3$ | Median $p$ |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| B, the regime gate | 49 | 0.39 | 0.53 | -0.14 | -0.19 to -0.08 | 37 | 1 | 0.78 |
| C, scaled by calm | 49 | 0.17 | 0.42 | -0.26 | -0.31 to -0.20 | 39 | 1 | 0.89 |
| E, D scaled by calm | 49 | 0.13 | 0.39 | -0.25 | -0.31 to -0.20 | 40 | 1 | 0.88 |

![Random gates that hold as much often beat the regime variants. B, C and E fall below their median random gate in 37, 39 and 40 of 49 strategies.](media/gates.svg)

**Figure 1.** Each regime variant against its random gates, one row for each strategy. The grey bar spans the 5th to the 95th percentile of the random gates' Sharpe ratios, and the tick marks their median. The filled dot is the regime variant, and the open ring is the volatility target D. The rows are sorted by the median of B's random gates.

Of the 147 tests, three reject at $p < 0.05/3$, and all three are one strategy, `greenwald-epv-sp100`. With 147 independent tests at that level, chance alone would give about 2.5 rejections. The three tests of one strategy are not independent, so its three rejections are one piece of weak evidence. That strategy holds a few S&P 100 stocks in only 18% of its periods, in six half-years since 2016, so its test rests on few independent decisions. Its gate beats its random gates, but not D: its Sharpe ratio is 0.40 under the gate and 0.39 under D, and the paired test against D does not reject. By the reading that #2597 fixed, its gate adds nothing that a volatility target does not.

At the other end, the variants are below the 5th percentile of their random gates in 7 strategies for B, 16 for C and 19 for E. A regime variant is therefore far more often worse than nearly all of its random gates than better than nearly all of them. The scales C and E lose more than the gate B. They hold nothing whenever the probability of calm is near zero, which, for this model, is most of the time outside condition 0.

The loss is mostly in crypto. In the 26 crypto strategies, the mean gap is −0.22 for B and −0.34 for C, and B is below its median random gate in 24. In the 23 others, the mean gap is −0.04 for B and −0.16 for C, and B is below the median in 13. Outside crypto, the regime gate is therefore close to a random gate, whereas in crypto it is clearly worse. The next section shows why.

## Where does the regime gate lose?

The regime gate holds A only in conditions 0 and 1. If the strategies earned most in the calm conditions, the gate would keep most of their return. Table 2 shows that they did not.

**Table 2.** The mean, over 49 strategies, of each variant's excess return over bills, a year, in each market condition. Condition 0 is the calmest. The last row gives each condition's share of all the strategies' periods.

| Variant | Condition 0 | Condition 1 | Condition 2 | Condition 3 |
| --- | --- | --- | --- | --- |
| A, as it is | +14.0% | +64.3% | +40.1% | +16.2% |
| B, the regime gate | +11.4% | +54.0% | +0.6% | -17.6% |
| C, scaled by calm | +11.9% | +0.5% | -0.8% | +9.7% |
| D, volatility target | +3.7% | +16.8% | +11.3% | +1.3% |
| E, D scaled by calm | +3.1% | +0.6% | -0.4% | -0.5% |
| Share of periods | 28% | 16% | 39% | 17% |

As they are, the strategies earn least in the calmest condition, 14.0% a year over bills, and most in condition 1, 64.3%. They still earn 40.1% a year in condition 2, which holds 39% of the periods, and 16.2% in condition 3. The regime gate keeps conditions 0 and 1, and gives up those 40.1% a year in condition 2. Its timing is therefore worse than random: a random gate that holds as much keeps a fair share of every condition, whereas the regime gate drops a condition that pays these strategies well. B loses 17.6% a year in condition 3. Each of the strategies that lose most there trades crypto and acts weekly, monthly or quarterly. It holds the weights of its last decision, made in a calmer condition, through periods whose condition has since changed. The scale C loses even condition 1, because the probability of state 0 is near zero there. C keeps 9.7% a year in condition 3. Each of the strategies that earn most of it there acts weekly, monthly or quarterly, so it holds the weights that it scaled at its last decision through periods whose condition has since changed.

![As they are, the strategies earn least in condition 0 and most in condition 1.](media/conditions.svg)

**Figure 2.** The mean excess return a year of each variant in each condition, as in Table 2. The lines appear one at a time: the strategy as it is (A), the volatility target (D), then the three regime variants. Each line has its name at its end and its own dash. The last frame holds all five lines.

The Sharpe ratio of A by condition tells the same story: 0.36 in condition 0, 1.32 in condition 1, 0.89 in condition 2 and 0.47 in condition 3. D's is 0.27, 1.32, 0.83 and 0.14. The volatility target thus keeps A's risk-adjusted return in conditions 1 and 2, and loses some of it in condition 3. It earns less than A in each condition in absolute terms, because a 10% target holds a small share of the crypto strategies, whose own volatility is several times larger. The regime study found a median gross exposure of 0.26 under D, against 0.76 under A. Its Sharpe ratio is close to A's, 0.72 against 0.79 on average, whereas the regime variants lose far more.

## Does the probability of calm read the same risk as the volatility target?

If the probability of calm were a good forecast of each strategy's risk, it would fall when D's volatility forecast rises, and the rank correlation would be strongly negative. Figure 3 shows that it is not, for most strategies.

![The market's calm barely tracks a strategy's own volatility forecast.](media/forecast.svg)

**Figure 3.** For each strategy, the Spearman rank correlation of the probability of calm with the volatility forecast that D's scale implies. The crypto strategies are on the left and the others on the right, each group sorted.

The median correlation is −0.06. In the 26 crypto strategies, it is −0.01, and it lies between −0.20 and +0.11. A model of the stock and bond markets says almost nothing about the volatility of a book of Bitcoin and Ether. In the 23 others, the median is −0.22, and three strategies are below −0.3: `greenwald-epv-sp100` (−0.75), `hyg-lending-standards` (−0.70) and `equity-premium-timing-sized` (−0.45). These hold US stocks or high-yield bonds, which suggests that their volatility moves with the VIX more than a crypto book's does. We did not measure that link directly. Two strategies of spin-off stocks have positive correlations, near +0.5. Even where the correlation is strongest, the volatility target reads the strategy's own book, and the regime model reads the market. So the target can cut a strategy's exposure when the strategy itself is volatile, and the regime model can only cut it when the market is.

## Discussion

The regime study showed that the regime variants lose to a volatility target. This paper shows a stronger result: they also lose to random timing at the same exposure. The cause is in Table 2. The strategies earned their best returns in the conditions that the model calls less calm, and their worst in the calmest. A gate on the two calmest conditions thus holds less exactly when holding pays most. The random gates are chance timing by construction, so the regime gate's place below them measures how badly its timing fits these strategies.

The crypto strategies drive most of the result. Crypto returns over bills were high in the volatile years of the sample, and the market's calm, read from the VIX and the yield curve, tells little about the volatility of crypto. Outside crypto, the regime gate is about as good as a random gate. In the two futures risk-parity strategies and in `us-intl-dual-momentum-daily`, its p-value is between 0.02 and 0.06. These are strategies whose assets respond to the same stress that the VIX measures, which suggests that a regime gate could help where the factors describe the strategy's own risk. The sample is too small to test that suggestion, and it would need a new trial on new strategies.

Other readings deserve a word. The test holds the exposure fixed, so the result is not a matter of holding less. It also holds the spell structure fixed, so the result is not a matter of costs. The real variants come from the rule itself, so a fault in the random gates' wrapper could move the null but not the variants. The wrapper reproduces B exactly, and C and E closely.

The result is consistent with Botte and Bao's (2021) statement that their regime model, a different model on other factors, is not predictive. It also fits the reason that Moreira and Muir (2017) give for volatility management. In their data, past volatility predicts future volatility well, and it barely predicts returns. In our reading, a gate on market conditions acts as a forecast of returns, which is the harder forecast.

## Limitations

- **One model and one setting.** The model has four states, two factors, a first fit on 252 rows and a refit every 63, all set before #1532. Other models, factors and thresholds were not tried. Each would be another trial, and the question of whether the mixture model's states are in order (#2230) and stable (#2232) remains open.
- **The sample favours A.** The 49 strategies are those that had passed a search without any regime variant. The result says that a regime model does not improve them. It does not say that a strategy built around a regime model cannot pass.
- **A ticker with no price in one strategy.** In `pead-sp100-sue`, A ranks `DOW` from August 2016 to July 2017, when it has S&P 100 membership and earnings but no price. The harness holds its share in bills. B's gate reads the regime on the ticker's priced bars, so B drops `DOW` and holds the next name (#2888). The random gates for B now wrap B with its gate open, and give B's returns in every period (Appendix C). In this paper's recorded run, A held bills in place of that name. Issue #3016 later excluded unpriced tickers from the rule interpreter's universe.
- **The data are newer than the study's.** The variants ran again on the local store of December 2026, so A's Sharpe ratio can differ from the study's by a few hundredths. The test compares each variant with its random gates on the same data, so the difference does not touch it.
- **Few independent decisions.** Strategies that act quarterly, such as `greenwald-epv-sp100`, have few independent decisions, and their randomisation p-values have a coarse distribution. Shifts within the same quarters give nearly the same gate.

## Conclusion

A gate on the two calmest conditions of this repository's regime model does worse than random gates that hold as much, in 37 of 49 strategies, by 0.14 of Sharpe ratio on average. The scales by the probability of calm do worse still. No regime variant beats both its random gates and the volatility target. The strategies earned least in the calmest condition and much more in the others, so the model's timing drops the periods that paid. For these strategies, a market regime gate is worse than no timing, and a volatility target on the strategy's own book remains the better control.

## References

- Aronson, D. R. (2006). *Evidence-based technical analysis: Applying the scientific method and statistical inference to trading signals*. John Wiley & Sons. [wiley.com](https://www.wiley.com/en-us/Evidence+Based+Technical+Analysis%3A+Applying+the+Scientific+Method+and+Statistical+Inference+to+Trading+Signals-p-9780470008744).
- Baitinger, E., & Hoch, L. (2024). *Simplicity versus complexity: A comparative analysis of HMM and HSMM for regime-based asset allocation*. SSRN working paper 4796238. [doi.org/10.2139/ssrn.4796238](https://doi.org/10.2139/ssrn.4796238).
- Botte, A., & Bao, D. (2021). *A machine learning approach to regime modeling*. Two Sigma, Street View. [twosigma.com](https://www.twosigma.com/articles/a-machine-learning-approach-to-regime-modeling/).
- Cederburg, S., O'Doherty, M. S., Wang, F., & Yan, X. (2020). *On the performance of volatility-managed portfolios*. Journal of Financial Economics, 138(1), 95–117. [doi.org/10.1016/j.jfineco.2020.04.015](https://doi.org/10.1016/j.jfineco.2020.04.015).
- Harvey, C. R., Hoyle, E., Korgaonkar, R., Rattray, S., Sargaison, M., & Van Hemert, O. (2018). *The impact of volatility targeting*. The Journal of Portfolio Management, 45(1), 14–33. [doi.org/10.3905/jpm.2018.45.1.014](https://doi.org/10.3905/jpm.2018.45.1.014).
- Moreira, A., & Muir, T. (2017). *Volatility-managed portfolios*. Journal of Finance, 72(4), 1611–1644. [doi.org/10.1111/jofi.12513](https://doi.org/10.1111/jofi.12513).
- Politis, D. N., & Romano, J. P. (1992). *A circular block-resampling procedure for stationary data*. In R. LePage & L. Billard (Eds.), Exploring the limits of bootstrap (pp. 263–270). Wiley. [Purdue Statistics, 1991 technical reports](https://www.stat.purdue.edu/research/technical-reports/1991).
- White, H. (2000). *A reality check for data snooping*. Econometrica, 68(5), 1097–1126. [doi.org/10.1111/1468-0262.00152](https://doi.org/10.1111/1468-0262.00152).

## Appendices

### Appendix A: Reproduce

The runs read the local store of the backtests (`pullcache.CACHE`), which `scripts/backtest.py` fills, and the factor series of the regime model. The run of each strategy takes from 5 minutes to over an hour, most of it in the refits of the model. It runs in parallel shards, and a stopped run starts where it stopped.

```bash
for i in $(seq 1 12); do uv run python scripts/regime_random.py run --shard $i/12 & done; wait
uv run python scripts/regime_random.py check --only <the strategies of Appendix C>
uv run python scripts/regime_random.py report
uv run python scripts/paper_figures.py
uv run pytest tests/test_regime_random.py tests/test_paper_figures.py
```

The random gates use seed 2597, and the interval across strategies uses the regime study's seed, 1532. The results are in [`results.jsonl`](results.jsonl): one line for each strategy, with the random gates' Sharpe ratios, and a last line with the summary. The code is in [`scripts/regime_random.py`](../../scripts/regime_random.py), [`scripts/regime_random_run.py`](../../scripts/regime_random_run.py) and [`scripts/regime_random_figures.py`](../../scripts/regime_random_figures.py).

Claude models, working as agents in this repository, wrote the code, ran the test and wrote this text.

### Appendix B: Each strategy

**Table 3.** Each strategy's Sharpe ratio over bills, net of costs, as it is (A) and with the volatility target (D). For each regime variant, its Sharpe ratio, the median of its random gates and its randomisation p-value. The last column, $\rho$, is the rank correlation of the probability of calm with D's volatility forecast.

| Strategy | Span | A | D | B | random | $p$ | C | random | $p$ | E | random | $p$ | $\rho$ |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `asset-growth-sp100` | 2010–2026 | +0.64 | +0.39 | +0.25 | +0.38 | 0.76 | -0.15 | +0.33 | 1.00 | -0.20 | +0.23 | 0.98 | -0.19 |
| `bitcoin-attention` | 2016–2026 | +0.95 | +0.90 | +0.57 | +0.73 | 0.79 | +0.64 | +0.60 | 0.44 | +0.58 | +0.58 | 0.52 | +0.04 |
| `bitcoin-momentum-180d-vol-target` | 2016–2026 | +1.04 | +1.04 | +0.57 | +0.71 | 0.83 | +0.28 | +0.53 | 0.86 | +0.28 | +0.53 | 0.86 | +0.05 |
| `btc-halving-cycle` | 2015–2026 | +1.20 | +1.13 | +0.66 | +0.87 | 0.76 | +0.57 | +0.66 | 0.62 | +0.45 | +0.59 | 0.79 | -0.01 |
| `crypto-baa-calm` | 2015–2026 | +0.95 | +0.79 | +0.53 | +0.64 | 0.69 | +0.22 | +0.47 | 0.91 | +0.18 | +0.37 | 0.84 | -0.01 |
| `crypto-baa-regime` | 2015–2026 | +0.91 | +0.76 | +0.52 | +0.65 | 0.79 | +0.29 | +0.57 | 0.89 | +0.31 | +0.52 | 0.76 | +0.01 |
| `crypto-dollar-falling` | 2015–2026 | +1.48 | +1.25 | +1.01 | +1.16 | 0.78 | +0.63 | +0.99 | 0.98 | +0.49 | +0.87 | 0.99 | -0.05 |
| `crypto-dollar-falling-or-trend` | 2016–2026 | +0.99 | +0.94 | +0.49 | +0.71 | 0.86 | +0.17 | +0.67 | 0.98 | +0.21 | +0.64 | 0.95 | -0.03 |
| `crypto-faber-10m` | 2016–2026 | +0.89 | +0.93 | +0.49 | +0.70 | 0.82 | +0.37 | +0.60 | 0.74 | +0.38 | +0.61 | 0.79 | -0.02 |
| `crypto-fed-holdings-growth` | 2015–2026 | +0.82 | +0.54 | +0.60 | +0.46 | 0.27 | +0.19 | +0.34 | 0.88 | +0.11 | +0.07 | 0.40 | -0.11 |
| `crypto-junk-rally` | 2015–2026 | +0.80 | +0.69 | +0.01 | +0.58 | 0.98 | -0.25 | +0.36 | 1.00 | -0.37 | +0.29 | 1.00 | -0.20 |
| `crypto-lending-standards` | 2015–2026 | +0.76 | +0.81 | +0.19 | +0.70 | 1.00 | -0.08 | +0.70 | 1.00 | -0.06 | +0.69 | 1.00 | +0.04 |
| `crypto-m2-liquidity` | 2015–2026 | +1.03 | +1.10 | +0.40 | +0.74 | 0.87 | +0.02 | +0.58 | 0.94 | +0.03 | +0.66 | 0.94 | -0.03 |
| `crypto-m2-liquidity-3m` | 2015–2026 | +1.00 | +1.11 | +0.39 | +0.74 | 0.84 | +0.02 | +0.58 | 0.94 | +0.02 | +0.64 | 0.95 | -0.06 |
| `crypto-mayer-multiple` | 2016–2026 | +1.05 | +1.20 | +0.53 | +0.77 | 0.87 | +0.19 | +0.61 | 0.97 | +0.28 | +0.75 | 0.96 | -0.10 |
| `crypto-momentum-180d` | 2016–2026 | +1.06 | +1.12 | +0.48 | +0.74 | 0.84 | +0.11 | +0.53 | 0.90 | +0.15 | +0.58 | 0.90 | -0.07 |
| `crypto-momentum-30d` | 2015–2026 | +1.03 | +0.94 | +0.47 | +0.77 | 0.92 | +0.24 | +0.69 | 0.92 | +0.16 | +0.63 | 0.95 | +0.11 |
| `crypto-momentum-90d-capped` | 2015–2026 | +1.01 | +0.70 | +0.58 | +0.72 | 0.68 | +0.37 | +0.56 | 0.82 | +0.19 | +0.37 | 0.78 | +0.06 |
| `crypto-nasdaq-trend` | 2015–2026 | +1.05 | +0.94 | +0.45 | +0.54 | 0.73 | +0.25 | +0.43 | 0.90 | +0.14 | +0.40 | 0.83 | +0.01 |
| `crypto-range-breakout` | 2015–2026 | +0.98 | +1.02 | +0.64 | +0.69 | 0.56 | +0.22 | +0.54 | 0.89 | +0.13 | +0.54 | 0.98 | -0.01 |
| `crypto-range-breakout-channel` | 2015–2026 | +1.09 | +1.10 | +0.58 | +0.71 | 0.74 | +0.03 | +0.57 | 0.99 | -0.02 | +0.60 | 1.00 | +0.09 |
| `crypto-real-yield-or-trend` | 2016–2026 | +1.04 | +1.03 | +0.54 | +0.77 | 0.90 | +0.42 | +0.58 | 0.79 | +0.39 | +0.56 | 0.76 | -0.08 |
| `crypto-real-yield-shock` | 2015–2026 | +1.05 | +0.94 | +0.38 | +0.72 | 0.97 | +0.24 | +0.45 | 0.87 | +0.12 | +0.44 | 0.81 | -0.06 |
| `crypto-vix-calm` | 2015–2026 | +1.23 | +1.16 | +0.62 | +0.99 | 0.95 | +0.50 | +0.90 | 1.00 | +0.41 | +0.83 | 1.00 | +0.10 |
| `crypto-vol-managed` | 2016–2026 | +1.10 | +1.10 | +0.45 | +0.78 | 0.95 | +0.09 | +0.65 | 0.99 | +0.09 | +0.65 | 0.99 | +0.02 |
| `crypto-vol-managed-trend` | 2016–2026 | +0.79 | +0.79 | +0.54 | +0.52 | 0.49 | +0.16 | +0.48 | 0.89 | +0.16 | +0.48 | 0.89 | -0.01 |
| `equity-premium-combination` | 2003–2026 | +0.53 | +0.34 | +0.24 | +0.33 | 0.75 | -0.01 | +0.26 | 0.98 | -0.06 | +0.22 | 0.99 | -0.22 |
| `equity-premium-timing` | 2003–2026 | +0.54 | +0.34 | +0.29 | +0.41 | 0.79 | +0.01 | +0.29 | 1.00 | -0.04 | +0.19 | 1.00 | -0.13 |
| `equity-premium-timing-sized` | 2003–2026 | +0.44 | +0.42 | +0.15 | +0.33 | 0.84 | -0.01 | +0.32 | 1.00 | -0.00 | +0.30 | 0.99 | -0.45 |
| `es-vol-target` | 2000–2026 | +0.38 | +0.34 | +0.27 | +0.19 | 0.32 | +0.16 | +0.12 | 0.40 | +0.16 | +0.11 | 0.36 | -0.25 |
| `etf-momentum` | 1994–2026 | +0.37 | +0.52 | +0.29 | +0.21 | 0.24 | +0.25 | +0.16 | 0.33 | +0.23 | +0.24 | 0.52 | -0.04 |
| `eth-btc-rotation-monthly` | 2015–2026 | +0.89 | +0.79 | +0.29 | +0.63 | 0.91 | +0.32 | +0.49 | 0.73 | +0.20 | +0.40 | 0.81 | -0.02 |
| `futures-risk-parity-commodities` | 2001–2026 | +0.55 | +0.53 | +0.46 | +0.23 | 0.05 | +0.16 | +0.15 | 0.44 | +0.19 | +0.13 | 0.30 | -0.30 |
| `futures-risk-parity-commodities-vol-target` | 2001–2026 | +0.55 | +0.55 | +0.52 | +0.24 | 0.02 | +0.22 | +0.14 | 0.30 | +0.22 | +0.14 | 0.30 | +0.00 |
| `gold-dollar-trend-dxy` | 2005–2026 | +0.50 | +0.57 | +0.44 | +0.35 | 0.22 | +0.34 | +0.25 | 0.30 | +0.38 | +0.31 | 0.35 | -0.29 |
| `gold-real-yield` | 2005–2026 | +0.48 | +0.44 | +0.37 | +0.27 | 0.37 | +0.15 | +0.19 | 0.58 | +0.16 | +0.16 | 0.51 | -0.29 |
| `greenwald-epv-sp100` | 2011–2026 | +0.46 | +0.39 | +0.40 | +0.05 | 0.01 | +0.43 | +0.23 | 0.01 | +0.41 | +0.16 | 0.01 | -0.75 |
| `gross-profitability-sp100` | 2010–2026 | +0.72 | +0.49 | +0.21 | +0.41 | 0.94 | -0.02 | +0.35 | 0.98 | -0.04 | +0.26 | 0.94 | -0.09 |
| `hyg-lending-standards` | 2007–2026 | +0.58 | +0.21 | -0.12 | +0.45 | 1.00 | -0.23 | +0.41 | 1.00 | -0.30 | +0.13 | 1.00 | -0.70 |
| `insider-open-market-buyers` | 2008–2026 | +0.63 | +0.48 | +0.20 | +0.33 | 0.82 | -0.03 | +0.24 | 0.99 | -0.05 | +0.18 | 0.92 | -0.28 |
| `macro-cues` | 1995–2026 | +0.36 | +0.40 | +0.33 | +0.30 | 0.36 | +0.22 | +0.19 | 0.40 | +0.19 | +0.17 | 0.44 | -0.14 |
| `pead-sp100-sue` | 2011–2026 | +0.61 | +0.60 | +0.35 | +0.38 | 0.57 | +0.06 | +0.29 | 0.85 | +0.10 | +0.29 | 0.88 | -0.26 |
| `sp100-momentum-12-1` | 2009–2026 | +0.59 | +0.61 | +0.29 | +0.35 | 0.64 | +0.28 | +0.28 | 0.50 | +0.37 | +0.30 | 0.31 | -0.17 |
| `spin-offs` | 2001–2026 | +0.50 | +0.50 | +0.27 | +0.28 | 0.53 | -0.13 | +0.23 | 0.93 | -0.11 | +0.08 | 0.95 | -0.17 |
| `spin-offs-capped-2y` | 2001–2026 | +0.40 | +0.38 | +0.20 | +0.22 | 0.56 | +0.03 | +0.18 | 0.78 | -0.05 | +0.21 | 0.97 | +0.52 |
| `spin-offs-smallest-8` | 2009–2026 | +0.22 | +0.12 | -0.11 | +0.03 | 0.80 | -0.13 | +0.06 | 0.75 | -0.20 | +0.01 | 0.78 | +0.47 |
| `us-intl-dual-momentum-daily` | 2001–2026 | +0.49 | +0.47 | +0.42 | +0.31 | 0.06 | +0.20 | +0.24 | 0.67 | +0.15 | +0.23 | 0.81 | -0.25 |
| `volatility-managed-spy` | 1993–2026 | +0.53 | +0.52 | +0.37 | +0.31 | 0.29 | +0.33 | +0.24 | 0.27 | +0.31 | +0.23 | 0.25 | -0.15 |
| `vwehx-lending-standards` | 1991–2026 | +0.97 | +0.70 | -0.04 | +0.65 | 1.00 | -0.16 | +0.50 | 1.00 | -0.23 | +0.40 | 1.00 | -0.24 |

### Appendix C: The check of the wrapped gate

**Table 4.** The strategies in which the wrapped gate, given the real sequence, differed from B's own run by more than $10^{-4}$ in some period before #2679, each checked again after it. `pead-sp100-sue` is checked after #2888. The columns give the periods that differ by more than $10^{-6}$, the periods compared, the first and the last that differ, and the Sharpe ratios of B and of the wrapper.

| Strategy | Periods that differ | Periods | First | Last | B | Wrapped gate |
| --- | --- | --- | --- | --- | --- | --- |
| `bitcoin-momentum-180d-vol-target` | 0 | 3,980 | – | – | +0.566 | +0.566 |
| `crypto-baa-regime` | 0 | 4,155 | – | – | +0.519 | +0.519 |
| `crypto-fed-holdings-growth` | 0 | 4,155 | – | – | +0.594 | +0.594 |
| `crypto-momentum-180d` | 0 | 3,980 | – | – | +0.480 | +0.480 |
| `crypto-momentum-90d-capped` | 0 | 4,071 | – | – | +0.582 | +0.582 |
| `crypto-range-breakout` | 0 | 4,102 | – | – | +0.643 | +0.643 |
| `crypto-range-breakout-channel` | 0 | 4,088 | – | – | +0.576 | +0.576 |
| `es-vol-target` | 0 | 6,563 | – | – | +0.268 | +0.268 |
| `futures-risk-parity-commodities` | 0 | 6,389 | – | – | +0.461 | +0.461 |
| `futures-risk-parity-commodities-vol-target` | 0 | 6,389 | – | – | +0.523 | +0.523 |
| `gold-dollar-trend-dxy` | 0 | 5,423 | – | – | +0.441 | +0.441 |
| `gold-real-yield` | 0 | 5,548 | – | – | +0.382 | +0.382 |
| `insider-open-market-buyers` | 0 | 4,530 | – | – | +0.199 | +0.199 |
| `pead-sp100-sue` | 0 | 3,795 | – | – | +0.348 | +0.348 |
| `us-intl-dual-momentum-daily` | 0 | 6,427 | – | – | +0.423 | +0.423 |

## Addenda

### 2026-12-23

**The returns are before UK tax on gains and dividends (#3949).** The Method (*Terms*) says that all returns are net of UK tax. That is wrong. The runs come from the harness's simulation, which charges fees, spreads and financing. The harness charges UK tax in a later step, when it judges a run, and this study did not use that step. One tax is in the returns. The simulation receives each dividend net of the tax withheld at source, which is 15% on a US dividend for a UK holder.

No number in this paper changes. Each regime variant, its random gates and the volatility target come from the same simulation, so every comparison has the same basis on both sides. The paper does not test whether the results hold after UK tax. A gate that trades more often realises its gains sooner, so tax could change the gaps.

### 2026-12-28

**The Markov model had a numerical fault, and the whole test is run again (#4620).** The model kept its probabilities as plain floats, so a small transition between two conditions became exactly 0 and could never grow again. With the fault fixed, 1,264 of the 8,982 days from 1990 (14%) are in another condition. We ran the five variants and the random gates again for the 49 strategies, with the same settings and seed, on the stored data of the backtests.

**Table 5.** Table 1 with the fixed model. Each cell gives the paper's number, then the new one.

| Variant | Mean Sharpe ratio | Mean median of random gates | Mean gap | New 90% interval | Below the median | $p < 0.05/3$ | Median $p$ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| B, the regime gate | 0.39, 0.26 | 0.53, 0.52 | −0.14, −0.26 | −0.31 to −0.21 | 37, 43 | 1, 0 | 0.78, 0.92 |
| C, scaled by calm | 0.17, 0.17 | 0.42, 0.41 | −0.26, −0.24 | −0.29 to −0.19 | 39, 43 | 1, 1 | 0.89, 0.87 |
| E, D scaled by calm | 0.13, 0.13 | 0.39, 0.37 | −0.25, −0.24 | −0.29 to −0.19 | 40, 42 | 1, 1 | 0.88, 0.86 |

**The conclusion does not change, and it is stronger for the gate.** Random gates that hold as much still do better than each regime variant, and no variant beats the volatility target D in any strategy by the paired test. The gap of the gate B is almost twice as large as in the paper. C and E hardly change. These statements of the paper do change:

- **Outside crypto.** The paper says that the gate is close to a random gate there, with a mean gap of −0.04. The gap is now −0.24 in those 23 strategies, and B is below its median random gate in 20 of them, not 13. In the 26 crypto strategies, it is −0.28, from −0.22. So the loss is no longer mostly in crypto.
- **The strategies where the gate looked useful.** The paper names the two futures risk-parity strategies and `us-intl-dual-momentum-daily`, with p-values between 0.02 and 0.06, as a sign that a gate could help where the factors describe the strategy's own risk. No strategy has a p-value below 0.07 for B now, so that sign is gone.
- **`greenwald-epv-sp100`.** Its gate B no longer beats its random gates (p = 0.18, from 0.01). Its C and E still do, and still don't beat D.
- **The conditions (Table 2).** As they are, the strategies now earn most in condition 2, at 48.5% a year over bills, and not in condition 1. Conditions 0 to 3 give 14.6%, 37.3%, 48.5% and 30.9%. They still earn least in the calmest one. The gate B no longer loses 17.6% a year in condition 3: it earns about nothing in conditions 2 and 3. So it gives up more than the paper says, the returns of both turbulent conditions.

**The check of the cause.** The data and the code also changed a little since the paper. A and D don't read the model, so they show that change: their mean Sharpe ratios are 0.78 and 0.72, as in the paper. In nine strategies, A or D moved by more than 0.03. For eight of them, we also ran the variants under the old fit on the same data. A and D are the same under both fits, and B falls by 0.21 on average, so the fit is the cause. The ninth is `pead-sp100-sue`, whose A moved by 0.07. One variant, E of `crypto-vix-calm`, has only 41 random gates that match its exposure, and each other one has 100.

The rows are in [`rerun.jsonl`](rerun.jsonl), and these commands make them:

```bash
uv run python scripts/regime_random.py run --stored --cache runs
uv run python scripts/regime_random.py report --cache runs --results after.jsonl
```
