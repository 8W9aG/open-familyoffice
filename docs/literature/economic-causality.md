# Economic Causality

**Citation.** Will Sackfield. "Economic Causality: Finding out what affects what in the markets". *Subsack* (Substack), 18 July 2026. [sackfield.substack.com/p/economic-causality](https://sackfield.substack.com/p/economic-causality). A blog post, with no venue and no review. It links to no code or data, and gives no disclosure. The author is the maintainer of this project, and this review judges the post as strictly as any other source. **A mismatch:** the issue (#186) describes a panel of 36 models, and the post's list of members has 33.

**Status.** **Planned.** The dependency graph of #187 would build on this idea. #188 (PCMCI), #189 (Pearl), #311 (VAR-LiNGAM) and #312 (transfer entropy) hold the causal methods it would need. No code in the repo uses the post.

**Read.** Read on 2026-11-28 through a web-fetch subagent, which read the whole post in one fetch, with no part summarised. The figures (the graph and the fan of simulated paths) were not read as images, only through the post's text and numbers. Quotes below are the post's own words.

## Summary

**Claim.** A panel of forecasting models, each of which can use every member's lagged features, shows which series influence which others. Their feature importances, drawn as a graph, give a map of "what affects what in the markets", which differs from a correlation or PCA map. A language model then turns the top features into narratives and "macro-causal insights".

**Method.**

- **The models.** "Gradient Boosted Trees (GBTs)", each a "binary classifier over a specific part of the normal distribution with a running standard deviation normalisation". The target is described as "volatility breakouts". The post doesn't say which part of the distribution, or how many trees.
- **The panel.** 33 members by the reader's count. There are 15 macro series, such as DGS10, CPIAUCSL, DCOILWTICO, DTWEXBGS, VIXCLS, UNRATE and GDP, and a Yahoo-style ^IRX. There are 18 price series, such as SPY, QQQ, TLT, HYG, BTC-USD, CL=F and GC=F.
- **The features.** Rolling transforms of each member, with names such as "MACRO_DCOILWTICO_kurt_5_lag1". They are kurtosis, skew, beta, autocorrelation, RSI and rolling means and deviations, at lags of 1 to 30 and windows of 5 to 200. The feature selection, the calibration and the normalisation are left to "another post".
- **The graph.** Each target's feature importances, laid out in two dimensions, with nodes ranked by "causality (closer to the center)". The post names neither the importance measure nor the centrality measure.
- **The joint forecast.** A vine copula ties the members' distributions together. The panel is walked forward "32 days", "100 times", which gives a fan of paths.
- **The narratives.** An LLM receives each target's top five importances and the feature script, and writes a report. A second pass merges them into five "Macro-Causal Insights" with equations.

**Findings, as the source reports them.**

| Setting | Number | Value |
| --- | --- | --- |
| Highest-ranked nodes | WTI crude, the broad dollar index, the VIX, the 10Y–2Y spread, CL=F | 35.30, 22.09, 15.92, 14.83, 13.82 |
| Lowest-ranked nodes | GDP, HY OAS, Fed funds, vehicle miles, unemployment | 4.71, 5.87, 6.21, 6.33, 6.41 |
| Target ^IRX, top importances | DCOILWTICO kurtosis (5 days, lag 1), DTWEXBGS kurtosis (5, lag 10) | 0.2884, 0.1499 |
| The copula's fan for crude oil, 32 days | the median path | from about $82 towards $90 |

The scores' units and methods are not stated. The post reports no accuracy, calibration or hit rate for any model. The author explains the low ranks of GDP and unemployment as "probably due to these metrics being lagging indicators of other factors".

## Where the claims go beyond the evidence

**Importance is not cause.** A feature's importance says that the model used it to predict. It doesn't say that the feature's series causes the target to move, or in which direction an intervention would act. A shared driver, such as rates or the dollar, can make one series predict another with no effect between them. The post's title and its "causality" ranking treat predictive use as cause.

**The importances have no method, sign or error.** The post doesn't say whether they are gain, split counts, permutation or SHAP. Gain importance is biased toward features with many split points, such as continuous rolling statistics. No importance has a sign, and none is shown to be stable across folds, seeds or periods.

**No test of the forecasts.** The post gives no out-of-sample score, baseline or error for any of the models. A graph drawn from models of unknown skill may show the noise of their fit. The fan of paths has no check against outcomes.

**The data's timing is unstated.** The post doesn't say whether the FRED series are as first published or revised, or how monthly and quarterly series line up with daily prices. GDP, CPI, unemployment and M2 are released weeks after their periods and revised later. Either fault would put the future into the features.

**The search is large and uncounted.** There are 33 targets. Each has many transforms of 33 members at five lags and several windows, which gives thousands of candidate features. The top five of each target are the best of that search, with no correction.

**The narratives add mechanisms the data don't test.** The LLM's insights name Basel III constraints, "Knightian uncertainty" and CTA deleveraging, and write equations, such as a jump-diffusion model. None of these is fitted to the data or tested. They are stories built on feature names. The author notes that the analysis "relied entirely on the quantitative factors feeding it".

**Credit.** The author states that a self-referential node "doesn't necessarily mean" the series drives itself. The author explains the low ranks, and doesn't read them as causes. The idea of a shared graph across macro and market series, built from one model class, is a useful start for #187.

## Use in this repo

**#187: a graph of predictive links, labelled as such.** The post's method can give edges of the form "series A helps predict series B, in this model, over this period". It can't give cause. #187's graph should name each edge's method and keep that distinction in its data. An edge should record its sign, lag, size, method, sample period, error and the number of candidates searched to find it.

**Point-in-time inputs first (#295).** FRED values in the store now carry the time each vintage became known, and `Store.as_of` reads a series as known at a moment. A graph built for a backtest must read every input through it, and the harness's feed must use it too (#302). Monthly and quarterly series enter only from the day after their release, never from the start of their period.

**The causal methods, and what each assumes.**

- **Granger causality and VAR impulse responses** (`time-series-analysis.md`). They test whether the past of A improves the forecast of B. They assume stationarity, linearity and no omitted common driver, and their errors need HAC estimators. Many macro series are persistent, which risks spurious links (#137).
- **PCMCI** (#188) prunes each series' candidate parents, then tests conditional independence with the autocorrelation controlled. It is built for many series, which suits a graph of 33 or more.
- **VAR-LiNGAM** (#311) identifies the order of effects within a period from non-Gaussian shocks, which Granger tests can't. Heavy-tailed returns may suit it.
- **Transfer entropy** (#312) is a model-free, non-linear Granger measure, with surrogate tests for significance.
- **Structural causal models** (#189, Pearl) say which conclusions need which assumptions, and which need an intervention.
- **Natural experiments and event studies** (`event-studies.md`, #154). A dated shock, such as a release surprise, gives the strongest evidence of a direction.

Each method assumes that no unobserved series drives both ends of an edge. With a panel of 33, that assumption is the weakest.

**Mixed frequencies.** Daily prices and monthly macro series can't share a lag grid without care. A monthly series sampled daily repeats one value for a month, which inflates its apparent persistence and can create links. Tests should run at the slowest frequency of the pair, or use a mixed-frequency model.

**Out-of-sample rules before a strategy uses an edge.** The harness (#87) should require that an edge keeps its sign in separate periods, and that it holds in a held-out period. Its strength must survive a correction for the number of candidate edges, as the trial ledger (#7) counts them. The calibration paper (`papers/evaluator-calibration/`) shows how a rule can pass correlated trials with no edge, and graph edges from one panel are highly correlated trials.

**The LLM narratives as hypotheses.** Each insight can become a testable claim, with a sign, a lag and a size. For example, a rise in the dollar index's short-run kurtosis precedes a move in short rates about ten trading days later. Such a claim then goes through the same tests as any edge. As written, the narratives are not evidence.

**A question for the maintainer.** Should the project keep predictive edges and causal edges as two kinds in #187's graph? Should a strategy then be allowed to use only edges that a causal method, or a natural experiment, supports?
