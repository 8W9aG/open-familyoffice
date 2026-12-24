# Do Stocks Outperform Treasury Bills?

**Citation.** Hendrik Bessembinder (W.P. Carey School of Business, Arizona State University). `Do stocks outperform Treasury bills?`. *Journal of Financial Economics* 129(3), September 2018, pp. 440–457. [doi.org/10.1016/j.jfineco.2018.06.004](https://doi.org/10.1016/j.jfineco.2018.06.004). Crossref gives the volume, issue and pages, which match the issue. The PDF reviewed here is the SSRN copy of May 2018, marked "Forthcoming, Journal of Financial Economics" ([doi.org/10.2139/ssrn.2900447](https://doi.org/10.2139/ssrn.2900447)). It names two referees and gives no funding disclosure. The data are CRSP and Kenneth French's Treasury bill series. The author releases no code.

**Status.** **Planned.** #425 builds the first strategies, and some will pick stocks. This paper sets their benchmark: the market, not cash. It also shows that a concentrated portfolio starts at a disadvantage. `docs/soundness.md` M7 already scores each strategy against a passive benchmark. The page adds what that benchmark and the survivorship rule must allow for.

**Read.** Read on 2026-11-29 from the PDF that the maintainer attached to the issue, 53 pages, with a text layer. I read Sections 1 to 4, the parts of Section 5 on wealth creation, and the conclusion. I read Tables 1, 2A and 4 as the text layer gives them. I skimmed Tables 2B, 3 and 5. I didn't see the figures.

## Summary

**Claim.** Most US common stocks since 1926 returned less than one-month Treasury bills over their lives. The stock market's gain over bills comes from a few stocks: the best 4% of companies account for all of it. This follows from the positive skewness of single-stock returns, which compounding increases.

**Method.**

- **Data.** Every CRSP common stock (share codes 10, 11 and 12) from July 1926 to December 2016: 25,967 stocks of about 25,300 companies. Returns include dividends and, for a stock that left the database, CRSP's delisting return.
- **Buy-and-hold returns.** Monthly returns linked over a year, a decade and each stock's life. The paper compares each with bills, the value-weighted market and the equal-weighted market over the same months.
- **Simulation.** Monthly returns drawn from a normal distribution with a mean of 0.5%, compounded over one, five and ten years. It shows that compounding alone makes returns skewed.
- **Bootstrap portfolios.** Each month, pick 1, 5, 25, 50 or 100 stocks at random, value-weight them, and link the monthly returns over 1, 10 and 90 years. Repeat 20,000 times.
- **Wealth creation.** Each company's dollar gain over what its invested capital would have earned in bills, summed over its life.

**Findings, as the source reports them.**

| Result | Setting | Number |
| --- | --- | --- |
| Monthly returns above the bill rate | All 3,575,216 stock-months (Table 2A) | 47.8% |
| Lifetime returns above bills | Each stock over its life | 42.6% |
| Lifetime returns above zero | The same | 49.5%, with a median of −2.29% |
| The most frequent lifetime return | Rounded to the nearest 5% | −100% |
| Lifetime returns above the market | Value-weighted, equal-weighted | 30.8%, 26.1% |
| Skewness of returns | Monthly, annual, decade, lifetime | 6.96, 19.85, 16.32, 154.8 |
| Median life of a stock | From listing or 1926 to delisting or 2016 | 7.5 years |
| One random stock a month, 90 years | Share above bills, above the value-weighted market (Table 4) | 27.5%, 4.0% |
| Decade returns above bills | 1, 5, 25 and 100 random stocks (Table 4) | 47.8%, 72.3%, 86.7%, 93.1% |
| 25 random stocks above the value-weighted market | 1, 10 and 90 years | 48.7%, 45.4%, 36.8% |
| Net wealth creation | All companies, to December 2016 | $34.82 trillion |
| Companies that account for it | 5 firms, 90 firms, 1,092 firms (4.31%) | 10%, half, all |

## Where the claims go beyond the evidence

**The bootstrap picks a new stock every month.** "One random stock a month" is not a stock held for 90 years. It is a monthly random draw, linked. It shows the skew of a concentrated portfolio, but not the experience of one buyer who held one stock.

**No costs, so the result is a lower bound on the problem.** The bootstrap portfolios pay no trading costs. The author notes that the underperformance appears "even in the absence of costs, fees, or systematic behavioral biases". With costs, a concentrated strategy would do worse.

**One market, one century.** The sample is US stocks from 1926 to 2016, and the paper tests no other market. The share of losers is higher for stocks listed in recent decades, so the period matters.

**The value-weighted market is the hard comparison by design.** A random value-weighted portfolio of 25 stocks compared with the value-weighted market of all stocks. Since the market is itself the sum of all stocks, a random subset is more likely to miss the few largest winners. That is the paper's point, but it is a statement about skew, not about any manager's skill.

**Credit.** The author separates the median from the mean, and explains why a negative median excess return doesn't contradict a positive risk premium. The paper includes delisting returns, and it resets the 375 returns of exactly −100% to −99.99%, and says so.

## Use in this repo

**Skew and the 4% (point 1).** The paper is the reason a stock-picking strategy can't be judged by its hit rate or by its typical stock. Most stocks lose to bills. The market's return is in the right tail. A strategy that holds a few stocks has a good chance of missing that tail, even with no skill deficit at all.

**The benchmark and the number of stocks (point 2).** `docs/soundness.md` M7 already compares each strategy with a passive benchmark, and #261 built buy-and-hold and 1/N benchmarks on the strategy's own dates. For a stock-picking strategy, the benchmark should be the value-weighted market of the same universe, not cash. Table 4 sets the expected odds of a strategy with no skill. Even 25 random stocks beat the value-weighted market in only 45.4% of decades, and 100 stocks reach bills in 93.1%. So a stock-picking strategy here should report how many stocks it held. Its verdict should also say that, with fewer than about 25, losing to the market is the likely result even without costs. The paper doesn't give a number of stocks that removes the problem. Even 100 random stocks beat the market less than half the time over long horizons.

**Skew and the metrics (point 3).** The project reports the Sharpe ratio, the Sortino ratio and the maximum drawdown (`open_familyoffice/evaluation/stats/metrics.py`). A positively skewed strategy has a downside deviation smaller than its standard deviation. So its Sortino ratio looks better, against its Sharpe ratio, than a symmetric strategy's would. That is fair: `sortino-price-downside-risk.md` argues for judging only the downside. But the same skew means the median outcome is worse than the mean. A concentrated stock strategy can have a good Sortino ratio on average and still lose for most owners. Its maximum drawdown is also large, since the most frequent single-stock outcome is a near-total loss. The project should report the median outcome of such a strategy beside its mean, for example from the block bootstrap's resamples. That is a suggestion, and no strategy needs it yet.

**Survivorship (point 4).** The paper includes every delisted stock and its delisting return. That is why its numbers are so bleak: 11.83% of stocks lost nearly everything. `registry/datasets/yahoo-finance.yaml` gives its survivorship as "biased", because Yahoo drops delisted tickers. A stock-picking backtest on Yahoo picks only from stocks that survived to today. It would miss most of the losers this paper counts, and so overstate the return. Such a backtest must use a survivorship-free universe. Otherwise it must use a fixed list of stocks, chosen with no look at their later fate. `crypto-survivorship-bias.md` reviews the same problem in coins.

**Against 1/N.** `optimal-versus-naive-diversification.md` finds that equal weights across assets are hard to beat out of sample. This paper is a reason to hold many assets in the first place. Concentration loses to the market more often than not, because of skew alone.

**For the maintainer.** None. The paper suggests no change to the decision rule.
