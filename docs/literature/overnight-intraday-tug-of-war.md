# A Tug of War: Overnight versus Intraday Expected Returns

**Citation.** Dong Lou (London School of Economics and CEPR), Christopher Polk (London School of Economics and CEPR) and Spyros Skouras (Athens University of Economics and Business). "A tug of war: Overnight versus intraday expected returns". *Journal of Financial Economics* 134(1), 2019, pp. 192–213. [doi.org/10.1016/j.jfineco.2019.03.011](https://doi.org/10.1016/j.jfineco.2019.03.011). The journal details come from Crossref, and the published version is on [Polk's LSE page](https://personal.lse.ac.uk/polk/research/TugOfWar.pdf). The data are CRSP, Compustat, NYSE TAQ, Thomson Financial's institutional holdings and Thomson Reuters Tick History, which all need licences. The first page states no funding. No code is shared.

**Status.** **Used.** [`open_familyoffice/overnight/split.py`](../../open_familyoffice/overnight/split.py) (#648) splits each daily strategy's return into its overnight and intraday parts, as the paper defines them. The evaluation reports each part's mean and its CAPM alpha against SPY's same part. These change no verdict.

**Read.** Read on 2026-11-29 from the published version on Polk's page, 22 pages. I extracted its text and read Sections 1 to 4.2.3 and Section 5, and the text of Sections 4.2.4 to 4.5. I read Tables 1 to 3 in the source's own text, and Table 2 only where the text quotes it. I didn't see the figures or the Internet Appendix.

## Summary

**Claim.** Stocks' overnight returns persist from month to month, and so do their intraday returns, while each part reverses the other. That suggests clienteles that trade at the open and others that trade later. The split explains strategies too. Momentum and short-term reversal earn all their abnormal return overnight. Size, value, profitability, investment, beta, idiosyncratic volatility, issuance and accruals earn theirs intraday, often with an overnight part of the opposite sign. A strategy's "tug of war", the gap between its two parts, forecasts its next month's close-to-close return.

**Method.**

- **The split.** For each stock and day, the intraday return is the close over the open, less 1. The open is the volume-weighted price of the first half-hour, 9:30 to 10:00, from TAQ. The overnight return is $(1 + r_{\text{close-to-close}})/(1 + r_{\text{intraday}}) - 1$, so splits and dividends fall overnight. Each part is compounded within the month.
- **The sample.** US stocks from CRSP and Compustat, 1993 to 2013, without stocks under \$5 or in the bottom NYSE size quintile. Nine non-US markets come from Tick History.
- **Strategies.** Value-weighted long-short decile portfolios on NYSE breakpoints, rebalanced monthly, for 14 strategies. Time-series momentum uses 22 equity index futures, 1996 to 2016.
- **Statistics.** t-statistics with standard errors corrected for serial dependence, with 12 lags.

**Findings, as the source reports them.** Monthly, 1993 to 2013, unless stated.

| Setting | Number | Value |
| --- | --- | --- |
| Long-short on last month's overnight return (Table 1) | overnight return, t | 3.47%, 16.57 |
| The same | intraday return, t | −3.24%, −9.34 |
| Long-short on last month's intraday return | intraday return, t | 2.19%, 6.72 |
| The same | overnight return, t | −1.81%, −8.44 |
| The same, with the quoted midpoint as the open | overnight 3-factor alpha, t | 1.88%, 8.75 |
| CRSP value-weighted market (Table 2) | intraday, overnight return | 0.38%, 0.55% |
| Size (ME) | intraday, overnight CAPM alpha | 0.43% (t = 1.85), 0.11% (t = 0.75) |
| Value (BM) | intraday, overnight CAPM alpha | 0.48% (t = 2.21), −0.10% (t = −0.67) |
| Momentum (MOM) | overnight, intraday CAPM alpha | 0.98% (t = 3.84), −0.02% (t = −0.06) |
| Momentum | Sharpe ratio, overnight against close-to-close | 0.77 against 0.31 |
| Industry momentum | overnight CAPM alpha | 1.07% (t = 6.47) |
| Time-series momentum, 22 index futures, 1996–2016 (Table 3) | overnight CAPM alpha | 1.40% (t = 3.24) |
| Nine non-US markets, overnight sort | overnight return, t | 2.31%, 6.90 |
| A one-standard-deviation rise in TugOfWar | next month's close-to-close return | about 1% higher |

## Where the claims go beyond the evidence

**No costs, and the strategies that would use the split trade twice a day.** Every return in the paper is gross. A strategy that holds only overnight, or only intraday, opens and closes each day. The authors suggest that this "may be profitable after transaction costs for execution-savvy short-term investors", without measuring it.

**The open is a half-hour average, not a price you can trade at.** The open is the first half-hour's volume-weighted price. A real trade at the open gets one price, not the half-hour's average. The authors report that the results survive the CRSP open, the first trade and the quoted midpoint. But the effect then roughly halves, from 3.47% to 1.88% a month in the midpoint check.

**Many strategies and splits, with no correction for the search.** Fourteen strategies, two parts each, nine other markets, and splits by news, institutions and size, with no multiple-testing correction. The main persistence results have t-statistics far beyond any correction. The weaker results, such as size's intraday alpha at t = 1.85, are not significant.

**Overnight includes the corporate actions.** Splits and dividends are put overnight by construction. The authors say they know of no exception, and that excluding months with dividends gives nearly the same result.

**Credit.** The authors test bid-ask bounce with the quoted midpoint, nine non-US markets, and news days. They give the market's own split as a natural benchmark.

## Use in this repo

**The split from Yahoo's daily bars (points 1 and 3, #272).** Yahoo's daily bars have Open and Close on the same day's split basis, and dividends as separate events (`fetchers.yahoo`, `actions.py`). So the intraday return, Close over Open less 1, is unaffected by splits. The overnight return then follows from the close-to-close return with the dividend added, as the paper defines it. Yahoo's Open is the official opening print, not the first half-hour's average. The paper's midpoint check suggests that roughly halves the effect. #648 adds the split to the evaluation of any daily strategy that fills at the close.

**Holding only overnight doesn't survive costs (point 2).** Momentum's overnight alpha is 0.98% a month. A long-short momentum book held only overnight opens and closes each day, about 21 times a month, on both legs. At a one-way cost of 5 bps, about four trades a day, the cost is about 4 × 5 × 21 = 420 bps a month. That is four times the overnight alpha. That is my own estimate, before the borrow fee. The paper's higher overnight Sharpe ratio, 0.77, is gross. The split is not a strategy for the repo on its own.

**It changes when a strategy trades (point 4).** The useful lesson is timing. The authors suggest that institutions trading at a lower frequency can use the results to time their orders. In their words, they can trade "at the open vs. close of trading".

- **Momentum strategies** (#122, #397, #408) earn overnight. A monthly rebalance that buys at the close, rather than at the next open, keeps the first night's return. The harness trades at a period's start, at the last known close, which is already this choice.
- **Value, size, quality and low-beta strategies** (#397, #398, #399) earn intraday, and lose overnight. For them, trading at the open would avoid the first night.
- **A test:** #648's split shows whether a strategy's return comes from the part that the paper expects. If a momentum strategy here earns intraday, its edge is not the one in the literature.

**Benchmark.** The market itself earns 0.55% overnight and 0.38% intraday a month. That is the natural split against which a strategy's own split should be read, as the authors do.
