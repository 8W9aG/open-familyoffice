# Do social spikes in LunarCrush's data lead coins and stocks?

**Citation.** Nicki Sanders, "social-price-backtest", project 02 of [nickisanders/lunarcrush-projects](https://github.com/nickisanders/lunarcrush-projects/tree/main/projects/social-price-backtest). It has a README, a METHODOLOGY file, a draft post and its code, under the MIT licence. The draft says that its numbers come from a data pull of 2026-07-29. The last change to the folder is of 2026-10-02. No venue, and no peer review. **An interest to know of:** the author earns a commission when a reader subscribes to LunarCrush with the author's code. The author also sells token audits with the same method. The README states both.

**Status.** **Planned.** #3711 would add LunarCrush as a dataset. This is the only test found of LunarCrush's data on stocks, and it finds no effect. It also reports that LunarCrush changes its past values.

**Read.** Read on 2026-12-30. A web-fetch subagent read the README, METHODOLOGY and DRAFT files and quoted them. I then read the README's section on stocks, two limits in METHODOLOGY, and most of the scripts `pull_stocks.py` and `stocks_check.py` directly. **Not seen:** the other scripts, the output files, which aren't in the repository, and the repository's other 39 projects.

## Summary

**Claim.** A jump in social activity on a day with a flat price raises a coin's chance to beat bitcoin over the next three days. The jump must not be mostly spam. The same setup does nothing for stocks.

**Method.**

- **Signal.** The logarithm of a day's interactions is 3 or more standard deviations above its mean of the past 30 days. The price moved by 2% or less that day. An "organic" spike has 50% spam or less.
- **Coins.** The top 1,000 coins by market value on the day of the pull, daily from 2020. A coin counts on days with a market value of USD 50 million or more.
- **Stocks.** 4,063 stocks from LunarCrush's list, with weekends left out. `pull_stocks.py` takes the list of the day of the pull, by rank of market value.
- **Outcome.** The return from the spike day's close to the close three days later. For coins it is less bitcoin's return. For stocks it is less the mean of all eligible stocks that day. The measure is the share of events above zero (the "hit rate").
- **Error.** Bootstrap intervals. `stocks_check.py` draws whole months, because the three-day windows overlap.

**Findings, as the source reports them.**

| Setting | Organic spikes | Ordinary days | Difference |
| --- | --- | --- | --- |
| Coins, share that beat bitcoin | 49.0% of 402 | 41.9% of 448,191 | +7.2 points, interval +2.5 to +11.4, p = 0.003 |
| Coins, share that rose | 47.8% | 46.3% | +1.5 points, interval -3.4 to +6.2, p = 0.54 |
| Coins, sentiment, top fifth against bottom | | | +1.4 points, p = 0.12 |
| **Stocks, share that beat the mean stock** | **49.8% of 9,073** | **48.7% of 1,719,925** | **+1.1 points, interval -0.2 to +2.3, p = 0.09** |
| Stocks, spikes that are mostly spam | 49.6% of 6,146 | | |

- About 85% of the coins' spikes are mostly spam: 2,197 of 2,599.
- The stock result changed as the author added stocks: -6.0 points with 69 stocks (p = 0.033), -0.1 with 385, and +1.1 with 4,063.
- By size of company, the difference for stocks is from +0.3 to +1.8 points.

## Where the claims go beyond the evidence

**The history is revised.** The author writes that LunarCrush "reprocesses historical time series (their Changes endpoint documents this)". The author adds that past spam labels "may be cleaner than what was observable live". The coin result rests on that spam label, so a trader might not have seen the same signal.

**Only today's coins and stocks are in the test.** Both lists are those of the day of the pull. METHODOLOGY says so for coins. It doesn't say so for stocks, but `pull_stocks.py` shows it. Companies that failed or left the market are probably missing.

**The coin result is relative, and it isn't a gain.** An organic spike beats bitcoin 49.0% of the time, which is less than half. The share of coins that rose shows no real difference. The author states that the result is "relative, not directional" and doesn't "prove a tradeable edge".

**No costs.** METHODOLOGY says "No fees, slippage, or fill assumptions". The entry is at the same close that completes the signal, so the signal can't be known in time to trade it.

**The two tests differ more than the README says.** It calls them "the same setup and the same code". In `stocks_check.py`, a stock needs a median of 500 interactions a day by default, and METHODOLOGY gives 2,000 for coins. The spam share also has another denominator, which the README does state.

**The years of the stock test aren't given.** The script prints them, but the README doesn't repeat them.

**The counts of trials aren't clear.** METHODOLOGY speaks of 12 comparisons, and the draft of six. The README gives p = 0.003 in one place and 0.002 in another for the coin result.

**Credit.** The author publishes a null result against their own interest. They give the two earlier, misleading results from fewer stocks, and name most of these limits.

## Use in this repo

**It is evidence against LunarCrush for stocks.** The interval for stocks ends at +2.3 points before any cost. That is a small edge, and the data faults above probably make it look larger than it is. So #3711 has no support yet for its stock series.

**It answers the open question on revisions.** `lunarcrush.md` says that no page shows whether past values change. This user of the paid API says that they do, and names an endpoint that lists the changes. So a history pulled today must not be scored as point in time. Only values that our own tick stores can be. #3711 already plans for that. A first step for it is to read the Changes endpoint.

**For coins, one narrow idea is left.** Spikes without spam, on flat days, might lead a coin against bitcoin. The effect must be measured again with stored values, a fill at the next bar and real costs. 402 events in 6.5 years is about one a week.

**Our own attention strategies use free data.** `bitcoin-attention`, `crypto-attention-uptrend-weekly` and `sp100-attention` read Wikipedia page views (`registry/datasets/wikipedia-pageviews.yaml`). They are candidates, with no paid source.

**A lesson for our own tests.** With 69 stocks, the result was "significant" with the wrong sign. A test on a part of the data must not be read as a result.
