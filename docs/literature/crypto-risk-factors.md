# Common Risk Factors in Cryptocurrency

**Citation.** Yukun Liu, Aleh Tsyvinski and Xi Wu (then all at Yale University). "Common risk factors in cryptocurrency". *Journal of Finance* 77(2), 2022, pp. 1133–1177. [doi.org/10.1111/jofi.13119](https://doi.org/10.1111/jofi.13119). The journal details come from Crossref. The published text is paywalled, and I found no author copy of it. The open version is [NBER working paper w25882](https://www.nber.org/papers/w25882), May 2019. The data come from CoinMarketCap, and the stock factors from Kenneth French's library. No code is shared, and no funding is disclosed.

**Status.** **Planned.** Issue #663 would find a free crypto dataset that keeps dead coins. A crypto size or momentum strategy needs it first. No code in the repo uses the paper yet.

**Read.** Read on 2026-11-29 from the NBER working paper of May 2019, 48 pages. The published version came three years later and may use a longer sample, so every number here is the working paper's. I extracted its text. I read the introduction, the data section, Sections 3 and 4, and Tables 1, 3 and 4 in the source's own figures. I read the later robustness sections only in part, and didn't read the appendix tables.

## Summary

**Claim.** Three factors, the crypto market, size and momentum, price the cross-section of weekly crypto returns. Of 25 price and market signals taken from the stock literature, 9 give significant long-short returns, and the three-factor model explains all 9.

**Method.**

- **Data.** Daily prices, volume and market value from CoinMarketCap, which lists "both active and defunct" coins. 1,707 coins from 2014 to 2018, with a market value of at least $1 million. 109 coins pass the filters in 2014, and 1,583 in 2018. Non-return variables are winsorized at 1% and 99% each week.
- **Returns.** Weekly, from daily closes. Each year is cut into 52 weeks, and the last has 8 days.
- **Strategies.** Each week, coins are sorted into five value-weighted portfolios on each signal. The strategy is long the top fifth and short the bottom fifth, rebalanced weekly.
- **Factors.** CMKT is the value-weighted market less the T-bill rate. CSMB is small minus big, from the bottom and top 30% by market value. CMOM is high minus low three-week return, from the top and bottom 30%. Both are value-weighted.
- **Costs.** None are charged.

**Findings, as the source reports them.** Weekly, 2014 to 2018, before costs.

| Setting | Number | Value |
| --- | --- | --- |
| The coin market index (Table 1) | mean return, standard deviation | 1.3%, 0.117 |
| Bitcoin | mean return, standard deviation | 1.2%, 0.114 |
| Smallest minus largest fifth by market value (Table 3) | mean return, t-statistic | 3.4%, 2.56 |
| Three-week momentum, top minus bottom fifth (Table 4) | mean return, t-statistic | 4.1%, 2.74 |
| One-week momentum | mean return, t-statistic | 2.7%, 1.99 |
| Momentum, coins below the median size | mean return | 0.6%, not significant |
| Momentum, coins above the median size | mean return | 4.2%, significant |
| The 9 strategies, against CMKT alone | R² | about 0% to 6.8% |
| The 9 strategies, against all three factors | significant alphas | none |

## Where the claims go beyond the evidence

**Five years and one boom.** The sample is 2014 to 2018, about 260 weeks, with the 2017 boom and the 2018 crash. The coin count grows from 109 to 1,583 in that time. So most of the cross-section comes from the last two years.

**The momentum lookback was chosen on the data.** The authors use three-week momentum because "it generates the largest long-short spread in the data". The factor is then tested on the same data. They say other lookbacks give "qualitatively similar" results, and Table 4 shows all four. Still, the factor's own t-statistic is the best of four.

**No costs, and small coins.** The size strategy is long the smallest fifth. The sample's median coin trades about $104,000 a day, and the smallest fifth trades less. The authors say it "does not take into account trading costs and the feasibility of short selling". They test shorting Bitcoin in place of the bottom fifth, and the results "virtually do not change". They don't test costs.

**Volume isn't checked for wash trading.** Two of the nine signals rank coins on dollar volume, from CoinMarketCap's volume. That is a weighted sum across over 200 exchanges, and the paper doesn't discuss fake volume. `crypto-wash-trading.md` finds that about 70% of volume on unregulated exchanges in 2019 was fake.

**Credit.** The authors use a source that keeps dead coins, and they say so. They report the signals that fail, not only those that succeed: 16 of 25. They test a short in Bitcoin, terciles in place of fifths, and momentum by size.

## Use in this repo

**Three factors at a weekly horizon (point 1).** The size and momentum factors are value-weighted long-short portfolios, rebalanced weekly. The repo's units support a weekly horizon (`open_familyoffice/units.py`, `HORIZONS`). Momentum works only among the larger coins: 4.2% a week above the median size, and 0.6% below it. That is the tradable half, so it is where a strategy here would start.

**Survivorship and fake volume (point 2).** CoinMarketCap lists defunct coins, so the paper avoids the worst survivorship bias. `crypto-survivorship-bias.md` finds that a survivor-only sample overstates the size premium by half. But the paper doesn't say what return a coin earns in its last week, when it leaves the list. A coin that dies at a total loss must show −100%, not a missing week. The volume signals use reported volume, which `crypto-wash-trading.md` finds mostly fake on unregulated exchanges. So a strategy here shouldn't rank coins on reported volume at all.

**A free source with dead coins (point 3, #663).** The registry has Yahoo's BTC-USD composite and the BITO ETF, but no cross-section of coins. `crypto-survivorship-bias.md` notes that CoinMarketCap's site shows only listed coins, and its API is the route to the others. Issue #663 surveys the free sources for delisted coins, their last prices and the venues behind their prices.

**Costs of weekly trading in small coins (point 4).** The paper assumes none. A long-short strategy that rebalances weekly turns over much of its book, and its short side may not be possible for most coins. The cost model (`open_familyoffice/costs/costs.py`) has no crypto venue with spreads by coin. Until it has one, a weekly strategy on small coins can't be judged here after costs. The momentum strategy among large coins, long only or short Bitcoin, is the version most likely to survive costs.

**Trials (#7).** The paper tried 25 signals and found 9. A strategy here that picks one of the 9 inherits the 25 as trials for its deflated Sharpe ratio.
