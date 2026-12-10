# Low-volatility strategies for highly liquid cryptocurrencies

**Citation.** Orçun Kaya and Mehdi Mostowfi (ZHAW School of Management and Law, Center for Corporate Finance and Capital Markets, Winterthur). "Low-volatility strategies for highly liquid cryptocurrencies." *Finance Research Letters* 46 (2022), article 102422, [doi:10.1016/j.frl.2021.102422](https://doi.org/10.1016/j.frl.2021.102422). The journal received it on 16 July 2021 and accepted it on 31 August 2021. It was online on 5 September 2021, and Crossref gives the issue as May 2022. Crossref shows no retraction. The article is open access under CC BY-NC-ND. An open copy is on ZHAW's digital collection (item 11475/23853). The paper releases no code or data, and states no funding.

**Status.** **Used.** The strategy `crypto-low-volatility-monthly` (draw-1209195545) names this paper as its main source. The unit took its rule from the abstract only, because the full text was not available when the unit was drawn.

**Read.** Read on 2026-12-09 from the publisher's PDF, six pages, which the maintainer attached to #2420. I extracted its text with `pdftotext -layout` and read all of it in the authors' own words. That is the abstract, Sections 1 to 4, Table 1, Table A1 and the references. Figures 1 to 3 are charts. I took only their axis ranges and the numbers that the text states. I also read CoinMarketCap's historical snapshot of 1 January 2017 through a web-fetch subagent, to check the paper's screen. I didn't read Burggraf and Rudolf (2021): its publisher returned 403 to the subagent. Its review is #2421.

## Summary

**Claim.** Among liquid coins, a concentrated, equal-weighted portfolio of the calmest coins earns a significant positive return. A six- to twelve-month look-back and holding period works best. A simple stop-loss rule cuts the drawdown and raises the Sharpe ratio.

**Method.**

- **The data.** Daily prices from CoinMarketCap, 1 January 2017 to 30 June 2021. The returns are log first differences.
- **The universe.** Coins with "a market capitalization of at least USD 1 bn as of January 1, 2017", that traded by 1 January 2016. The second screen lets a look-back reach one year. This gives 35 coins, which Table A1 lists. Bitcoin, Ethereum, XRP, Litecoin and Monero are among them, and so are small coins such as Gulden, PotCoin and FedoraCoin.
- **The volatility measure.** "Historical volatility" over a look-back of J months. The paper doesn't say how it computes it, for example the standard deviation of daily log returns.
- **The portfolios.** Rank the coins by volatility. The long portfolio holds the n calmest coins in equal weights, with n up to ten. The short portfolio holds the n most volatile coins. The paper reports n = 3, 5, 7 and 9, and says the other results are "available upon request".
- **The look-back and holding periods.** J and K are each 1, 3, 6 or 12 months. The portfolio rebalances at the end of each holding period.
- **The costs.** Each rebalance pays a trading cost of 0.175%, the mean of HitBTC's maker and taker fees, and a bid-ask spread of 0.5%.
- **The stop-loss.** Within a month, a coin is sold when its cumulative return breaches the threshold S. It is bought again in the next month, and both trades pay the costs. The paper tests S from 0 to 25%, for J = 12 and n = 3 and 9 only.
- **The tests.** Average monthly returns with t-statistics. The paper states no standard-error method. Stars mark significance at 10%, 5% and 1%.
- **Robustness.** The paper excludes bitcoin, and takes a subset of 15 coins. It also uses universes of coins over USD 5 bn in 2017, or over USD 10 bn in 2018. It says that "in all specifications, our main results hold", and gives no numbers.

**Findings, as the source reports them.**

| Setting | Number | Value |
| --- | --- | --- |
| Table 1, all settings | starred cells: long, short, long-short | 44, 0 and 31 of 64 each |
| Table 1, 3 coins, J = 12, K = 12 | long: mean monthly return (t) | 0.097 (1.93) |
| Table 1, 3 coins, J = 12, K = 12 | long-short: mean monthly return (t) | 0.088 (2.37) |
| Table 1, 5 coins, J = 12, K = 12 | long: mean monthly return (t) | 0.087 (1.90) |
| Table 1, 3 coins, J = 6, K = 1 | long: mean monthly return (t) | 0.045 (1.09) |
| Table 1, 5 coins, J = 6, K = 1 | long: mean monthly return (t) | 0.044 (1.24) |
| Table 1, all settings | largest t-statistic of a long portfolio | 1.93 |
| Figure 1, all settings | maximum drawdown, the chart's axis range | 0.75 to 0.95 |
| Section 3, 3 coins, J = 12 | stop-loss level where the Sharpe ratio peaks | about 5% |
| Section 3, 3 coins, J = 12 | stop-loss level where it is worse than none | above about 10% |
| Section 3, 9 coins, J = 12 | stop-loss level where the Sharpe ratio peaks | about 10% |
| Section 3, with a stop-loss near 5% and 15% | maximum drawdown: 3 coins, 9 coins | about 40% and 70% |
| Table A1 | full-sample standard deviation: bitcoin, the lowest | 0.24 |

The paper's reading of these is that low-volatility long portfolios earn significant returns and high-volatility portfolios don't. More coins don't give a higher return, or a lower drawdown. Longer look-backs and longer holding periods give higher returns and lower drawdowns.

## Where the claims go beyond the evidence

**The universe screen can't be correct as stated.** CoinMarketCap's snapshot of 1 January 2017 shows only bitcoin above USD 1 bn, at USD 16.05 bn. Ether was second, at USD 0.72 bn, and the twentieth coin was at USD 13 million. So no screen at USD 1 bn on that date gives 35 coins. The screen may use a later date, or a peak market value. A peak market value taken after the sample start selects on the coins' later success, which is the survivorship bias the authors say they avoid. The same doubt applies to the robustness samples at USD 5 bn and 10 bn.

**Many settings, no correction.** The paper tried 16 pairs of J and K and up to ten coin counts. That is 160 long portfolios, the short and long-short legs, and many stop-loss levels. It reports 64 cells for each leg, and corrects for none of the search. Its stars match one-sided tests: t = 1.34 has a star at 10%, where a two-sided test needs about 1.67. No long portfolio reaches t = 2, and only 44 of 64 have a star.

**A short sample.** The sample is 54 months, and a 12-month holding period has only four or five holding periods in it. The best setting, J = 12 and K = 12, rests on few independent bets. The paper doesn't say whether its t-statistics allow for this.

**The headline setting was chosen on the test data.** The abstract's "six to twelve months" is the corner of Table 1 that did best in the same sample. The stop-loss results are only for J = 12, and the best level differs between 3 coins (5%) and 9 coins (10%). The paper has no hold-out period.

**The long-short leg doesn't add up.** For 3 coins, J = 1 and K = 1, the long leg is 0.054 and the short leg −0.04, but the long-short leg is 0.04. Neither the sum nor the difference of the two legs gives that. The paper doesn't say how it signs or weights the short leg.

**Equation 1 states the stop-loss rule backwards.** It says "sell if" the cumulative return is above S, and "stay invested" if it is at or below S. As written, it sells the winners. The text calls it a stop-loss, so S is probably a loss.

**No benchmark.** The returns are raw monthly returns, not excess returns over the market, over 1/N of the 35 coins, or over bitcoin. The abstract's "excess returns" has no benchmark in the text. The Sharpe ratios in Figures 2 and 3 have no comparison either.

**No control for size.** The paper doesn't sort within size groups, and doesn't regress on a size factor. Table A1 shows that the calmest coins over the whole sample include bitcoin (0.24), PeerCoin (0.32), Monero (0.33) and Litecoin (0.34). Gulden and BlackCoin (0.37 each) are near the top too. So in this universe, low volatility is not simply size. But the paper doesn't test it.

**Small inconsistencies.** Section 3 puts the 9-coin peak at "around 10%", then gives the drawdown "around the 5% and 15% stop-loss thresholds". Table 1 has stray "q" characters after some numbers. Table A1 doesn't say that its statistics are monthly, but its bitcoin mean of 0.07 and standard deviation of 0.24 are monthly sizes.

**Credit.** The authors charge costs at each rebalance and at each stop-loss trade. They report the short leg, which fails, and not only the long leg. They state that the extreme drawdowns of concentrated portfolios are a risk.

## Use in this repo

**The unit's settings are the paper's weak ones.** `crypto-low-volatility-monthly` uses a 180-day look-back and holds for one month, with four coins. Table 1 puts J = 6 and K = 1 among the paper's weakest long settings. It gives 0.045 (t = 1.09) with 3 coins and 0.044 (t = 1.24) with 5. Neither has a star. So the paper's full text doesn't support the unit's monthly holding period. The unit's own result is stronger than the paper's for these settings. Its Sharpe ratio is +1.15 against BTC-USD's +0.97, 2016 to 2026. That result holds after the paper's sample end, at +0.62 against the benchmark's +0.37 (`registry/strategies/crypto-low-volatility-monthly.md`).

**The unit's drawdown matches the paper's.** The unit's largest drawdown is 91%. The paper's Figure 1 puts every setting's drawdown between about 75% and 95% with no stop-loss. So the unit's "smaller drawdown than 1/N" expectation was never what the paper found.

**The unit's universe is a fair stand-in.** The unit's 14 coins are the Coinbase coins with volume in the 300 days to 2019-12-31. This rule uses no market value, so it has no look-ahead of the kind that the paper's screen may have. The paper's 35 coins include many that no regulated US venue listed, such as Gulden and FedoraCoin.

**Size against volatility stays open.** The unit's page says that it can't tell low volatility from size without market values (`wanted`). The paper doesn't separate them either. So this review gives the unit no new evidence on the question.

**The paper's best setting and its stop-loss don't hold here.** #2470 tested J = 12 and K = 12 with four coins, as `crypto-low-volatility-12m`, and the same with a 5% monthly stop-loss, as `crypto-low-volatility-12m-stop`. The harness rejected both, 2017 to 2026. The 12-month rule has a Sharpe ratio of +0.71 against 1/N's +0.59, but its mean excess over 1/N after costs is below zero. It also lost to 1/N inside the paper's own sample, +1.19 against +1.55 up to 2021-06-30. The stop lowers the Sharpe ratio to +0.19 and leaves the drawdown at 93%, not the paper's "about 40%". A 5% fall within a month happens in about two thirds of the coin-months, so the stop keeps the book about half in cash. The family's root, with the paper's weak J = 6 and K = 1, does best of the three (+1.16).

**The paper on the unit should use these facts.** #2422 writes the unit's paper. It should cite this review for the weak J = 6, K = 1 result, for the drawdowns and for the screen.

**Burggraf and Rudolf (2021).** The paper cites them as finding that crypto returns are "efficient" across 1,000 coins from 2013 to 2019. It answers that efficiency may change as investors arrive, and that liquid coins may differ. It gives no test of either reason. By the unit's page, Burggraf and Rudolf found that the more volatile coins earned more. Kaya and Mostowfi's short leg is not significant, which doesn't contradict that. The two papers differ in universe (35 coins against about 1,000), in period, and in concentration (3 to 9 coins against tenths). #2421 reviews Burggraf and Rudolf and should make the comparison from their text.
