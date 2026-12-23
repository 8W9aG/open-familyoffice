# Assessing the Profitability of Intraday Opening Range Breakout Strategies

**Citation.** Ulf Holmberg (Umeå University), Carl Lönnbark (Umeå University) and Christian Lundström (Umeå University). "Assessing the profitability of intraday opening range breakout strategies". *Finance Research Letters* 10(1), 2013, pp. 27–33. [doi.org/10.1016/j.frl.2012.09.001](https://doi.org/10.1016/j.frl.2012.09.001). The journal details come from RePEc and Crossref. The data are daily open, high, low and close prices of U.S. crude oil futures from Commodity Systems Inc. (CSI), which require a licence. The authors share no code.

**Status.** **Used.** The repository's opening range breakout paper (`papers/opening-range-breakout/README.md`) cites this study for breakout testing. It also uses 2013 as an out-of-sample split date.

**Read.** Read on 2026-12-23 from Umeå University working paper metadata, RePEc abstracts, and public excerpts via web search. I did not read the full published PDF behind Elsevier's paywall. Table 1 statistics come from Umeå University text excerpts. I omit sub-period return numbers that lack verbatim verification.

## Summary

**Claim.** Mechanical opening range breakout (ORB) rules on U.S. crude oil futures earn statistically significant positive intraday returns that exceed a fair-game null. Profitability concentrates in high-volatility regimes rather than appearing uniformly across decades.

**Method.**

- **The data.** Roll-adjusted U.S. crude oil futures daily open, high, low and close prices from CSI, covering 30 March 1983 to 26 January 2011 (6,976 trading days).
- **The rule.** Enter a long or short intraday position when price crosses a volatility-scaled threshold above or below the open. Close the position at day-end.
- **Statistical test.** A bootstrap procedure resamples daily return vectors $[R_{o,t}, R_{h,t}, R_{l,t}, R_{c,t}]$ with replacement to form an empirical null distribution for breakout returns and success rates.

**Findings, as the source reports them.** Daily crude oil futures return series, 30 March 1983 to 26 January 2011.

| Setting | Number | Value |
| --- | --- | --- |
| Sample size (Table 1) | trading days | 6,976 |
| Daily return series (Table 1) | mean, std. dev. | 0.02, 0.72 |
| Daily return series (Table 1) | skewness, kurtosis | 0.16, 10.26 |
| Daily return series (Table 1) | min, max | −6.06, 9.90 |

## Where the claims go beyond the evidence

**Daily OHLC bars hide intrabar path order.** The study tests an intraday breakout rule using daily open, high, low and close prices rather than minute-level bars. When a day breaches both upper and lower breakout thresholds, daily bars cannot tell which level triggered first.

**One commodity futures contract.** The empirical test covers only U.S. crude oil futures. Equity index futures such as `ES` and `NQ` have different microstructure, lower overnight-to-intraday variance ratios, and stronger institutional close flows.

**Transaction costs and slippage are thin.** Breakout stop orders execute during fast directional moves where realised slippage exceeds the quoted bid-ask spread. Without tick-level or minute-level fill modelling, gross daily-bar profitability overstates live net returns.

**Credit.** The authors recognise that standard $t$-tests fail under fat tails (kurtosis 10.26) and introduce a joint OHLC bootstrap test. They also note that breakout gains cluster in high-volatility periods.

## Use in this repo

**Out-of-sample split date.** The paper appeared in 2013 on data ending January 2011. Our opening range breakout paper (`papers/opening-range-breakout/README.md`) uses 2013 as its first out-of-sample boundary on 27 years of 5-minute data.

**Minute-bar resolution removes OHLC ambiguity.** Our study uses 5-minute regular-session bars for `SPY` and `QQQ` (2000 to 2026) and hourly bars for `ES=F` and `NQ=F` (2024 to 2026). This measures exact range formation, breakout timing, stop-loss hits, and time in market.
