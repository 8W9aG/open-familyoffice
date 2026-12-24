# Cramer is not a reverse oracle

**Citation.** Cremieux (pseudonym), *Cramer IS NOT a Reverse Oracle: Cramer actually beats the market*. Cremieux Recueil, a Substack newsletter, 2 December 2026. [The post](https://www.cremieux.xyz/p/cramer-is-not-a-reverse-oracle) and [its 35-page replication guide](https://www.cremieux.xyz/api/v1/file/fd3c95c6-5270-44a4-a1e3-7c6dda558c63.pdf), which prints the full code. It is a blog post with no peer review. An advertiser, Mechanize, sponsored it. The author calls it a "timed post": an applet deletes the draft if it takes more than an hour. Anthropic's Claude labelled the tweets, as the guide says.

**Status.** **Planned.** #3621 tests the one tradable rule that the post and the academic work suggest. No code depends on this page.

**Read.** A model (Claude) read the sources on 2026-12-19, directly and not through a summary. It read the whole post, and saw its four charts as images. It read the guide's text in full. It read the code for the calls, the event panel, the tests and the benchmarks. It did not read every script that downloads prices. The guide names its result files but doesn't include them. So the numbers below come from the charts, or from the few that the guide quotes. Nobody reran the code for this page.

## Summary

**Claim.** Doing the opposite of Jim Cramer, the host of CNBC's *Mad Money*, doesn't work. From 2005 to 2023, owning the stocks that he said to buy beat the S&P 500. His calls come late: the stocks have already moved when he speaks.

**Method.**

- **Calls.** Four sources cover his television calls. MadMoneyRecap.com gives 26,619 directional calls, from November 2005 to May 2016. TheStreet's screener gives 21,880 calls, from April 2016 to June 2022. Kull (2026) gives 11,794 new buy calls from transcripts, from 2018 to 2024. Quiver Quantitative gives 667 calls, from August to November 2026. A fifth source is 4,386 tweets that each name one stock, from 2018 to 2023.
- **Timing.** The show airs after the close, so day 0 is the air date. The overnight move runs from day 0's close to day 1's open. The portfolios buy at the close of day 1.
- **Portfolios.** Straight Cramer owns the stocks that he says to buy. Inverse Cramer owns the stocks that he says to sell. They hold each call to day 250, at equal weights, and rebalance daily. With fewer than five holdings, the money sits in the S&P 500.
- **Benchmarks.** The S&P 500 for raw growth, and the five Fama–French factors plus momentum for alpha. The errors are Newey–West with five lags.
- **Event paths.** The mean log return over the market, from 60 days before a call to 250 days after. A stock that delists earns the market's return from then on.
- **The Quiver backtest.** It shorts the ten stocks that Cramer recommended most in the past 30 days, "bullish or bearish", against the market. It rebalances weekly.

**Findings, as the source reports them.**

| Setting | Result | Number |
| --- | --- | --- |
| All TV calls, November 2005 to June 2023 | Growth of $1: Straight, Inverse, S&P 500 | $6.73, $3.71, $5.41 |
| Quiver backtest, January 2021 to November 2026 | Growth of $1: Straight, Inverse, S&P 500 | $1.27, $1.15, $1.96 |
| Buy calls, 2005 to 2024 (32,012 calls) | Typical stock against the market, by a year after | Gives back 4.6 points |
| Sell calls, 2005 to 2022 (8,635 calls) | The same | Falls another 11 points, or about 10 on the chart |
| The same stocks, with no call | Share that beat the market | 43% |

The next table gives the yearly alpha of betting against him. I read the ends of the 95% intervals from the chart, so they are approximate.

| Series | Alpha a year | 95% interval |
| --- | --- | --- |
| TV calls, 2005 to 2016 | −0.4% | −3% to +2% |
| TV calls, 2016 to 2021 | −1.4% | −6% to +4% |
| TV buy calls, 2018 to 2021 | −3.2% | −7% to +1% |
| Tweets, 2018 to 2021 | −1.0% | −14% to +12% |
| Quiver backtest, 2021 | +14.5% | −21% to +50% |
| TV calls, 2022 to 2023 | −10.4% | −26% to +5% |
| TV buy calls, 2022 to 2025 | −2.5% | −7% to +2% |
| Tweets, 2022 to 2024 | +18.1% | −0.5% to +37% |
| Quiver backtest, January 2022 to February 2023 | +21.9% | −12% to +56% |
| Quiver backtest, March 2023 to September 2026 | −12.6% | −33% to +8% |

## Where the claims go beyond the evidence

**"Beats the market" has no test.** The post gives the final value of $1, with no error. From the chart's numbers, Straight Cramer earned about 11.4% a year and the S&P 500 about 10.1%. The gap in log growth is 1.2% a year over 17.6 years. It reaches two standard errors only if its tracking error is under 2.6% a year. An equally weighted basket of a pundit's stocks probably strays further than that. The code computes the factor alpha of Straight Cramer, but the post doesn't report it.

**The S&P 500 is an easy benchmark.** The guide quotes $10.98 as a Nasdaq-100 comparison. It doesn't label the period, but the full record is the one that fits. So the Nasdaq-100 beat Straight Cramer by a wide margin. The basket is equally weighted and rebalanced daily, which tilts it to smaller stocks. The fair null is the same stocks on dates with no call. The code builds that null for the event paths, not for the growth of $1.

**Delisted stocks are missing.** The last chart's note says that "stocks delisted before 2019 lack prices". Failed stocks leave the sample, so both portfolios look better than they were. The guide has a script that bounds this effect. The post doesn't give its result.

**No costs.** The code has no commission, spread or borrow fee. The portfolios rebalance daily across many names.

**"Demonstrably a good idea" contradicts the chart.** The text says that there was a time when inverting him worked. The chart's title says that betting against him "earned nothing before the meme". All ten intervals include zero.

**The Quiver comparison isn't of his buy calls.** Its ten stocks are the most mentioned, "bullish or bearish". Straight Cramer there owns stocks that he may have disliked. Its return is the market's less the backtest's, so it isn't a separate test.

**Many trials, and no correction.** The second script alone builds ten portfolios, at three horizons and two entry times. That is 60 portfolios, each with two factor models. It then adds seven follow-or-fade comparisons. The author reports the one-year hold. Nothing corrects for the choice.

**Credit.** The portfolios enter at the close of day 1, so they don't look ahead. The guide prints all the code, clusters its errors and drops reused ticker symbols. It tests four break dates for the meme, and checks the tweet labels blind: 88 of 100 agree.

## Use in this repo

**The two headline figures are different portfolios (point 2).** They don't conflict. The 2005 to 2023 figures use every call, held for a year. The "pandemic era" figures run from January 2021 to November 2026, and hold only ten stocks, changed each week. The end date also decides the second result. On the chart, Inverse Cramer stood at about $1.84 in late 2023, and Straight Cramer at about $0.54. Three years later, Straight Cramer was ahead.

**A typical stock can fall while the basket gains.** The event paths are geometric means, and the basket's return is an arithmetic mean across stocks. A few large winners lift the basket, as the code's own comment says. So "his picks fall afterwards" and "his picks beat the market" can both be true. Only 43% of the same stocks beat the market with no call at all. So a typical fall after a call isn't evidence against him.

**The academic work finds a shorter trade (point 3).** Engelberg, Sasseville & Williams (2012) is "Market Madness? The Case of *Mad Money*", *Management Science* 58(2), pp. 351–364 ([doi.org/10.1287/mnsc.1100.1290](https://doi.org/10.1287/mnsc.1100.1290)). I read only its abstract. It finds "large overnight returns that subsequently reverse over the next few months". The pattern is strongest in "small, illiquid stocks that are hard to arbitrage". The effects of sell calls are weak. The post's overnight bump is the same effect. "He's late" is another one: it describes the 60 days before the show, and no viewer can trade that.

**The overnight move can't be captured.** It ends at the first price that a viewer can trade. A backtest that enters at day 0's close takes it by look-ahead. The post's code computes that version too, in its `close0` portfolios. The harness's look-ahead oracle (`open_familyoffice/evaluation/oracle.py`) exists to catch this kind of error.

**A rule to test (point 5).** Short each buy call at the next open, hedge with the S&P 500, and cover after 20 days. #3621 sets that rule and one longer hold before any test. Public scrapes of TheStreet's screener give the calls from 2016 to 2022. The screener went offline in 2022, so a paper trade needs another source. I expect a rejection: the registry's stocks are large, where the abstract says that the effect is weaker.

**No deflated Sharpe ratio is possible (point 4).** The post reports no Sharpe ratio and no daily returns. With no alpha that differs from zero, there is no edge to deflate. The count of trials above makes the case weaker still.

**It agrees with the other attention reviews.** `in-search-of-attention.md` finds a rise in smaller stocks over two weeks. `robinhood-attention-trading.md` finds a five-day fall that disappears above $1 billion of market value. `wallstreetbets-research.md` finds a signal that ended when its crowd changed. In each, attention moves small stocks for a short time. None supports a long hold of large stocks.

**A lesson on inverting a bad record.** A source that loses to the market isn't a signal to reverse. Here both sides trailed the S&P 500 from 2021. Each side needs its own test after costs, and each counts as a trial (#7).

**For the maintainer.** No question. The post suggests no change to the decision rule.
