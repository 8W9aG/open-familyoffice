# Carry

**Citation.** Ralph S. J. Koijen (London Business School), Tobias J. Moskowitz (Chicago Booth and NBER), Lasse Heje Pedersen (Copenhagen Business School, NYU and NBER) and Evert B. Vrugt (VU University Amsterdam). "Carry". *Journal of Financial Economics* 127(2), 2018, pp. 197–225. [doi.org/10.1016/j.jfineco.2017.11.002](https://doi.org/10.1016/j.jfineco.2017.11.002). Working paper: [NBER w19325](https://www.nber.org/papers/w19325), August 2013. The front page states that Moskowitz and Pedersen "are affiliated with AQR Capital Management". It adds that the firm "may apply some of the principles discussed in this research in some of its investment products". The data come from Bloomberg, Datastream, CRSP, Barclays and OptionMetrics, which need licences. No code or data are shared, and no funding is stated.

**Status.** **Planned.** It is the repo's first review of bonds, FX and commodities (#206). Its definitions of carry and its handling of rolls bear on the futures data (#221), the tickers' roll rules (#133) and the cost model (#9). No code in the repo uses it.

**Read.** Read on 2026-11-28 through a subagent, from the NBER working paper of August 2013, 65 pages. It read the whole body, the appendices and every table in the extracted text. The figures came through only as axis labels. I did not read the 2018 journal version, whose sample and numbers may differ, so the numbers below are the working paper's. I checked the quotes and the headline numbers against the text.

## Summary

**Claim.** Carry, an asset's "expected return assuming that its price does not change", predicts returns in every asset class studied. A strategy that buys high-carry and sells low-carry assets earns a positive return in each class. The classes' carry strategies are nearly uncorrelated with each other. A diversified global carry factor has a high Sharpe ratio, but loses heavily in global recessions.

**Method.**

- **Carry, for a future.** $C_t = (S_t - F_t)/F_t$: the gain if the spot price stays where it is and the future converges to it.
- **Each market.**
  - Currencies: the interest-rate differential, from one-month forwards.
  - Commodities: the slope between the nearest and the next contract, per month, because "clean spot price data on commodities are often unavailable".
  - 10-year government bonds: synthetic one-month futures, so carry is the yield spread over the short rate plus the roll-down along the curve.
  - Credit, the slope of the yield curve, equity indices and index options are also covered.
- **The strategy.** Each month, weight each asset by the rank of its carry within its class, long minus short. The global carry factor combines the classes, each weighted by the inverse of its volatility.
- **The data.** Monthly, from 1983 for currencies and bonds, and from 1980 for commodities, to September 2012. The panel is unbalanced.
- **Returns.** Returns come from the actual traded contracts, "rolled 3 days prior to expiration" for equities. Commodity returns are the GSCI excess-return indices, which roll "from the 5th to the 9th business day of the month". Interpolated prices set the signal only: "we do not interpolate prices to compute returns".

**Findings, as the source reports them.** Annualised, before costs (Table II).

| Setting | Number | Value |
| --- | --- | --- |
| Currencies, carry long–short | mean, volatility, Sharpe ratio | 5.29%, 7.80%, 0.68 |
| Commodities | the same | 11.22%, 18.78%, 0.60 |
| 10-year government bonds | the same | 3.85%, 7.45%, 0.52 |
| Equity index futures | the same | 9.14%, 10.42%, 0.88 |
| Global carry factor | mean, volatility, Sharpe ratio | 6.75%, 6.12%, 1.10 |
| Passive, equal-weighted, all classes | Sharpe ratio | 0.47 |
| Currency carry | skewness | −0.68 |
| Predictive regression, currencies (Table VI) | coefficient on carry (t) | 1.09 (2.69) |
| The same, commodities | coefficient (t) | 0.01 (0.13) |

"The three biggest carry drawdowns are: August 1972 to September 1975, March 1980 to June 1982, and August 2008 to February 2009." Every class's carry strategy lost in those drawdowns. The authors write that a carry strategy "faces larger transaction costs, greater funding issues, and limits to arbitrage than a passive strategy".

## Where the claims go beyond the evidence

**No costs at all.** No transaction cost, roll cost or spread is charged, in any class. A strategy that rebalances 24 commodities and 20 currency forwards each month pays costs that the Sharpe ratios above leave out. The authors name the issue but don't measure it.

**The global factor's weights use the whole sample.** Each class is weighted by the inverse of its volatility over the full sample. A trader in 1990 couldn't know those weights. So the global factor's Sharpe ratio of 1.10 has look-ahead in its construction.

**No standard-error method and no correction.** The paper doesn't say how its t-statistics are computed, so it isn't clear whether they allow for autocorrelation or for the panel's common shocks. Many classes, signals and timings are tested with no multiple-testing correction.

**Commodity carry doesn't predict.** The predictive coefficient for commodities is 0.01 (t = 0.13). Yet the commodity carry strategy has a Sharpe ratio of 0.60. The authors note that commodity carry "may be tainted by strong seasonal effects", which a seasonal futures curve creates with no expected return.

**Inconsistencies.** The main text calls the OMX index Norway's, and the appendix Sweden's. The appendix says the smoothed carry signal gives results that "are typically stronger", but its table shows lower Sharpe ratios for most classes. The smoothed signal's window is defined two ways.

**Credit.** The authors separate signals from returns, and build returns from traded contracts. They show each class alone and the global factor's crash in recessions. They state the AQR affiliation on the front page.

## Use in this repo

**#221 and #133: roll from traded contracts, never from interpolated prices.** The paper computes returns from the actual front contract, rolled on a stated rule, and uses interpolated prices only for the signal. A future's registry entry states its roll in words (`registry/README.md`), and the Norgate data keep every contract (#221). The harness should compute a futures return from the contracts held, on the stated roll date. It should record the roll as a parameter of the trial (#7).

**Carry decomposes a future's return.** A future's return is its carry plus the change in its spot price. For a commodity in contango, a "buy and hold the front month" benchmark loses the roll each month. #261's buy-and-hold benchmark for a future must roll the same way as the strategy, or the comparison is unfair.

**#9: costs per market.** The cost model has no venue for bonds, FX forwards or commodity futures. The carry strategies here pay a spread on every monthly rebalance, and the commodity strategy also pays each roll. #317, #318 and #319 hold the reviews of each market's costs, and the cost model should gain a venue for each.

**Weights from the past only.** The global factor's full-sample volatility weights are a form of look-ahead. The harness's oracle (#12) can't see it, because it is in the strategy's parameters, not its data. A strategy that scales by volatility must use a trailing estimate.

**Crash risk.** Carry strategies lose together in global recessions, and currency carry has negative skew. A carry strategy needs the down-market beta and the crisis windows of the stress report (#219), and a short-volatility label like merger arbitrage (`merger-arbitrage-risk.md`).

**#206.** This page covers the return side of bonds, FX and commodities. The costs and data traps of each market are in #317 (bonds), #318 (FX) and #319 (commodity rolls).
