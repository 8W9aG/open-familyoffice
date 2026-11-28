# Literature review

One page per paper or post. Each has its citation, a summary written from the source, and a separate discussion of how this project can or can't use it. The `literature-review` skill gives the procedure and the form of a page. The soundness checklist ([`../soundness.md`](../soundness.md)) draws the pages together.

The statuses:

- **used**: code, a skill or a rule depends on it.
- **planned**: an open issue would use it.
- **not applicable**: reviewed, and the project has no use for it.

## Evaluation: Sharpe inference and overfitting

| Page | Status | Why |
| --- | --- | --- |
| [Backtesting](backtesting-haircut-sharpe.md) (Harvey & Liu, 2015) | planned | Adjusts a Sharpe ratio's p-value for the number of tests, with Bonferroni, Holm or BHY. The adjusted p-value gives a haircut Sharpe ratio. #94 implements it on the trial ledger (#7). |
| [The Deflated Sharpe Ratio](deflated-sharpe-ratio.md) (Bailey & López de Prado, 2014) | used | Deflates the best Sharpe ratio for the number of trials and for non-Normal returns. #8 implements it, and #7 and #89 supply its trial count. |
| [The Probability of Backtest Overfitting](probability-of-backtest-overfitting.md) (Bailey, Borwein, López de Prado & Zhu, 2017) | planned | Estimates how often the best configuration in sample falls below the median out of sample, from the trials' returns alone. #11 implements it, and #7 keeps the returns it needs. |
| [The Sharpe Ratio Efficient Frontier](sharpe-ratio-efficient-frontier.md) (Bailey & López de Prado, 2012) | used | The probabilistic Sharpe ratio and the minimum track record length under non-Normal returns. #8 implements them, and DSR builds on PSR. |
| [Nonparametric Estimation of Expected Shortfall](expected-shortfall.md) (Chen, 2008) | used | The plain average of losses beyond the sample VaR beats a kernel-smoothed one, and its error under dependence comes from a long-run variance. `metrics.cvar` is that estimator, and `metrics.cvar_estimate` adds the error. Its effective sample size is only nα. |
| [Stepwise Multiple Testing as Formalized Data Snooping](stepwise-multiple-testing.md) (Romano & Wolf, 2005) | planned | A stepwise bootstrap that names the strategies that beat a benchmark, with the familywise error controlled. #11 implements its studentized form. |
| [Event Study Testing with Cross-sectional Correlation of Abnormal Returns](event-study-cross-correlation.md) (Kolari & Pynnönen, 2010) | planned | Small correlation between returns on a common date makes pooled tests reject far too often. For 100 firms with ρ̄ = 0.05, a nominal 5% test rejects 42% of the time. Its correction gives #89 a first estimate of independent trials, n/(1 + (n − 1)ρ̄). |
| [Post-Earnings-Announcement Drift: Delayed Price Response or Risk Premium?](post-earnings-drift.md) (Bernard & Thomas, 1989) | planned | Prices drift after earnings surprises for about 60 days, about 4% top less bottom decile. Risk tests explain none of it, and a quarter to two-fifths comes at the next announcement. The drift sits within round-trip costs, which bears on #11 and #9. |
| [How to Use the Sharpe Ratio](how-to-use-the-sharpe-ratio.md) (López de Prado, Lipton & Zoonekynd, 2026) | planned | Revises PSR, MinTRL and DSR for non-Normal AR(1) returns, and adds power, Bayesian false discovery rates and a sequential FDR. #8 must choose between this and the 2012 and 2014 forms. |
| [A Reality Check for Data Snooping, and A Test for Superior Predictive Ability](reality-check-and-spa.md) (White (2000), Hansen, 2005) | planned | Bootstrap tests of whether the best of many strategies beats a benchmark after the whole search. #11 implements Hansen's SPA against buy-and-hold and 1/N. |
| [The Statistics of Sharpe Ratios](statistics-of-sharpe-ratios.md) (Lo, 2002) | used | The standard error of the Sharpe ratio, and the factor η(q) that converts it to a longer horizon under serial correlation. #8 implements them. |
| [Backtest Overfitting in the Machine Learning Era](backtest-overfitting-ml-era.md) (Arian, Norouzi Mobarekeh & Seco, 2024) | planned | Compares k-fold, walk-forward, purged k-fold and CPCV by PBO and DSR on synthetic regime-switching markets. #10 builds the splitters, and #31 studies the purge and embargo. |
| [Interval Estimation for the Sortino Ratio and the Omega Ratio](sortino-omega-intervals.md) (De Capitani, 2011, journal 2014) | used | Asymptotic variances and intervals for Sortino and Omega, for i.i.d. and α-mixing returns. #8 takes its Sortino definition from it, and it is the start of RQ2 (#29). |
| [Performance Measurement in a Downside Risk Framework](sortino-price-downside-risk.md) (Sortino & Price, 1994) | planned | The origin of the Sortino ratio: excess return over a stated MAR, divided by downside deviation. Its downside deviation comes from a fitted lognormal, not the sample estimator, and it gives no errors. #8 must state which version it computes. |
| [All That Glitters Is Not Gold](all-that-glitters.md) (Wiecki, Campbell, Lent & Stauth, 2016) | planned | On 888 Quantopian algorithms, backtest Sharpe ratios barely predict out-of-sample ones, and more backtesting widens the gap. #7 records the search that the paper could only approximate. |
| [What Survives Honest Evaluation? LLM-Driven Strategy Discovery](llm-strategy-honest-evaluation.md) (Gençay, 2026) | planned | An LLM agent's strategies fail a leakage-safe, search-aware evaluation. One ledger entry point, a planted look-ahead oracle, and a held-out interval beside DSR. Bears on #7 and the verdict (#12). |
| [LiveTradeBench](livetradebench.md) (Yu, Li & You, 2025) | planned | 21 LLM agents paper-traded live for 50 days, with no passive baseline. Equal-weight buy-and-hold of the same 15 stocks beat all of them. Bears on RQ5 (#32) and the verdict's benchmark (#12). |
| [Backtesting Strategies Based on Multiple Signals](novy-marx-multiple-signals.md) (Novy-Marx, 2015) | planned | Signing and combining random signals gives large backtest t-statistics. The best k of n signals is as biased as the best of about n^k. #7 must count candidate signals, and #11 can use the k-of-n critical values. |
| [Forking Paths in Financial Economics](forking-paths.md) (Coqueret, 2023) | planned | Spanning every combination of design choices doubles the range of t-statistics that one-at-a-time robustness checks show. #11's sensitivity report should span the grid. The paper's 8.2 path threshold has no null. |
| [Pseudo-Mathematics and Financial Charlatanism](pseudo-mathematics-backtest-overfitting.md) (Bailey, Borwein, López de Prado & Zhu, 2014) | planned | The minimum backtest length for N trials: 45 independent trials need 5 years before the best skill-less Sharpe ratio is expected below 1. A budget check before the backtest, beside DSR. Needs #7's N and #89's independent N. |
| [False (and Missed) Discoveries in Financial Economics](false-and-missed-discoveries.md) (Harvey & Liu, 2020) | planned | A double bootstrap estimates both false and missed discoveries on the actual data. The right t cutoff depends on the data and on the share of true strategies. #11 can test its method on the repo's own trials this way. |
| [The Evaluation and Optimization of Trading Strategies](pardo-evaluation-optimization.md) (Pardo, 2008) | planned | The practitioner's book on walk-forward analysis and on judging the whole optimization profile. Its profile statistics give #11's sensitivity report a design. Its thresholds have no null. |
| [Nonstandard Errors](nonstandard-errors.md) (Menkveld et al., 2024) | planned | 164 teams on the same data and hypotheses disagree by about as much as the standard error, from their analytical choices alone. #11's sensitivity report is the repo's version of the question. |
| [Replicating Anomalies](replicating-anomalies.md) (Hou, Xue & Zhang, 2020) | planned | Under NYSE breakpoints and value weights, most of 452 published anomalies fail, because microcaps drove them. #11 reports how a strategy's result moves with such choices. |
| [A Data Science Solution to the Multiple-Testing Crisis](multiple-testing-clustering.md) (López de Prado, 2019) | planned | Clusters 6,385 logged trials by their correlations and deflates the chosen cluster's Sharpe ratio for the number of clusters. #89 estimates the effective number of trials this way. |
| [Performance Hypothesis Testing with the Sharpe Ratio](sharpe-ratio-difference-test.md) (Ledoit & Wolf, 2008) | planned | A studentized block bootstrap for the difference of two Sharpe ratios, which keeps its size where the usual JKM test over-rejects. #8 implements it. |
| [Maximum Drawdown](maximum-drawdown.md) (Magdon-Ismail & Atiya, 2004) | planned | The expected maximum drawdown of a Brownian motion with drift, and a Calmar ratio normalised for the length of the record. #8 reports drawdown with its period. |
| [A Universal Performance Measure](omega-ratio.md) (Keating & Shadwick, 2002) | planned | The Omega function, the ratio of expected gains to losses around a threshold. At one threshold it is 1 + (mean − r) / E[(r − R)⁺]. #8 reports it with its threshold and an interval. |
| [Does Academic Research Destroy Stock Return Predictability?](post-publication-decay.md) (McLean & Pontiff, 2016) | planned | 97 published predictors earn 26% less out of sample and 58% less after publication, and stronger ones decay more. #12 and #32 use it to set the expected decay of a backtest. |
| [When Do Systematic Strategies Decay?](strategy-decay.md) (Falck, Rej & Thesmar, 2022) | planned | 72 rebuilt U.S. anomalies keep about half their Sharpe ratio after publication. Later, more complex and outlier-sensitive signals decay more. #12 and #32 use it to set the expected decay. |
| [Mutual Fund Incubation](mutual-fund-incubation.md) (Evans, 2010) | planned | Funds trialled privately and opened only if they did well beat other new funds by 3.5% in incubation, and not after. #32 and #7 must keep the strategies that a trial period rejects. |
| [Survivorship and Delisting Bias in Cryptocurrency Markets](crypto-survivorship-bias.md) (Ammann, Burdorf, Liebi & Stöckl, 2022) | planned | A third of coins traded from 2014 to 2021 delisted, most at a total loss. Survivor-only data overstate equal-weighted returns by 62% a year, and the size premium by half. A crypto dataset for #6 must keep the dead coins. |
| [Advances in Financial Machine Learning](advances-in-financial-ml.md) (López de Prado, 2018) | planned | The book source for purged and embargoed k-fold, CPCV, the backtest statistics and strategy risk. #10 and #31 build the splitters and the embargo, and #8 and #11 use the statistics. Its strategy-risk code mis-states the spread of p. |
| [Evidence-Based Technical Analysis](evidence-based-technical-analysis.md) (Aronson, 2006) | planned | 6,402 technical rules on the S&P 500: about 320 pass an uncorrected 5% test, and none passes the Reality Check or a permutation test. #11 tests the best strategy against the best-of-N null, and #7 keeps every rule's returns. |
| [When Genius Failed](when-genius-failed.md) (Lowenstein, 2000) | planned | The case study of LTCM, whose four-year record passed the usual metrics before it lost $4.5 billion in 1998. Its losses came from leverage, size and one shared risk that the record never sampled. #219 adds a stress report, and #8 and #32 use it. |
| [Quantitative Momentum](quantitative-momentum.md) (Gray & Vogel, 2016) | planned | A fully specified 12-1 momentum system with a smoothness filter and quarter-end rebalancing, 15.80% a year net over 1927–2014. The enhancements were chosen on the same sample and add an insignificant alpha. A candidate first strategy for #87, and a test case for #7 and #11. |
| [Data-Driven Science and Engineering](data-driven-science-engineering.md) (Brunton & Kutz, 2019) | planned | A textbook of SVD, sparse regression, model selection, clustering and DMD. Its cross-validation assumes independent samples, which #10 must not. #7, #25 and #89 use it. |
| [The Accuracy of CSCV's Probability of Backtest Overfitting](cscv-accuracy.md) (Bailey, Borwein, López de Prado & Zhu, appendices) | planned | How close CSCV's PBO is to the truth on simulated trials: near in absolute terms, but up to 82% high where a real edge sits. #11 and #12 use it for PBO's error and level. |
| [Time Series Analysis, from Its Open Sources](time-series-analysis.md) (Hamilton, Newey & West, and Engle) | planned | In place of Hamilton's book: HAC standard errors, GARCH and Markov regime switching. Every metric's error needs a HAC estimator, and a regime signal must be filtered, never smoothed. #8, #10, #29 and #31 use it. |
| [The Laws of Trading](laws-of-trading.md) (Lebron, 2019) | planned | A practitioner's rules: state the edge and the risk it is paid for, expect adverse selection in fills, and count costs a backtest can't see. #7, #9 and #12 use it. |
| [Quantitative Portfolio Management](quantitative-portfolio-management.md) (Isichenko, 2021) | planned | A stat-arb practitioner's process: point-in-time data, impact fitted from one's own orders, capacity, and forecasts judged without simulating pnl. #7, #9, #25 and #87 use it. |
| [Thinking, Fast and Slow](thinking-fast-and-slow.md) (Kahneman, 2011) | planned | The biases of whoever judges a backtest, and the remedies: base rates, regression toward them, fixed rubrics and the premortem. Marks which of its studies later failed. #11, #12 and #32 use it. |
| [Optimal Versus Naive Diversification](optimal-versus-naive-diversification.md) (DeMiguel, Garlappi & Uppal, 2009) | planned | Optimised portfolios rarely beat 1/N out of sample on ten years of data, and turn over far more. The reason 1/N is a benchmark in `docs/soundness.md` M7. #261 builds it on the strategy's own times. |
| [skfolio: Portfolio Optimization in Python](skfolio.md) (Delatte, Nicolini & Manzi, 2026) | planned | A scikit-learn library for portfolio optimisation, with purged splitters, a deflated Sharpe ratio and naive baselines. Its splitters default to no purge, its Sortino's target is the mean, and no measure has an error, so the project keeps its own. #332 takes its inverse-volatility baseline. |
| [A Machine Learning Approach to Regime Modeling](regime-modeling-gmm.md) (Botte & Bao, 2021) | planned | A Gaussian mixture finds four market conditions in 17 factors since 1971, but labels history in sample. Spells last about nine days, persistence the model never fitted. #328 fits one on past public data for stress tests by condition. |
| [scikit-rmt](scikit-rmt.md) (Santorum Varela, 2021) | not applicable | Random matrix ensembles, spectral laws and an MRI denoiser. Its pins (NumPy ≤ 1.26.4, SciPy ≤ 1.12) don't fit the project. The Marchenko–Pastur edge already lives in `independence.noise_edge`, and the calibration (#307) showed the edge counts factors, not trials. |
| [PyMC](pymc.md) (Abril-Pla et al., 2023) | not applicable | Bayesian models compiled through PyTensor and sampled by NUTS. The project's metrics already carry errors from closed forms and a bootstrap. PyMC would earn an optional extra only for shrinkage across trials or a posterior check of paper against backtest. |

## Forecasts, calibration and scoring

| Page | Status | Why |
| --- | --- | --- |
| [Strictly Proper Scoring Rules, Prediction, and Estimation](proper-scoring-rules.md) (Gneiting & Raftery, 2007) | used | Which scores reward an honest probability forecast: Brier, logarithmic, CRPS, quantile and interval scores, and why skill scores and hit rates mislead. #109 scores the probabilities of betting and prediction-market strategies. |
| [Beating the Bookies with Their Own Numbers](beating-the-bookies.md) (Kaunitz, Zhong & Kreiner, 2017) | planned | A football betting rule against the bookmakers' consensus, through backtest, paper trading and real money until accounts were limited. Its 672 live bets give p = 0.089. #32 and #33 use it. |
| [Machine Learning for Sports Betting: Accuracy or Calibration?](calibration-sports-betting.md) (Walsh & Joshi, 2024) | planned | NBA models chosen by calibration beat those chosen by accuracy over one season. Its "Kelly" stake formula ignores the odds, and its fixed-stake yield is 3.2% ± 4.1%. Bears on #8 and RQ6 (#33). |
| [Optimal Betting under Parameter Uncertainty](kelly-parameter-uncertainty.md) (Baker & McHale, 2013) | planned | Full Kelly on an estimated probability overbets, and a shrinkage factor fixes it in theory. In its own tests half-Kelly did as well or better. Bears on #8 and #74. |
| [Efficiency of Online Football Betting Markets](football-betting-efficiency.md) (Angelini & De Angelis, 2019) | planned | A forecast-error regression tests whether bookmaker odds are calibrated, across 11 leagues. Its "profitable" strategies have t-statistics of 0.2 to 1.4, and only one slope survives a Bonferroni correction. Bears on #11 and RQ6 (#33). |
| [Makers and Takers: The Economics of the Kalshi Prediction Market](kalshi-makers-takers.md) (Bürgi, Deng & Whelan, 2025) | planned | Kalshi's prices show a favourite–longshot bias, and Takers lose far more than Makers. Gives #9 the exact fee schedule and the case for an explicit fill type. Its −31% and −12% are per-contract averages, not losses per dollar. |
| [Pitfalls in Evaluating Language Model Forecasters](llm-forecaster-pitfalls.md) (Paleka, Goel, Geiping & Tramèr, 2025) | planned | How backtests of language-model forecasters leak the future through question choice, search and knowledge cutoffs, and how to score them. #12 and #32 use it. |
| [Optimal Sports Betting Strategies in Practice](sports-betting-strategies.md) (Uhrín, Šourek, Hubáček & Železný, 2021) | planned | Kelly, maximum Sharpe and their fractional, capped, drawdown and worst-case forms on three sports. Full Kelly ruins every run when the model trails the market, and fractional Kelly works best. #11 and #12 use it. |
| [The Good and Bad Properties of the Kelly Criterion](kelly-criterion.md) (MacLean, Thorp & Ziemba, 2010) | planned | Kelly maximises long-run growth with known odds, but its bets can be huge, and twice Kelly grows at only the risk-free rate. A strategy's staking rule and the verdict (#12) use it. |
| [Do Prediction Markets Produce Well-Calibrated Probability Forecasts?](prediction-market-calibration.md) (Page & Clemen, 2013) | planned | Intrade prices underprice favourites and overprice longshots far from resolution, because traders won't lock up capital. #109, #8 and #9 use it. |
| [Decomposing Crowd Wisdom: Calibration in Prediction Markets](crowd-wisdom-calibration.md) (Le, 2026) | planned | On Kalshi and Polymarket, calibration varies by domain, horizon and trade size, and political prices are compressed toward 50%. About half the slope variation is noise once errors cluster by event. Gives #8 a calibration slope to report. |
| [Explaining the Favorite–Long Shot Bias](favourite-longshot-bias.md) (Snowberg & Wolfers, 2010) | planned | On 6.4 million U.S. horse starts, misjudged probabilities explain why odds overprice longshots better than a taste for risk does. #109 and #11 use it. |
| [Psychological Strategies for Winning a Geopolitical Forecasting Tournament](forecasting-tournament.md) (Mellers et al., 2014) | planned | Training, teams and elite teams improved Brier-scored forecasts, through both calibration and resolution. #8 and #109 use its scoring and its out-of-sample test of skill. |
| [Practical Guide to Applied Conformal Prediction in Python](conformal-prediction.md) (Manokhin, 2023) | planned | Prediction intervals and calibrated probabilities with a coverage guarantee, which needs exchangeable data. Returns aren't, so coverage must be tested by period. #10, #87 and #109 use it. |
| [Forecasting of Stock Prices Using Machine Learning Models](ml-stock-price-forecasting.md) (Wong et al., 2023) | not applicable | Four ML models forecast Tesla's price level every 15 minutes, with no random-walk baseline. The last close does as well or better (2.79% MAPE at one day, against 3.7%). A worked example of why forecasts must beat a random walk on `scoring.compare`. |
| [Uncertainty in Gradient Boosting via Ensembles](catboost-uncertainty.md) (Malinin, Prokhorenkova & Ustimenko, 2021) | not applicable | CatBoost's knowledge uncertainty. True ensembles flag out-of-domain inputs well, but the cheap virtual ensemble is at or below chance on four of eight regression datasets. A return forecast would need true ensembles, tested on the project's own shifts. |
| [Darts](darts.md) (Herzen et al., 2022) | not applicable | One interface over classical, tree and deep forecasting models, with a walk-forward that retrains by default. It trusts the user on which covariates were known when, and on what a pre-trained model saw. The page gives a leakage checklist. |

## Event-driven strategies

| Page | Status | Why |
| --- | --- | --- |
| [Event Studies in Economics and Finance](event-studies.md) (MacKinlay, 1997) | planned | The standard method for abnormal returns around an event, their tests, and the number of events needed to detect an effect. #8, #11 and #87 use it for event-driven strategies. |
| [Characteristics of Risk and Return in Risk Arbitrage](merger-arbitrage-risk.md) (Mitchell & Pulvino, 2001) | planned | Merger arbitrage loses in market crashes, like a short index put. After costs and position limits its excess return is about 4% a year. #8 and #9 use it. |
| [BioPharmCatalyst, and Returns around Biotech Catalysts](biopharmcatalyst.md) (BioPharmCatalyst, read 2026) | not applicable | The site renders only in a browser, so it stays unread. openFDA records approvals almost alone, and ClinicalTrials.gov keeps no past versions in its API. Three studies find large moves on the day, but no strategy tested after costs. |

## Crypto market data

| Page | Status | Why |
| --- | --- | --- |
| [Crypto Wash Trading](crypto-wash-trading.md) (Cong, Li, Tang & Yang, 2023) | planned | About 70% of the volume that unregulated crypto exchanges reported in 2019 was wash trading, and their prices moved with it. #6 and #9 use it for crypto data and costs. |

## Data sources and point-in-time data

| Page | Status | Why |
| --- | --- | --- |
| [The FRED API, and Reading FRED Point in Time](fred-api-point-in-time.md) (Federal Reserve Bank of St. Louis, read 2026) | used | The API returns today's vintage by default. Its real-time parameters give each value as known on a past date. The tick's fetcher reads the latest revision and dates it by period, which #295 fixes. |
| [statsmodels: Econometric and Statistical Modeling with Python](statsmodels.md) (Seabold & Perktold, 2010) | planned | The standard Python econometrics library: HAC errors, unit roots, VAR and Granger tests, regime switching and diagnostics. It has no block bootstrap, DSR, PBO or StepM, so the evaluator keeps its own. #315 proposes it as an optional extra, with guards against its full-sample fits. |
| [Alpha Vantage: a Market-Data API](alpha-vantage.md) (Alpha Vantage, read 2026) | not applicable | Raw prices, splits, dividends, listings and options history. Its terms grant personal use only, which a public site likely exceeds. The free key gives 100 days of bars. Its delisted list misses Lehman and Bear Stearns. Don't subscribe now. |
| [Finnhub: a Market, Fundamental and Alternative-Data API](finnhub.md) (Finnhub, read 2026) | not applicable | Its terms forbid sharing "derived results" without written approval, and require deleting data when a subscription ends. Most useful endpoints are premium. Its supply-chain links have no dates, and historical constituents are undocumented. |
| [Truflation: a Daily US Inflation Index](truflation.md) (Truflation, 2026) | not applicable | Its licence is for internal use, with no free tier. Its history before it went live is back-cast. Its "lead" over CPI comes from correlations of levels, with CPI dated by its release, so the lead may be publication delay. |
| [LunarCrush: social data for crypto and stocks](lunarcrush.md) (LunarCrush, read 2026) | planned | A paid source of social attention and sentiment, hourly since 2020. Its history isn't shown to be point-in-time, engagements grow after their hour, and its Galaxy Score and AltRank contain the price. Only data the tick collects can be trusted, from raw counts. |

## Causality and the dependency graph

| Page | Status | Why |
| --- | --- | --- |
| [Economic Causality](economic-causality.md) (Sackfield, 2026) | planned | The maintainer's post: a panel of gradient-boosted trees whose feature importances, drawn as a graph, are read as what drives what. Importance is predictive use, not cause, and the post has no out-of-sample test. #187's graph should label its edges, and #188, #189, #311 and #312 hold the causal methods. |
| [Detecting and Quantifying Causal Associations in Large Nonlinear Time Series Datasets](pcmci.md) (Runge, Nowack, Kretschmer, Flaxman & Sejdinovic, 2019) | planned | PCMCI tests each lagged link given the other series' pasts. It kept false positives near 5% where Granger tests lost power, in simulations that meet its assumptions. Markets break them: hidden drivers, trends, same-day effects. #187 should prefer LPCMCI and count the search. |

## Trading costs and tax

| Page | Status | Why |
| --- | --- | --- |
| [A Taxonomy of Anomalies and Their Trading Costs](trading-costs-anomalies.md) (Novy-Marx & Velikov, 2016) | planned | Effective spreads cut most anomalies with over 50% monthly turnover to nothing, and a buy/hold spread cuts costs by 42%. The cost model (#9) needs a spread per stock, which #255 adds. |
| [An Empirical Evaluation of Tax-Loss-Harvesting Alpha](tax-loss-harvesting.md) (Chaudhuri, Burnham & Lo, 2020) | planned | Harvesting losses added about 1.10% a year after tax on the 500 largest US stocks. It was 0.85% with the wash-sale rule, and 0.57% to 2.29% by period. An after-tax result (#87) must use a benchmark taxed the same way. |

## Bonds, FX and commodities

| Page | Status | Why |
| --- | --- | --- |
| [Carry](carry.md) (Koijen, Moskowitz, Pedersen & Vrugt, 2018) | planned | Carry, the return if prices stay unchanged, predicts returns in bonds, currencies, commodities and equity futures. A global carry factor had a Sharpe ratio of 1.10 before costs. No costs are charged, and its weights use the whole sample. It sets how the harness rolls futures (#221, #133). |

## Market power

| Page | Status | Why |
| --- | --- | --- |
| [Chokepoint Capitalism](chokepoint-capitalism.md) (Giblin & Doctorow, 2022) | not applicable | Case studies of firms that sit between creators and buyers and take the value. No measure or test the repo can run. It warns that venues change terms after lock-in (#9), and that a qualitative screen needs dates (#87). |
