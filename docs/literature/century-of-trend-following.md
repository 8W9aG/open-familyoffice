# A Century of Evidence on Trend-Following Investing

**Citation.** Brian Hurst, Yao Hua Ooi and Lasse Heje Pedersen, all principals at AQR Capital Management. Pedersen is also at Copenhagen Business School and New York University. "A century of evidence on trend-following investing". *Journal of Portfolio Management* 44(1), 2017, pp. 15–29. [doi.org/10.3905/jpm.2017.44.1.015](https://doi.org/10.3905/jpm.2017.44.1.015). The journal details come from Crossref, and the published article is on [AQR's site](https://www.aqr.com/-/media/AQR/Documents/Insights/Journal-Article/AQR-JPM-Fall-2017.pdf). AQR manages trend-following funds. The data come from Datastream, Bloomberg, MSCI, Ibbotson, Global Financial Data, Commodity Systems and Citigroup. The early commodities come from the authors' own transcription of the Chicago Board of Trade's annual reports. No code is shared.

**Status.** **Planned.** #652 would backtest a trend rule on the repo's free instruments, and #654 would add this paper's crisis tables to the stress report. No code in the repo uses the paper yet.

**Read.** Read on 2026-11-29 from the published article on AQR's site, 16 pages. I extracted its text and read all of it. Its exhibits are images, so I read Exhibits 1, 7, 8 and B1 by OCR (Tesseract), and Exhibit 6 only as the text describes it. OCR can misread a digit: Exhibit 1's 1970s gross return came out as "274%", which the other columns show is 27.4%. I didn't read Exhibits 2 to 5 and 9 to 11, apart from the text's account of them.

## Summary

**Claim.** A simple trend-following strategy made money in every decade from 1880 to 2016, after estimated costs and fees. It did best in large up and down years for stocks. It was positive in 8 of the 10 largest drawdowns of a 60/40 portfolio, and adding it to that portfolio cut its worst drawdown.

**Method.**

- **Markets.** 67 markets: 29 commodities, 11 equity indices, 15 bond markets and 12 currency pairs. Futures are used where they exist. Before that, cash index returns are financed at local short rates. The commodities from 1877 to 1951 come from the Chicago Board of Trade's reports, transcribed by hand by two vendors and cross-checked.
- **The rule.** An equal mix of 1-, 3- and 12-month time-series momentum, as in Moskowitz et al. (2012). Each market is long after a positive excess return over the lookback, and short after a negative one. Each position targets the same volatility, and the whole portfolio targets 10% a year, from a three-year covariance matrix. It is rebalanced monthly.
- **Costs and fees.** One-way costs per asset class are AQR's own estimates, made in 2012, of costs for 2003 to 2016. They are doubled for 1993 to 2002, and multiplied by six for 1880 to 1992, after Jones (2002). Fees are 2% a year and 20% of gains, above a high-water mark. Roll costs aren't charged.
- **Checks.**
  - each signal alone, and with a month's lag.
  - each market alone, and the markets before 1985.
  - the 60/40 portfolio's worst drawdowns.
  - economic regimes, both at the same time and lagged a month.

**Findings, as the source reports them.** Annualised, 1880 to 2016, unless stated.

| Setting | Number | Value |
| --- | --- | --- |
| Full sample (Exhibit 1) | excess return: gross, after costs, after costs and fees | 18.0%, 11.0%, 7.3% |
| Full sample | volatility, Sharpe ratio after costs and fees | 9.7%, 0.76 |
| Full sample | correlation with US stocks, with US 10-year bonds | −0.01, −0.03 |
| Best decade, the 1970s | Sharpe ratio after costs and fees | 1.70 |
| Weakest decade, the 1910s | Sharpe ratio after costs and fees | 0.13 |
| 2010 to 2016 | Sharpe ratio after costs and fees | 0.41 |
| The 67 markets (Exhibit 3) | mean gross Sharpe ratio | about 0.4 |
| The 10 largest 60/40 drawdowns (Exhibit 6) | periods with a positive return | 8 of 10 |
| 60/40 alone (Exhibit 7) | max drawdown, Sharpe ratio | 62.3%, 0.39 |
| 80% 60/40 and 20% trend | max drawdown, Sharpe ratio | 50.2%, 0.55 |
| The strategy's largest drawdown (Exhibit 8) | size, months to trough and to recover | −24.7%, 16 and 26 |
| Its drawdown from March 2015 | size, recovered by the end of 2016 | −16.1%, no |
| One-way cost, equities (Exhibit B1) | 1880–1992, 1993–2002, 2003–2016 | 0.34%, 0.11%, 0.06% |

## Where the claims go beyond the evidence

**The early strategy couldn't have been traded.** The authors say so themselves: they are "not claiming that this strategy as described would have been implementable back in the 1880s". Equity index and bond futures didn't exist, and nor did modern financing. The returns before futures are cash index returns, financed at short rates. So the century shows that prices trended. It doesn't show that the strategy could have earned it.

**Costs are estimated, and they are the result's biggest input.** Costs take 7 points a year, from 18.0% gross to 11.0%. They rest on AQR's own 2012 estimates, and on a multiple from Jones (2002) for a century before. The authors say these carry "a significant amount of uncertainty". Roll costs aren't charged. The early commodity prices are averages of highs and lows, which no trade could get.

**The comparison with 60/40 isn't even.** Exhibit 7 adds trend following net of fees and costs to a 60/40 portfolio gross of both. That favours the 60/40 side, which is fair to the authors' claim. But its 60/40 also has no costs at all.

**The recent record is the weakest.** 2010 to 2016 has a Sharpe ratio of 0.41 after costs and fees, about half the full sample's. Its drawdown from March 2015 hadn't recovered by the end of the sample. The authors link weak periods to high correlations across markets, which rose from 2008 to 2014.

**The rule isn't a fresh choice.** The 1-, 3- and 12-month blend and the 10% target come from the authors' earlier work. The 1880 to 1984 sample is out of sample for Moskowitz et al. (2012), as the authors say. But the blend of three lookbacks was chosen with knowledge of the recent decades.

**Credit.** The authors state the limits of the early data, the uncertainty in costs and the excluded roll costs. They report the strategy's own worst drawdowns and their lengths, not only its best periods. They show each signal alone and with a lag, which weakens the shorter signals.

## Use in this repo

**The downside metrics (point 1).** The paper's evidence on drawdowns is two-sided. As a diversifier, the strategy cut a 60/40 portfolio's worst drawdown from 62.3% to 50.2% over the century. On its own, it lost up to 24.7%, and its drawdowns lasted up to 40 months to the trough. A strategy here judged on its own Sortino ratio and drawdown (`sortino-omega-intervals.md`, `maximum-drawdown.md`) faces the second picture. The pool score (`docs/soundness.md`, S2 to S4) judges the first, through crash correlation.

**How the early data were built, and the costs (point 2).** Before futures, returns are cash indices financed at short rates, and early commodity prices are averages of highs and lows. Costs before 1993 are six times AQR's 2012 estimates. The repo can't reproduce any of it on free data, and has no need to. The point for the repo is that trends existed in many markets for a long time, not that this strategy was tradable in 1880.

**The evidence and the case for the product (point 3).** The authors' firm sells this strategy, and the paper is written for investors.

- **The evidence:** the decade table, the per-market Sharpe ratios, the cost and fee accounting, and the strategy's own drawdowns. These are reported in full, weak decades included.
- **The case:** the framing of 60/40 against trend at net of fees on one side only, and the weight on crisis performance. The headline of profit "in each decade" is true, but the 1910s' Sharpe ratio is 0.13 and the 2010s' 0.41.

**A model for the stress report (point 4, #219, #654).** The stress report has three crisis windows, fixed in advance (`stress.CRISES`). The paper adds two tables that need no fixed windows:

- **Exhibit 6:** the strategy's return in each of the benchmark's 10 largest drawdowns. These are found in the benchmark, not in the strategy, so they can't be chosen to flatter it.
- **Exhibit 8:** the strategy's own 10 largest drawdowns, with the months to the trough and to recovery.

Issue #654 adds both, with the benchmark that the verdict already uses (#261).

**For the trend backtest (#652).** The paper's 1-, 3- and 12-month blend and its 10% target are a second rule, beside the 12-month rule of `time-series-momentum.md`. Each is one trial (#7). The paper's own costs for 2003 to 2016 are a check on the repo's cost model. For equities they are 0.06% one way, which #652 can compare with the repo's spread estimates for liquid ETFs (#255).
