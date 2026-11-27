# Survivorship and Delisting Bias in Cryptocurrency Markets

**Citation.** Manuel Ammann, Tom Burdorf and Luca J. Liebi (University of St. Gallen, Swiss Institute of Banking and Finance), and Sebastian Stöckl (University of Liechtenstein). "Survivorship and Delisting Bias in Cryptocurrency Markets." Working paper, 28 November 2022, on the University of St. Gallen's repository ([alexandria.unisg.ch](https://www.alexandria.unisg.ch/handle/20.500.14171/108037)). The repository marks it as not refereed, and I found no journal version. The prices come from CoinMarketCap's API. Volunteers and paid freelancers collected the delisting returns by hand. The paper releases no code or data, and states no funding.

**Status.** **Planned.** #6 builds the dataset registry, and a crypto dataset must keep delisted coins with their delisting returns. #11 tests strategies, and this paper shows how a survivor-only sample inflates a crypto premium. No code in the repo uses it yet.

**Read.** Read on 2026-11-27 from the repository's PDF, 48 pages. Its MD5 matches the one on the record. I read all of it in the authors' own words, with Tables I to XI and A1 to A6. I saw Figures 1 to 10 and A1 to A3 as charts, and took only the numbers that the text or the labels state. I recomputed the annualised bias, the delisting shares, the attrition and mortality rates, and the size-premium inflation.

## Summary

**Claim.** A third of the coins traded from 2014 to 2021 left the market, most at a total loss. A sample of survivors only overstates the equal-weighted return by 62% a year, and the value-weighted return by under 1%. The size premium survives the correction, but a survivor-only sample overstates it by half.

**Method.**

- **The data.** Daily data from CoinMarketCap's API for every coin listed from 7 January 2014 to 28 December 2021, 417 weeks. The filters drop untracked coins, stablecoins, leveraged tokens, trading sets, coins with no volume, and two coins with impossible prices. That leaves 3,904 coins, of which CoinMarketCap delisted 1,222.
- **Delisting returns.** At least three people classified each delisted coin's reason from forums and other sites. The reasons are abandonment, swap, CoinMarketCap's own decision, scam, technical failure, and unknown. Abandonment, scam, technical failure and unknown get −100%. Swaps and CoinMarketCap delistings get the price on other venues over the next 30 days, or 0% when there is none.
- **The bias.** The mean weekly return of a portfolio of survivors less that of all coins, value- and equal-weighted. Weeks run Tuesday to Tuesday.
- **The premia.** Weekly quintile sorts on size, one-week momentum and market beta, for all coins and for survivors. Then a sample-building test: add survivors by final market cap, largest first, then delisted coins, and recompute the premium each step. Table XI adds sorts on longer momentum, value at risk, illiquidity and volatility.
- **Who delists.** Logistic regressions of a delisting dummy on age, lagged return, size and log volume.

**Findings, as the source reports them.**

| Setting | Number | Value |
| --- | --- | --- |
| All coins, 2014 to 2021 | coins, and coins delisted | 3,904 and 1,222 |
| Delisted coins | share at −100% | 76.3% (932 coins) |
| Table V, value-weighted | weekly return: all coins, survivors | 1.402% and 1.419% |
| The same, equal-weighted | the same | 1.595% and 2.53% |
| The same | annualised bias: value- and equal-weighted | 0.93% and 62.19% |
| Table IV, coins alive at the end of 2014 | share delisted by the end of 2021 | 75.15% |
| Table A2, 2018 against 2020 and 2021 | attrition rate | 32.44% against 0.46% and 0.23% |
| Table VII, value-weighted size premium | weekly: all coins, survivors | 1.89% (t = 4.75) and 2.84% (t = 5.79) |
| Figure 5, largest 1,700 survivors | weekly size premium | 3.38% |
| Table VIII, one-week momentum, value-weighted | weekly: all coins, survivors | 0.13% (t = 0.13) and 0.78% (t = 0.77) |
| The same, equal-weighted, all coins | weekly winners less losers | −11.46% (t = −32.91) |
| Figure 7, largest 100 survivors | weekly one-week momentum premium | 2.51% |
| Table XI, two- and four-week momentum | weekly winners less losers | 2.87% and 2.52% |
| Table VI, full model | Nagelkerke R² | 0.570 |

My checks agree with most of the text. A weekly bias of 0.934% compounds to 62.2% over 52 weeks, and 0.018% to 0.94%. The size premium is 2.84/1.89 = 1.503 times larger in survivors. The attrition and mortality rates in Tables A2 and IV recompute, and the dissolutions sum to 1,222. Half of the delisted coins (50.7%) delisted within 60 weeks of listing.

## Where the claims go beyond the evidence

**The delisting returns rest on hand-made rules.** A swap or a CoinMarketCap delisting with no later price gets 0%, which the authors call "careful". An unknown reason gets −100%. The paper doesn't test how the bias changes under other rules.

**The 62% is a difference of means, compounded.** It compounds the gap between two mean weekly returns. That gap comes mostly from small coins that an equal-weighted portfolio holds in equal amounts. Nobody could trade such a portfolio, and the paper charges no costs.

**The return screens shape the tails.** The summary statistics trim weekly returns at the 99% level. The dynamic screens set returns over 1,000% to missing or to zero. These screens remove some of the largest gains and losses, and the paper doesn't test their effect on the bias.

**Many sorts, no correction.** The paper tests size, momentum at seven horizons, beta, value at risk, illiquidity and volatility, in two weightings and two samples. It gives plain t-statistics, with no correction for the number of tests. It doesn't say whether the standard errors allow for autocorrelation.

**The extreme reversal needs a check.** An equal-weighted one-week reversal of 11.46% a week, with t = −32.91, is very large. Stale or bad prices in tiny coins can make such a reversal. The paper doesn't test for it.

**One data source.** All prices come from CoinMarketCap's volume-weighted average across venues. This is not the price at which one exchange fills an order.

**Inconsistencies in the text.**

- The introduction and Section III.A say 39.5% of coins delisted. 1,222 of 3,904 is 31.3%, and Section III.C gives 31%.
- Section III.B calls the crypto delisting return "much lower" than the Nasdaq's −55%, then "much higher". It is −77.8%, a larger loss.
- Table A2's note averages "across the seven years". The average of 14.65% is over eight years, with 2014 at zero.
- Section V.B calls the one-week momentum horizon "one-year".
- Section V.D refers to "Sec. 7" for the one-week momentum result. The paper has no Section 7 with that result.
- Section V.A gives Liebi (2022) a size premium of 6.53% and Liu, Tsyvinski and Wu (2022) 3.4%. Section II and Figure 2 give 6.83% and 5.8%.
- Section V.D gives the four-week momentum spread as 2.43% a week. Table XI gives 2.52%, and 2.43% is its alpha.
- Section IV.B reads the marginal effect on log volume as the effect of a 1% rise in volume. It is the effect of a one-unit rise in the log, a rise of about 172%. The text also reports the age effect as both 0.11% and 1.1% for ten weeks.

**Credit.** The authors collected delisting returns for every delisted coin, with three people on each. They report both weightings, and show that the value-weighted bias is small. They show that their own one-week momentum result conflicts with earlier studies, and they explain the conflict.

## Use in this repo

**#6: a crypto dataset must keep the dead coins.** CoinMarketCap's site shows only listed coins, and its API is the paper's route to the others. The registry should record, for each crypto dataset, whether it holds delisted coins and their delisting returns. A dataset without them should carry a survivor-only flag.

**#6: record the delisting rule.** The bias depends on the return given at delisting, from 0% to −100%. A dataset should state its rule, and a backtest should report its result under −100% as the cautious case.

**#11: equal weights magnify the bias.** A strategy that weights coins equally, or trades small coins, takes most of the bias. A value-weighted one takes little. #11 should flag any crypto backtest on survivor-only data that weights small coins heavily.

**#11: the premium falls as the sample grows.** The size premium ran from 3.38% a week in the largest 1,700 survivors to 1.89% in all coins. The universe is itself a choice, like a parameter. #11 should report a strategy's result under more than one universe rule.

**Costs and fills.** The paper charges no costs and uses an average price across venues. #9's crypto cost model should charge each venue's fees and spread, which are large for small coins.

**Nothing on paper trading.** The paper covers backtest data only. It says nothing on forward tests or their length.

**A question for the maintainer.** Should the registry refuse a crypto dataset with no delisted coins, or accept it with a survivor-only flag?
