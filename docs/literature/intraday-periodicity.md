# Intraday Patterns in the Cross-Section of Stock Returns

**Citation.** Steven L. Heston (University of Maryland), Robert A. Korajczyk (Northwestern University) and Ronnie Sadka (Boston College). "Intraday patterns in the cross-section of stock returns". *Journal of Finance* 65(4), 2010, pp. 1369–1407. [doi.org/10.1111/j.1540-6261.2010.01573.x](https://doi.org/10.1111/j.1540-6261.2010.01573.x). Accepted version: [arXiv:1005.3535](https://arxiv.org/abs/1005.3535), dated 3 May 2010 and marked "Forthcoming in the Journal of Finance". The journal details come from Crossref. The authors "acknowledge financial support from PanAgora Asset Management", an investment firm. Korajczyk also thanks the Zell Center for Risk Research and the Jerome Kenney Fund. The data are NYSE TAQ and CRSP, which need licences. No code is shared.

**Status.** **Not applicable** as a strategy. The paper finds that every strategy on the pattern loses money once it pays the bid-ask spread, and #425 lists no hourly cross-sectional strategy. One idea carries over to execution timing (below).

**Read.** Read on 2026-11-29 from the arXiv accepted version, 29 pages. I extracted its text and read Sections I to V in the source's own text. The tables and figures sit at the end of the paper, so I have their numbers only where the text quotes them. I didn't read the Internet Appendix, which holds several of the tables that the text cites.

## Summary

**Claim.** A stock's return in a half-hour of one day predicts its return in the same half-hour on later days. That holds relative to other stocks, for at least 40 trading days. Between those times, returns reverse, mostly from bid-ask bounce. Volume, order imbalance, volatility and spreads show the same daily rhythm, but none of them explains the return pattern. After the bid-ask spread, no strategy profits from it. The authors read it as a predictable demand for immediacy at certain times of day.

**Method.**

- **The data.** All NYSE common stocks matched to TAQ, January 2001 to December 2005, 1,715 firms, after decimalisation. Each day has 13 half-hour returns, 9:30 to 16:00, with no overnight return.
- **Return responses.** For each lag $k$, a cross-sectional regression $r_{i,t} = \alpha_{k,t} + \gamma_{k,t}\, r_{i,t-k} + u_{i,t}$, averaged over time, with Fama–MacBeth t-statistics. Lags of 13, 26, 39 and so on half-hours are whole trading days.
- **Decile spreads.** Each half-hour, sort stocks into deciles on their return $k$ half-hours ago, and hold the top decile less the bottom one for one half-hour. "Daily" strategies sort on the same half-hour of past days. "Nondaily" ones sort on the other half-hours.
- **Checks.**
  - returns from bids only, asks only and midpoints.
  - prices under \$5, and thinly traded stocks, removed.
  - size groups, and S&P 500 membership.
  - a market-model adjustment with 13 leads and lags.
  - days of the week, months and the turn of the month.
  - five-minute returns, and the larger tick sizes before 2001.
- **Costs.** Table VII buys at the ask and sells at the bid, so each trade pays the quoted spread. It keeps the stocks with a quoted spread under 10 bps.

**Findings, as the source reports them.** Basis points per half-hour, before costs unless stated.

| Setting | Number | Value |
| --- | --- | --- |
| Daily lags of the first week (Figure 1) | smallest t-statistic | 9.62 |
| Winners less losers, same half-hour next day | return | 3.01 |
| The same, positive and significant for up to | trading days | 40 |
| Daily strategy, prices under \$5 removed (Table V) | return, t | 1.93, 10.34 |
| Daily strategy, thinly traded stocks removed | return, t | 2.45, 18.44 |
| Daily strategy, opening and closing half-hours (Table IV) | return | over 11, over 8 |
| Daily strategy, 10:00 to 15:30 | mean return | 1.75 |
| Daily strategy, small stocks (Table VI) | return | 5.16 |
| Daily strategy, after the spread, small stocks (Table VII) | return | −23.78 |
| After the spread, medium and large stocks | return | about −20 and −14 |
| Implied one-way cost | bps | 4 to 7 |
| Market-adjusted, lag 13 | return | 3.03 |

## Where the claims go beyond the evidence

**A five-year sample.** The main tests use 2001 to 2005 only. Table VIII compares two earlier periods, with larger ticks, where the results are "quite unreliable" for 1997 to 2000 until the returns are winsorised. The winsorised returns "do not represent implementable trading strategies", in the authors' words. Nothing after 2005 is tested.

**Many lags, with no correction for the search.** The paper tests hundreds of lags, a dozen splits and two kinds of strategy. Its t-statistics are large enough that a correction is unlikely to change the main daily effect. But the many smaller effects, such as each time of day or each calendar month, are tested with no correction.

**The cause is open.** The authors propose fund flows and predictable trading, and test volume, order imbalance, volatility and spreads. None explains the returns. The index-membership test is, by their own description, "a very rough cut". So the paper documents the pattern well, and its cause less well.

**Credit.** The authors charge the spread and report that the strategies lose. They say plainly that the pattern "does not present a profit opportunity in the absence of other motives to trade". They separate bid-ask bounce from true reversal with bid, ask and midpoint returns.

## Use in this repo

**No standalone strategy (point 2).** Every decile strategy on the pattern loses after the quoted spread, at about −14 to −24 bps a half-hour. The gross return of about 3 bps is smaller than two trades' spread. The cost model charges half the spread a fill (`costs.py`, #255), so a harness run would show the same loss. The repo has no reason to build the strategy as a source of return.

**One idea carries over: when to trade.** A strategy that must trade a stock today can time the trade. If the stock rose in a half-hour yesterday, buying before that half-hour today, or selling after it, captures part of the 3 bps. The authors make the same point: "timing trades can reduce execution costs". That matters only for strategies that trade often, and only with intraday prices. It is a refinement of execution, not of the signal, and it would need a new cost model that knows the time of day. The repo has no such model, and no issue asks for one.

**Hourly bars from Yahoo (point 3).** The pattern is half-hourly, and it is strongest in the first and last half-hours. Yahoo gives hourly bars for about 730 days (`registry/datasets/yahoo-finance.yaml`). An hourly bar merges two half-hours, and Yahoo's first bar of the day starts at 9:30. So the opening half-hour, where the effect is largest, is mixed with the next one. Two years of hourly bars give about 500 trading days of returns, against the paper's 1,250. The evaluator's power on such a short record is low for a signal of this size (`papers/evaluator-calibration/`).

**ETFs (point 4).** The paper tests NYSE common stocks only, and excludes funds by its share codes. It finds the closing effect larger, relative to the rest of the day, for S&P 500 stocks. The authors link that to index funds trading at the close. That is about the stocks that funds trade, not about the funds' own prices. The paper says nothing about whether ETFs such as SPY show the pattern themselves.

**For #404 (Gao et al., 2018, `market-intraday-momentum.md`).** That paper finds that SPY's first half-hour predicts its last half-hour, the same day. This paper finds the first and last half-hours strongest across stocks, from day to day. Both point to trading at the open and the close. They measure different things: a time series of one fund within a day, and a cross-section of stocks across days.
