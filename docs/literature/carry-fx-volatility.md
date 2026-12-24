# Carry Trades and Global Foreign Exchange Volatility

**Citation.** Lukas Menkhoff (Leibniz Universität Hannover), Lucio Sarno (Cass Business School, City University London, and CEPR), Maik Schmeling (Hannover) and Andreas Schrimpf (Aarhus University and CREATES). "Carry trades and global foreign exchange volatility". *Journal of Finance* 67(2), 2012, pp. 681–718. [doi.org/10.1111/j.1540-6261.2012.01728.x](https://doi.org/10.1111/j.1540-6261.2012.01728.x). The journal details come from Crossref. The accepted revision of February 2011 is in [City's open repository](https://openaccess.city.ac.uk/id/eprint/3391/). Spot and forward rates come from BBI and Reuters through Datastream, and currency options from JP Morgan. No code or data is shared.

**Status.** **Planned.** #87's harness could run an FX carry strategy, but the registry has only two FX pairs and no foreign short rates. Issue #656 would register the data that the strategy needs. No code in the repo uses the paper yet.

**Read.** Read on 2026-11-29 from the accepted revision in City's repository, 56 pages, which may differ from the published version. I extracted its text. I read the introduction, the data and portfolio sections, Table I in full, the volatility proxy, and the section on peso problems. I read the pricing tests and the robustness sections only in part, and I didn't see the figures or the Internet Appendix.

## Summary

**Claim.** High-interest currencies earn more than low-interest ones because they lose when global FX volatility rises unexpectedly, and low-interest currencies then gain. A single factor, innovations in global FX volatility, explains "more than 90%" of the spread in returns across five carry portfolios.

**Method.**

- **Data.** Spot and 1-month forward rates against the US dollar for 48 currencies, November 1983 to August 2009, and a subsample of 15 developed currencies. Returns are monthly, from daily data.
- **Portfolios.** At the end of each month, currencies are sorted on their forward discount into five equal-weighted portfolios. Covered interest parity makes this the same as sorting on interest differentials against the US. The carry trade, H/L, is long portfolio 5 and short portfolio 1.
- **Costs.** Bid-ask spreads are charged when a currency enters or leaves a portfolio. Turnover is about 30% a month.
- **The factor.** Global FX volatility is the average absolute daily return across currencies, averaged over the month. Its innovations are the residuals of an AR(1) fitted on the full sample.
- **Tests.** Cross-sectional asset pricing with GMM and Fama–MacBeth, a factor-mimicking portfolio, portfolios sorted on each currency's volatility beta, and checks for peso problems and liquidity.

**Findings, as the source reports them.** Net of bid-ask spreads, December 1983 to August 2009 (Table I).

| Setting | Number | Value |
| --- | --- | --- |
| H/L, all 48 currencies | mean a year, t-statistic | 7.23%, 3.13 |
| H/L, all 48 currencies | volatility, Sharpe ratio | 9.81%, 0.74 |
| H/L, all 48 currencies | skewness, kurtosis | −1.03, 4.79 |
| H/L, all 48 currencies | first-order autocorrelation | 0.18 |
| H/L, 15 developed currencies | mean a year, Sharpe ratio | 5.72%, 0.56 |
| H/L, 15 developed currencies | skewness, kurtosis | −0.92, 5.76 |
| Portfolio 1 to portfolio 5, all currencies | mean a year | −1.46% to 5.76% |
| DOL, the average of all five portfolios | mean a year | 2.01% |
| The volatility factor | cross-sectional R² | "more than 90%" |
| Factor-mimicking portfolio | mean a year | −1.28% |
| Sorted on volatility beta, 36-month window | spread from portfolio 1 to 5 | over 4% a year |

## Where the claims go beyond the evidence

**The factor uses the full sample.** The volatility innovations are AR(1) residuals fitted on all 26 years. The authors say this "requires estimation on the full sample, preventing pure out-of-sample tests". They show that simple first differences give much the same result.

**Few crises carry the result.** The price of volatility risk is small, −0.07% per unit of beta. The authors say that "a few more large volatility innovations may suffice to wipe out the negative risk premium". They winsorize the factor and use Empirical Likelihood, and the result holds. But a sample of 26 years has only a few volatility spikes, such as 1998 and 2008.

**Five test portfolios.** An R² of over 90% across five portfolios is a fit of five points. The sort on interest rates already orders the returns, so a factor that loads on that sort fits them well. The authors add other test assets, such as momentum and equity portfolios, which helps.

**Costs are quoted spreads.** The spreads are indicative quotes from Datastream. The authors note that such spreads "are not large enough to wipe out" carry returns. Crisis spreads are much wider (`fx-liquidity.md`).

**Credit.** The authors state the full-sample estimate and the peso problem themselves, and test both. They charge costs, report skewness and kurtosis, and give a developed-currency subsample.

## Use in this repo

**The premium and the risk (point 1).** The paper's carry return isn't free money. It pays for losses when global FX volatility jumps, which happens in a crisis. That is a crash risk shared with equities, so carry would join the pool as a strategy that loses with the others. The crash tests (`open_familyoffice/evaluation/crash.py`) measure this: the strategy's return in the pool's worst 5% of periods, and the change in the pool's CVaR at 5% (M10).

**The skew, and how the metrics judge it (point 2).** H/L has a skewness of −1.03 and a kurtosis of 4.79. The metrics treat that in different ways:

- **The Sharpe ratio** (M1) sees only the mean and volatility, so 0.74 overstates a strategy with a fat left tail.
- **The Sortino ratio** (M3) charges only the downside, so it ranks a strategy with negative skew lower than the Sharpe ratio does.
- **CVaR at 5%** (M10) measures the mean of the worst months, which is the risk the paper prices.
- **The minimum track record** (`metrics.min_track_record`) uses skewness and kurtosis. So it asks for a longer record for a carry strategy than for a symmetric one with the same Sharpe ratio.

The autocorrelation of 0.18 also matters. My own calculation with Lo's (2002) correction gives an annual Sharpe ratio near 0.63, not 0.74. It assumes that the autocorrelation decays geometrically, and it isn't in the paper.

**The data the repo needs (point 3).** The paper needs spot and 1-month forward rates for many currencies. The registry has two FX pairs from Yahoo (EURUSD, USDJPY), and FRED is registered for FEDFUNDS and the broad dollar index (DTWEXBGS). FRED also publishes daily spot rates against the dollar for about 20 currencies, and OECD short rates by country, monthly. With covered interest parity, a forward discount is close to the interest differential, so spot rates and short rates could stand in for forwards. Three limits apply:

- **Breadth.** FRED's spot rates cover mostly developed currencies, close to the paper's 15, where the Sharpe ratio is 0.56.
- **Timing.** OECD's monthly rates may be averages of the month, and they may be revised. A point-in-time signal needs the rate known at the month's end.
- **Covered parity.** It failed in 2008 and after, so a differential of short rates isn't the forward discount then.

Issue #656 would register the spot rates and short rates, and check them against the two Yahoo pairs.

**Against `carry.md` and `fx-liquidity.md` (point 4).** Koijen et al. define carry for every asset class, and find a skewness of −0.68 for currency carry. This paper agrees and names the risk: global FX volatility. `fx-liquidity.md` adds the cost side. Spreads widen about twentyfold in a crisis, which is when carry loses. A carry backtest that charges average quoted spreads, as this paper does, understates the cost of its worst months.

**A first strategy (#87).** The rule is simple enough for a strategy unit:

- **Signal:** each currency's short rate less the US rate, known at the month's end.
- **Universe:** the developed currencies that FRED covers.
- **Positions:** long the top third and short the bottom third, equal-weighted, rebalanced monthly. With about 10 currencies, five portfolios hold two each, so thirds are a choice, and a trial (#7).
- **Costs:** a spread by pair, from the FX venue that #9 would add.
