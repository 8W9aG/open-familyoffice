# Empirical Asset Pricing via Machine Learning

**Citation.** Shihao Gu and Dacheng Xiu (University of Chicago Booth School of Business), and Bryan Kelly (Yale School of Management and NBER). "Empirical asset pricing via machine learning". *Review of Financial Studies* 33(5), 2020, pp. 2223–2273. [doi.org/10.1093/rfs/hhaa009](https://doi.org/10.1093/rfs/hhaa009). The journal details come from Crossref. The open version is [NBER working paper w25398](https://www.nber.org/papers/w25398), December 2018, revised September 2019. NBER notes that "at least one co-author has disclosed a financial relationship of potential relevance". Returns come from CRSP, characteristics are built from CRSP and Compustat, and the macro predictors follow Welch and Goyal (2008). No code is shared with the paper.

**Status.** **Planned.** A stock-level version needs a panel of stock characteristics, which the registry doesn't have. `jkp-replication-crisis.md` asks the maintainer whether to register the free JKP factor returns, which would allow a smaller, factor-level version. No code in the repo uses the paper yet.

**Read.** Read on 2026-11-29 from the NBER working paper, revised September 2019, 80 pages with tables and appendix. The published version is paywalled, so its text may differ. I extracted the text. I read the introduction, the data and sample split, and the stock-level and portfolio results. I read Tables 1 and 8 in the source's own figures. I read the model descriptions in Section 1 only in part. I didn't see the figures or the simulation appendix.

## Summary

**Claim.** Trees and neural networks forecast US stock returns better than linear models, out of sample. They do so through nonlinear interactions between predictors. A long-short portfolio on neural-network forecasts has about twice the Sharpe ratio of one on a three-characteristic linear model. All methods agree that the main signals are price trends, liquidity and volatility.

**Method.**

- **Data.** Monthly returns of almost 30,000 US stocks from March 1957 to December 2016, over 6,200 a month on average. No filter on price, share code or industry. 94 stock characteristics, ranked each month to [−1, 1], 74 industry dummies and 8 macro predictors. Stock characteristics times macro predictors give about 900 covariates.
- **Sample split.** Training 1957 to 1974, validation 1975 to 1986 to tune each model's settings, and a test period of 1987 to 2016. The training window grows and the models are refitted once a year.
- **Models.**
  - linear: OLS on all covariates, and OLS on 3 characteristics (size, book-to-market, momentum).
  - penalised and reduced: elastic net, a generalised linear model, partial least squares, and principal components regression.
  - nonlinear: random forest, gradient-boosted trees, and neural networks with 1 to 5 hidden layers.

  The networks average over several random seeds.
- **Measures.** Out-of-sample R² against a forecast of zero, Diebold–Mariano tests between models, and decile long-short portfolios, equal- and value-weighted, rebalanced monthly.

**Findings, as the source reports them.** Out of sample, 1987 to 2016.

| Setting | Number | Value |
| --- | --- | --- |
| Monthly stock-level R², all stocks (Table 1) | OLS on all covariates, NN3 | −3.46%, 0.40% |
| Monthly stock-level R², top 1,000 stocks | OLS-3, NN3 | 0.31%, 0.70% |
| Bottom-up S&P 500 forecast | monthly R², trees and networks | 1.08% to 1.80% |
| S&P 500 timing from NN forecasts | Sharpe ratio, against buy and hold | 0.77, against 0.51 |
| Decile long-short, NN4, value-weighted | annual Sharpe ratio | 1.35 |
| Decile long-short, NN4, equal-weighted | annual Sharpe ratio | 2.45 |
| The same, without stocks below NYSE's 20th size percentile | annual Sharpe ratio | 1.69 |
| Decile long-short, OLS-3 | Sharpe ratio, value- and equal-weighted | 0.61, 0.83 |
| NN4, value-weighted (Table 8) | mean return, FF5+momentum alpha, a month | 2.26%, 1.76% |
| NN4, value-weighted | turnover a month | 126.81% |
| NN4, value-weighted | maximum drawdown | 51.78% |

## Where the claims go beyond the evidence

**Many models, one test period.** The paper runs 13 models on one test period, 1987 to 2016. Each family is tuned on the validation years, and each network averages several seeds. The authors compare models pairwise with Diebold–Mariano tests, but they don't correct the best model's Sharpe ratio for the number of models tried. The headline 1.35 is NN4, the best of five network depths.

**No trading costs.** The portfolios charge nothing, although the network strategies turn over 113% to 127% of the book a month. The authors note only that value-weighted portfolios "are less sensitive to trading cost considerations".

**The equal-weighted results lean on small stocks.** Dropping stocks below NYSE's 20th size percentile cuts the equal-weighted Sharpe ratio from 2.45 to 1.69. The value-weighted 1.35 is the fairer number, and the gains in R² are larger for the largest 1,000 stocks.

**One country and one sample.** US stocks only, with the test period after the validation period. The characteristics are taken from the published literature, which was itself found on these data. So part of the forecasts' power was found in sample by earlier papers.

**Credit.** The authors keep the test period apart from tuning, refit each year without using the test data, and report results without micro-caps and by size. They show the linear OLS on all covariates fails badly, which is a fair baseline.

## Use in this repo

**Where the gain comes from (point 1).** The gain over linear models is real in this paper's test period, and larger for big stocks. The signals that matter are momentum, short-term reversal, size, dollar volume, bid-ask spread and volatility. These are cheap to compute from prices and volume, but several of them, such as short-term reversal, need a high turnover to trade.

**Models and tuning as trials (point 2, #7).** For the deflated Sharpe ratio (`deflated-sharpe-ratio.md`), the number of trials is at least the 13 models, and the tuning grid and seeds of each add more. If the repo tried this set, the best model's Sharpe ratio would be deflated for all of them, not only the five networks. The validation split helps, but it tunes within a family, not across families. The comparison across families is made on the test period, so the choice of NN4 counts as a trial there.

**What is left after costs (point 3).** `trading-costs-anomalies.md` (#24) finds that strategies turning over more than about half their book a month rarely survive costs. It puts the cost of high-turnover strategies at "always" over 1% a month. NN4's value-weighted alpha is 1.76% a month at a turnover of 127%. By that rule, costs would take a large part of it. My own rough estimate, at 1% a month, leaves about 0.8% a month, before short-sale fees. That is my calculation, not the paper's. I haven't read the later work that the issue mentions, which finds the gain in small, costly stocks, so this page doesn't rely on it.

**A smaller version here (point 4).** The registry has 34 tickers and no panel of stock characteristics, so the stock-level model can't run here. Two smaller versions are possible:

- **On factors:** a model that forecasts the returns of many factor portfolios, if the JKP factor returns are registered. That is the question already open in `jkp-replication-crisis.md`.
- **On ETFs:** the same signals, momentum, reversal and volatility, on the registry's ETFs. With about a dozen assets, nonlinear models have little to fit, and the paper's gains came from thousands of stocks.

Neither is worth building before the cost model has stock spreads, which `trading-costs-anomalies.md` notes it lacks (#9). Turnover sets the result.
