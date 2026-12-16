# Does a Day-Old Weather Forecast Beat Kalshi's Prices for a Day's High Temperature?

A weather strategy must read forecasts as they were issued, because observations are known only afterwards and are revised for weeks. We survey the free sources. Apart from bulk model files, only Open-Meteo's archive of forecasts at fixed leads reaches back before 2024 for a US model, with the Global Forecast System (GFS) from March 2021. We then set that forecast against Kalshi's daily high-temperature markets in New York, Chicago, Miami and Austin, over 70,552 market decisions from August 2021 to December 2026. The market's price scores better than the forecast's chance: a Brier score of 0.143 against 0.173 the day before, and 0.152 against 0.203 on the day itself. The forecast still adds information to the price, with a logistic coefficient of 0.136 (standard error 0.018) at both times. But that information is worth at most 1.9 cents a contract at the quote's midpoint. A taker who buys the forecast's side pays half the spread and Kalshi's fee, and loses 2.3 to 3.3 cents a contract in each of six settings. The mean was a loss in every city and in every year from 2022, although some years and cities are not significant alone. Free, day-old forecasts do not beat these markets. The data survey points instead to recording forecasts live, and to three hypotheses for later tests.

**Status:** Preprint. Work left: #3267 (register the forecast archive as a dataset, and record forecasts live).

## Introduction

Weather moves prices in several markets. Gas and power demand follow heating and cooling. Crop yields follow rain, heat and frost. And prediction markets now list contracts that settle on the weather itself. A strategy that trades on the weather has one hard requirement: it must read the forecast that a trader could have read at the time, not the weather that happened. Observations are known only afterwards, and the public archives of observations are revised for up to two months. So a backtest that reads them on the day has look-ahead bias, which here means using a value before it was published. The open question for this project is therefore practical: which free data let a backtest read weather forecasts as they were issued, and does a forecast read that way carry information that a market lacks?

Kalshi's daily high-temperature markets make the second part of this question sharp. Each market pays one dollar if the day's high at one weather station, as the National Weather Service (NWS) reports it, falls in a range of about two degrees Fahrenheit. In the study's data, a market opens the day before and closes after midnight at the end of its day. Their outcome is the very variable that a numerical weather model forecasts, so a forecast's chance for each range can be set directly against the market's price. If a free forecast that anyone could read gives better chances than the price, then the market did not take in public information, and a taker who buys the forecast's side should earn money after the fee. If the price is better, then the market already holds the forecast and more.

The contributions are these:

- A survey of the free sources of weather observations and forecasts, with what each one keeps and whether a backtest can read it as of a past date (Table 1).
- A test on four of Kalshi's daily-high series of whether the market's price, the Global Forecast System's (GFS) forecast or a blend of the two scores best, at two decision times.
- A regression that asks whether the forecast adds information to the price, and a taker rule that buys the side that the forecast favours, net of Kalshi's fee, with its six trials counted.
- Three concrete hypotheses for later work on weather, each with its instrument, its data and its test.

The paper opens research question 17 in [`docs/research-questions.md`](../../docs/research-questions.md), which asks whether weather forecasts, recorded as issued, can earn money in markets that price the weather.

## Related work

The NOAA review in this repository ([`noaa.md`](../../docs/literature/noaa.md)) maps the agency's weather services. It finds that observations change for up to 60 days, that the NWS API keeps no forecast history, and that NOAA's cloud copy of the GFS keeps only 30 days. It concludes that the earliest honest signal is "the forecast as issued". This paper takes that conclusion as its starting point. It adds the one free archive that serves issued forecasts at a fixed lead through an API, with history before 2024. NCEI's archive of full GFS runs reaches further back, but only as bulk model files.

Bürgi et al. (2025, [review](../../docs/literature/kalshi-makers-takers.md)) study Kalshi's contracts from 2021 to April 2025. They find that prices predict outcomes, that cheap contracts win too rarely, which is the favourite–longshot bias, and that takers lose much more after fees than makers. Snowberg and Wolfers (2010, [review](../../docs/literature/favourite-longshot-bias.md)) trace that bias in horse racing to misjudged probabilities. Le (2026, [review](../../docs/literature/crowd-wisdom-calibration.md)) decomposes calibration on Kalshi and Polymarket by domain and horizon. Le reports a calibration slope of 0.69 to 0.97 for Kalshi's weather markets within 48 hours of resolution. A slope below one means that prices are too far from 50%. Page and Clemen (2013, [review](../../docs/literature/prediction-market-calibration.md)) find on Intrade that prices far from resolution sit too close to 50%. These studies measure calibration against outcomes. This paper adds an outside forecast, which tests whether the price holds public information, not only whether it is calibrated. Bixhili (2026, [review](../../docs/literature/kalshi-contract-efficiency.md)) tests rules on 244 Kalshi markets at the midpoint with no cost, at the midpoint with the taker fee, and at the bid or ask with the fee. Its costs make up 23% of one rule's loss. Table 5 below separates the costs in the same three steps. Kalshi's own documentation of its data ([review](../../docs/literature/prediction-market-data.md)) describes the live and historical tiers, the hourly bars of bids and asks, and the lack of a historical order book, which this study relies on.

Gneiting and Raftery (2007, [review](../../docs/literature/proper-scoring-rules.md)) set out the proper scoring rules that this paper uses, the Brier score and the logarithmic score. Their own example fits a Normal forecast of a weather variable around an ensemble mean, which is the form of the forecast's chance here. The repository's paper on the Cleveland Fed's inflation nowcast and Kalshi's CPI markets ([Does the Cleveland Fed's Inflation Nowcast Beat Kalshi's CPI Prices?](../kalshi-cpi-nowcast-value/README.md)) asks the same question of a different public forecast. Its method is the model for this one. Hirshleifer and Shumway (2003, [review](../../docs/literature/good-day-sunshine.md)) study weather as a mood effect on stock returns. That is a different channel, in which the weather does not settle the contract.

## Method

**Markets.** Kalshi is a US exchange for event contracts. Its daily-high series list, for each day $D$, about six markets on the high temperature at one station. One market pays if the high is at or below a low threshold, four pay if it falls in a two-degree range, and one pays if it is at or above a high threshold. The study reads four series, with their settlement stations: New York (Central Park), Chicago (Midway airport), Miami (Miami International airport) and Austin (Bergstrom airport). In the rules text that Kalshi's API gives, markets to April 2026 name the NWS daily climate report as the source. Later markets name The Weather Company, for the same station's report. The study reads every market of the four series from Kalshi's public API, in both its live tier and its historical tier. The markets of 2021 and 2022 have no strike fields, so their range comes from the text of the yes side, such as "91° or higher". A market's outcome is $y = 1$ if it paid and $y = 0$ if it did not.

**Prices.** The price of a market is the midpoint of its best yes bid and its best yes ask at the decision time. The study reads them from Kalshi's hourly candlesticks, which give the bid and the ask at the end of each hour. In the study's data, an hour with no change has no candle. So the quote at a decision is the last candle at or before it, and no older than six hours. A quote counts only if it is two-sided: a bid above zero and an ask below one dollar. The implied probability of a market is its price, because a contract pays one dollar.

**Forecasts.** The forecast comes from Open-Meteo's Previous Runs API, model `gfs_global`, at the coordinates of each station. For each hour, the API keeps "the value predicted 24 hours before valid time" (lead 1) and 48 hours before (lead 2). The forecast high $f_D$ is the highest of the 24 hourly values of the climate day. The study takes the climate day to run from midnight to midnight in local standard time. The check against Kalshi's outcomes below supports this choice. A day with a missing hour has no forecast. The study does not use Open-Meteo's `gfs_seamless`. Its documentation says only that it combines a provider's models. In the data, its lead-1 values from 2024 equal those of NCEP's High-Resolution Rapid Refresh model (`ncep_hrrr_conus`), so it changes the model in the middle of the sample.

**Decision times.** There are two. *The day before* is noon, local standard time, on day $D - 1$, and reads lead 2. *The day itself* is 10:00 local standard time on day $D$, and reads lead 1. At lead 2, the value for the last hour of day $D$ was predicted at 23:00 on $D - 2$, so the newest run behind any value started at least 13 hours before the decision. At lead 1 the margin is 11 hours. The archive gives no publication time. The study assumes that a run is public within these margins, which is a few hours more than the time that a model run takes to compute and publish. A trader at the decision could read newer runs than these. The test is therefore of a forecast that is a day old, which is the forecast that the archive can give at a fixed lead.

**The forecast's chance.** Let $e_t = h_t - f_t$ be the error of the forecast on day $t$, where $h_t$ is the high that NOAA's Applied Climate Information System (ACIS) reports for the station. For day $D$, the mean $b_D$ and the standard deviation $s_D$ of the errors come from the 365 days up to $D - 2$, with at least 90 errors. The chance that a market with integer range $[l, u]$ pays is

$$
q = \Phi\left(\frac{u + 0.5 - f_D - b_D}{s_D}\right) - \Phi\left(\frac{l - 0.5 - f_D - b_D}{s_D}\right),
$$

where $\Phi$ is the standard Normal distribution function. The half degrees turn the integer range into a range of real values. ACIS gives the final, revised high, so the model of day $D$ reads values that were revised after $D - 2$. This affects only the error model's fit, not the outcome, which is Kalshi's own.

**Scores.** A scoring rule rates a chance $p$ against the outcome $y$. The Brier score is the mean of $(p - y)^2$, and the logarithmic score is the mean of $-y \ln p - (1 - y)\ln(1 - p)$, with $p$ clipped to $[0.01, 0.99]$. Lower is better for both. A forecast is calibrated when, among the markets to which it gives a chance near $p$, a share near $p$ pays. The blend is the mean of the price and the forecast's chance.

**Regression.** A logistic regression of $y$ on the log odds of the price and of the forecast's chance asks whether the forecast adds information to the price. If the price holds all that the forecast holds, the forecast's coefficient is zero. The standard errors are clustered by city and day, because the markets of one day settle on one high.

**The taker rule.** A taker trades against a resting order. The rule buys yes at the ask $a$ when $q - a \geq g$, and buys no at $1 - b$, where $b$ is the bid, when $b - q \geq g$. The gap $g$ is 5, 10 or 15 cents. Kalshi charges a taker $0.07 \, C P (1 - P)$ dollars on $C$ contracts at price $P$, rounded up to the next cent (Bürgi et al., 2025). Kalshi's API gives each of the four series this fee, with a multiplier of 1, in December 2026. The study applies it to every year. The study charges each contract its share of the fee on 100 contracts, the repository's cost model for Kalshi. The profit of a contract is its payout less its price and its fee. The mean profit has a standard error clustered by city and day. Three gaps at two decision times make six trials. The rule has no other parameter, and the study ran no other rule.

**No animation.** The paper has no moving figure. Its results are scores and profits over a fixed sample, with no change over time or training to show.

## Which weather data are point in time?

A weather strategy needs two kinds of data. The first is the observation that settles a contract or that moves a price, such as a station's daily high. The second is the forecast that a trader could read before the decision. Only an archive of forecasts as they were issued gives the second without look-ahead bias, because a forecast made today for last week reads observations that a trader did not have. Table 1 sets out the free sources that the repository can reach, with what each one keeps and whether it is point in time.

**Table 1.** Free sources of weather observations and forecasts, what each keeps, and whether a backtest can read it as of a past date. The facts come from the NOAA review ([`noaa.md`](../../docs/literature/noaa.md)) and from Open-Meteo's documentation, read on 16 December 2026.

| Source | What it holds | History | Point in time? |
| --- | --- | --- | --- |
| NOAA GHCN-Daily, CDO and ACIS | station observations, such as the daily high | decades | No: values change for up to 60 days, and the pages do not say how to read a past version |
| NWS daily climate report (CLI) | the station high that settles Kalshi's markets to April 2026 | the report of the day | Yes on the day, but the sources read give no archive of the reports as issued |
| NWS API forecasts | 12-hour periods for seven days | none | Only if recorded live |
| CPC degree days and 6–10, 8–14 day outlooks | heating and cooling degree days, and outlooks | degree days from 1997, labelled preliminary | Unknown: the archive page refused the read |
| GFS on NOAA's cloud copy | full model runs | trailing 30 days | Yes, but too short to backtest |
| GFS at NCEI | full model runs, 0.5° | forecasts from October 2006, about two years online | Yes, in bulk GRIB files |
| Open-Meteo Previous Runs | each variable at a fixed lead of 1 to 7 days | GFS 2 m temperature from March 2021, most models from January 2024 | Yes, at a stated lead |
| Open-Meteo Single Runs | the full horizon of one run, by its start time | most models from 2 April 2026, ECMWF IFS from 14 March 2024 | Yes |
| Open-Meteo Historical Forecast | the first hours of each run, stitched | GFS from 23 March 2021, ECMWF IFS from 2017 | No: it is a near-analysis, not a forecast at a lead |
| ERA5 reanalysis | a model's best estimate of past weather | from 1940 | No |

## Do the data line up?

The first check is that the study reads each market as Kalshi settled it. For each market of the day itself with an ACIS high, the study asks whether the high falls in the market's range, and compares that with Kalshi's outcome. The two agree in 99.97% of 35,440 markets, and in at least 99.7% in each year from 2021 to 2026. So the ranges that the study reads from the strike fields and from the 2021–22 subtitles match the outcomes, and the ACIS high is the high that settled the markets in almost every case.

The sample runs from August 2021 to 15 December 2026 for New York and Chicago, and from May 2023 for Miami and Austin (Table 2). The day before, 81% of the 35,106 markets had a two-sided quote at noon. On the day itself, 62% of 35,446 markets had one at 10:00, because many ranges are already near zero or one by then. The mean spread between the bid and the ask was 5.8 to 6.5 cents the day before, and 7.4 to 14.1 cents on the day itself.

**Table 2.** The sample by city and decision time. A quote is two-sided when its bid is above zero and its ask is below one dollar. The error is the ACIS high less the GFS forecast high, over every day of the sample, in degrees Fahrenheit.

| City | Decision | Days | Markets | Quoted | Mean spread | Error mean | Error s.d. |
| --- | --- | --- | --- | --- | --- | --- | --- |
| New York | day before | 1,911 | 9,881 | 8,086 | 5.9c | −0.20 | 3.95 |
| New York | day of | 1,932 | 9,982 | 6,255 | 9.9c | −0.35 | 3.65 |
| Chicago | day before | 1,904 | 9,902 | 8,278 | 6.5c | 0.95 | 3.79 |
| Chicago | day of | 1,919 | 9,979 | 6,197 | 10.9c | 1.04 | 3.13 |
| Miami | day before | 1,278 | 7,664 | 5,752 | 6.0c | 0.01 | 2.23 |
| Miami | day of | 1,292 | 7,748 | 4,175 | 14.1c | −0.03 | 2.11 |
| Austin | day before | 1,277 | 7,659 | 6,325 | 5.8c | −0.68 | 3.94 |
| Austin | day of | 1,290 | 7,737 | 5,276 | 7.4c | −0.39 | 3.55 |

The GFS forecast high misses the station's high by two to four degrees on a typical day. The standard deviation of its error is 3.1 to 4.0 degrees in New York, Chicago and Austin, and 2.1 to 2.2 degrees in Miami, where the weather varies less. The forecast one day ahead is better than the forecast two days ahead in every city, as it should be. A market's range is two degrees wide, so a forecast with a three-degree error cannot pick the range with confidence. That is the scale against which the price must be judged.

## Which chance scores better: the price or the forecast?

The price scores better than the forecast at both decision times, by both scoring rules (Table 3). The day before, the price's Brier score is 0.143 against the forecast's 0.173. On the day itself it is 0.152 against 0.203. The blend of the two scores between them, and worse than the price alone. The order is the same in each of the four cities (Appendix, Table 6).

**Table 3.** The Brier and logarithmic scores of each chance, over the markets with a two-sided quote. Lower is better.

| Decision | Markets | Price, Brier | Forecast, Brier | Blend, Brier | Price, log | Forecast, log | Blend, log |
| --- | --- | --- | --- | --- | --- | --- | --- |
| day before | 28,441 | 0.143 | 0.173 | 0.149 | 0.439 | 0.538 | 0.460 |
| day of | 21,903 | 0.152 | 0.203 | 0.161 | 0.457 | 0.615 | 0.487 |

Figure 1 shows why. The price is close to calibrated: in each band of price, the share of markets that paid is within about six points of the band's mean price, and within two points in most bands. Cheap markets paid a little less often than their price, 1.8% against 3.0c in the lowest band the day before. This is the direction of the favourite–longshot bias that Bürgi et al. (2025) report on Kalshi, but much smaller than the bias they find across all its contracts. The forecast's chance, in contrast, is far too confident. Of the 119 markets to which it gave a chance near 0.89 the day before, only 49.6% paid. Of the 3,586 to which it gave about 0.02, 9.4% paid. The Normal error model, fitted on a year of errors, puts too much chance on the range nearest the forecast high. One spread for every season is too narrow in the seasons with larger errors, and the errors have heavier tails than a Normal distribution. Gneiting and Raftery (2007) find a related fault in their weather example, in which a Normal forecast's spread had to be widened before it scored well.

![Figure 1](media/calibration.svg)

**Figure 1.** The share of markets that paid, against the mean chance of each band, for the price (filled) and the forecast's chance (open), the day before and on the day itself. A chance on the diagonal comes true as often as it says.

## Does the forecast add information to the price?

A worse score does not mean that the forecast holds nothing that the price lacks. The logistic regression asks this directly (Table 4). At both decision times, the price's coefficient is close to one, and the forecast's coefficient is 0.136, with a clustered standard error of 0.018. That is 7.7 standard errors from zero. So, at a fixed price, a forecast that doubles its odds for a market raises the odds that the market pays by about 10%. The price holds most of what the forecast holds, but not all of it.

**Table 4.** The logistic regression of the outcome on the log odds of the price and of the forecast's chance, with standard errors clustered by city and day.

| Decision | Markets | Clusters | Intercept | Price | Forecast |
| --- | --- | --- | --- | --- | --- |
| day before | 28,441 | 6,264 | 0.203 (0.032) | 1.042 (0.021) | 0.136 (0.018) |
| day of | 21,903 | 6,133 | 0.050 (0.028) | 0.970 (0.019) | 0.136 (0.018) |

The coefficient is the same at the two decision times, although by the morning of the day itself the market has had a day more of observations and newer runs. A trader at noon on the day before can read runs that started at least 13 hours after the runs behind the lead-2 values, and a trader at 10:00 on the day itself can read the morning's observations. That the old forecast still adds information suggests that the market under-weights the model's forecast, or that a station's own model error is not fully priced. It does not show that a trader can earn this information, which is the next question.

## Does buying the forecast's side pay after costs?

It does not. The taker rule lost money at each of its six settings (Table 5 and Figure 2). The loss was 2.3 to 3.3 cents a contract, on mean prices of 39 to 48 cents. Each loss is at least 5.6 standard errors from zero, with errors clustered by city and day. The loss held in every year from 2022 to 2026 and in every city (Appendix, Table 7). Only in 2021, with 150 to 250 trades a setting, did any setting have a positive mean, and no 2021 mean was more than 1.04 standard errors from zero.

**Table 5.** The taker rule at each gap and decision time. The profit is a contract's mean, in cents, net of Kalshi's taker fee unless stated, with its t-statistic clustered by city and day. "At the midpoint" prices each trade at the quote's midpoint, with no fee.

| Decision | Gap | Trades | Yes share | Mean price | Mean fee | At the midpoint | Before the fee | After the fee |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| day before | 0.05 | 17,958 | 36% | 48.1c | 1.16c | 0.1 (t 0.4) | −2.0 (t −7.4) | −3.2 (t −11.7) |
| day before | 0.10 | 12,822 | 34% | 47.3c | 1.23c | 0.2 (t 0.6) | −1.9 (t −5.6) | −3.1 (t −9.2) |
| day before | 0.15 | 8,480 | 34% | 45.2c | 1.28c | 0.0 (t 0.1) | −2.0 (t −4.6) | −3.3 (t −7.4) |
| day of | 0.05 | 14,653 | 38% | 39.6c | 1.16c | 0.9 (t 3.0) | −2.1 (t −7.3) | −3.3 (t −11.3) |
| day of | 0.10 | 11,579 | 34% | 38.9c | 1.23c | 1.3 (t 3.7) | −1.7 (t −5.0) | −2.9 (t −8.5) |
| day of | 0.15 | 9,001 | 29% | 39.0c | 1.31c | 1.9 (t 4.6) | −1.0 (t −2.5) | −2.3 (t −5.6) |

The three columns of profit separate the signal from the costs. At the quote's midpoint, the forecast's side earned nothing the day before, and 0.9 to 1.9 cents on the day itself, rising with the gap. That is the forecast's information, as the regression measured it, turned into cents. But a taker does not trade at the midpoint. Crossing half the spread cost about 2 to 3 cents, which already made every setting lose before the fee. Kalshi's fee then cost another 1.2 to 1.3 cents. The rule bought mostly the no side, at 62% to 71% of its trades, which suggests that the forecast's main use is to say which ranges the price makes too likely.

![Figure 2](media/taker.svg)

**Figure 2.** The taker rule's mean profit a contract, in cents, at each gap and decision time: at the quote's midpoint (open circle), at the ask or the bid before the fee (filled circle), and net of the fee (bar).

Six trials were run, and all six lost. A correction for multiple testing, such as the deflated Sharpe ratio that the repository uses for its strategies, can only make a result weaker, so none is needed to reject the rule. The rule is not a registered strategy, and the study does not run it through the repository's harness. The one positive measure, the profit at the midpoint on the day itself, is not a tradable return.

## Discussion

The results fit one picture. Kalshi's temperature markets are close to calibrated, with a favourite–longshot bias far smaller than the one that Bürgi et al. (2025) find across Kalshi. They hold most of what a day-old GFS forecast holds. The forecast is a much worse chance on its own, because a simple Normal error model around a single model run is too confident. Yet the forecast is not redundant: at a fixed price, it still moves the odds that a market pays. This is the pattern of a market that is efficient in the weak sense only up to its costs. The information that is left over is smaller than the spread plus the fee, so no taker can earn it.

Other explanations deserve weight. The first is that the forecast's leftover information is the error model's work, not the forecast's. A station-specific bias, such as Chicago's mean error of about one degree, is known to a careful trader, and the error model removes it. If the market prices a station's raw model forecast without that correction, the regression would show the correction as information. The second is staleness in the price. A quote at the end of an hour can be up to six hours old, and a stale price is easy to beat at its midpoint. The rule then could not have traded at that price, and the taker results already charge the spread. The third is that the gain at the midpoint is a maker's gain, not a taker's. A trader who rests an order at the midpoint and is filled earns it only if the fills are not chosen by better-informed takers. Bürgi et al. (2025) find that makers on Kalshi lose much less than takers, which makes this a hypothesis worth testing (H1 below), not a result.

Le (2026) reports calibration slopes of 0.69 to 0.97 for Kalshi's weather markets within 48 hours, which means prices a little too far from 50%. This study does not fit that slope, and its measures are not the same: Le weights trades by contracts and keeps prices from 5c to 95c. The regression's price coefficient, 0.97 to 1.04 with the forecast held fixed, and the cheap markets that paid less than their price, both suggest prices about as confident as they should be, or a little less. Page and Clemen (2013) find that prices far from resolution sit too close to 50%. These markets resolve within two days, so that effect has little room here.

The survey matters more for the project than the test. Every weather idea in the issue that motivated this paper needs a forecast as issued. Of the free sources that serve a forecast at a fixed lead, only Open-Meteo's archive reaches back before 2024 for a US model, and only for the GFS. NCEI's GRIB archive is the alternative, at the cost of handling full model files. The NWS keeps no forecast history, and NOAA's cloud copy of the GFS keeps 30 days. So the project's only path to a longer and better record is to record forecasts itself, on its tick, from now on. #3267 registers the archive and starts that record.

## Which weather hypotheses can the project test next?

The survey and the test point to three hypotheses that the free data can support. Each one names its instrument, its data and the result that would refute it.

**H1. A newer forecast, or a maker's order.** The test above reads a forecast that is a day old at the decision, and trades as a taker. The hypothesis is that a forecast read at the decision, from the newest run or a blend of models, gives better chances than the price. A second form is that a maker who rests orders on the forecast's side earns the midpoint's gain. The instruments are Kalshi's daily-high series. The data are Open-Meteo's Single Runs API, which keeps each run from 2 April 2026, and a live record of the NWS and GFS forecasts on the repository's tick. The test is the regression and the trading rule above, with the trials counted. A forecast coefficient whose interval holds zero, or a loss after fees, refutes it. Kalshi has no historical order book, so a maker's fills can only be tested forward.

**H2. Revisions of the degree-day forecast move natural gas.** A heating degree day is the amount by which a day's mean temperature falls below 65°F, and a cooling degree day the amount by which it rises above it. Gas demand follows them. The hypothesis is that the change in the population-weighted degree-day forecast for the next two weeks, from one run to the next, predicts the next day's return of the front natural gas future, beyond the season and the futures curve. The data are the same lead-time archive at the main gas-consuming cities, from March 2021, and the futures prices that the repository already holds. The NOAA review notes a working paper that finds forecast temperatures, not observed ones, move Henry Hub futures, but its authors are unverified and the review read only summaries of it. The test is a walk-forward regression, and a rule that follows the sign of the revision, against a seasonal baseline. No out-of-sample power after the season is removed refutes it.

**H3. Growing-season forecasts move grains.** The hypothesis is that forecasts of heat and dry weather in the US corn belt in July and August predict the returns of corn and soybean futures over the next week. The data are the lead-time archive at a grid of corn-belt points, from March 2021. The test is as for H2. Five growing seasons give little power, so every choice of region, threshold and lead counts as a trial.

## Limitations

- **A day-old forecast.** The archive gives the forecast at a fixed lead, so the forecast that the study reads is older than the newest run at each decision. A trader with the newest run may do better. The study measures what a free, archived forecast can do, not what the best forecast can do.
- **One model at a grid point.** The forecast is the GFS alone, at the model's grid point nearest the station, as the highest of 24 hourly values. An ensemble, a blend of models, or a statistical correction for the station would forecast better.
- **A simple error model.** The forecast's chance assumes a Normal error with one mean and spread over the past year. The errors vary by season and have heavier tails, which is part of why the chance is too confident. A better model would change the scores, but the regression already gives the forecast its best linear weight.
- **The archive's own record.** Open-Meteo's documentation describes the archive as "Data from past model runs" but does not state that the values are unmodified as issued. The archive gives no publication time, so the study infers from the lead alone that each run behind a value was public at the decision.
- **Quotes, not fills.** The price is the last hourly quote, up to six hours old, and the study does not know the size at the bid or the ask. The taker results assume that the trade filled at the quote. The fee is charged on a 100-contract order.
- **A changed source.** Kalshi's rules named the NWS daily climate report until April 2026 and The Weather Company after that. The study checks outcomes against ACIS, which agrees in 99.97% of markets, but the rare disagreements may come from that change or from revisions.
- **A choice made after an early result.** The study first read Open-Meteo's `gfs_seamless` blend and only the live tier of quotes, and saw that run's result before it fixed the data. The fixes do not change the rules or their six trials, and the issue's thread records them.
- **Four cities, five years.** The sample has four stations and no climate extreme that the study tests on its own.

## Conclusion

A free GFS forecast, read from an archive as it was issued a day or two before, does not beat Kalshi's prices for a day's high temperature. The price is the better chance. The forecast still adds a little information, but that information is worth less than the half-spread and the fee that a taker pays. The more useful finding for weather strategies is about data. Apart from bulk model files, a backtest can read issued forecasts at a fixed lead for a US model only from March 2021, through one archive. So the project must record its own forecasts from now on to test anything better.

## References

- Bürgi, C., Deng, W., & Whelan, K. (2025). *Makers and takers: The economics of the Kalshi prediction market*. UCD Centre for Economic Research Working Paper WP25/19. [ucd.ie](https://www.ucd.ie/economics/t4media/WP2025_19.pdf).
- Bixhili, C. (2026). *Contract-level informational efficiency in prediction markets: Measurable ex post, not predictable ex ante*. SSRN preprint 7673098. [papers.ssrn.com](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7673098).
- Gneiting, T., & Raftery, A. E. (2007). *Strictly proper scoring rules, prediction, and estimation*. Journal of the American Statistical Association, 102(477), 359–378. [doi.org/10.1198/016214506000001437](https://doi.org/10.1198/016214506000001437).
- Hirshleifer, D., & Shumway, T. (2003). *Good day sunshine: Stock returns and the weather*. The Journal of Finance, 58(3), 1009–1032. [doi.org/10.1111/1540-6261.00556](https://doi.org/10.1111/1540-6261.00556).
- Le, N. A. (2026). *Decomposing crowd wisdom: Domain-specific calibration dynamics in prediction markets*. arXiv preprint. [arXiv:2602.19520](https://arxiv.org/abs/2602.19520).
- Page, L., & Clemen, R. T. (2013). *Do prediction markets produce well-calibrated probability forecasts?* The Economic Journal, 123(568), 491–513. [doi.org/10.1111/j.1468-0297.2012.02561.x](https://doi.org/10.1111/j.1468-0297.2012.02561.x).
- Snowberg, E., & Wolfers, J. (2010). *Explaining the favorite–long shot bias: Is it risk-love or misperceptions?* Journal of Political Economy, 118(4), 723–746. [doi.org/10.1086/655844](https://doi.org/10.1086/655844).

## Appendices

### Reproduce

The study pulls every source into a local cache, `~/.cache/open-familyoffice/weather-study`, which is never committed or published. The sources are Kalshi's public API (no key), Open-Meteo's Previous Runs API (`https://previous-runs-api.open-meteo.com/v1/forecast`, model `gfs_global`, data under CC BY 4.0 as its [licence page](https://open-meteo.com/en/licence) states, "Weather data by Open-Meteo.com"), and NOAA ACIS (`https://data.rcc-acis.org/StnData`, stations NYC, MDW, MIA and AUS). Kalshi limits its historical candlestick endpoint, so the first pull takes about three hours at four requests a second. A rerun reads the cache.

```bash
uv run python scripts/weather_kalshi_study.py      # results.jsonl
uv run python scripts/paper_figures.py             # the figures
```

The study has no random draws. The models that wrote this paper are Anthropic's Claude models, run as the repository's agents: they chose the test, wrote its code and this text, and ran the checks. No person reviewed the text before it was merged.

### Scores by city

**Table 6.** The Brier score of the price and of the forecast's chance in each city, over the markets with a two-sided quote.

| Decision | City | Markets | Price | Forecast |
| --- | --- | --- | --- | --- |
| day before | New York | 8,086 | 0.146 | 0.183 |
| day before | Chicago | 8,278 | 0.149 | 0.175 |
| day before | Miami | 5,752 | 0.135 | 0.163 |
| day before | Austin | 6,325 | 0.137 | 0.167 |
| day of | New York | 6,255 | 0.155 | 0.217 |
| day of | Chicago | 6,197 | 0.150 | 0.203 |
| day of | Miami | 4,175 | 0.156 | 0.198 |
| day of | Austin | 5,276 | 0.145 | 0.190 |

### The taker rule by year and by city

**Table 7.** The taker rule's mean profit a contract after the fee, in cents, with its clustered t-statistic in brackets, by year.

| Decision | Gap | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| day before | 0.05 | −0.1 (−0.0) | −3.1 (−2.7) | −3.5 (−5.2) | −3.4 (−5.5) | −3.1 (−6.0) | −3.1 (−6.6) |
| day before | 0.10 | 1.4 (0.4) | −2.7 (−2.1) | −3.3 (−3.7) | −3.6 (−4.6) | −2.9 (−4.5) | −3.3 (−5.7) |
| day before | 0.15 | 4.3 (1.0) | −3.3 (−2.1) | −2.3 (−2.0) | −3.5 (−3.5) | −3.5 (−4.0) | −4.1 (−5.3) |
| day of | 0.05 | −1.2 (−0.5) | −1.3 (−1.2) | −4.1 (−5.0) | −4.8 (−6.6) | −3.6 (−7.0) | −2.5 (−5.0) |
| day of | 0.10 | −0.9 (−0.3) | −1.0 (−0.8) | −3.6 (−3.7) | −4.6 (−5.2) | −3.4 (−5.5) | −2.1 (−3.5) |
| day of | 0.15 | −1.2 (−0.4) | −0.2 (−0.1) | −2.4 (−2.1) | −3.9 (−3.7) | −2.9 (−3.8) | −1.9 (−2.6) |

**Table 8.** The same, by city.

| Decision | Gap | New York | Chicago | Miami | Austin |
| --- | --- | --- | --- | --- | --- |
| day before | 0.05 | −3.7 (−8.1) | −2.1 (−3.9) | −4.1 (−5.9) | −3.0 (−5.8) |
| day before | 0.10 | −3.7 (−6.5) | −1.8 (−2.6) | −3.5 (−4.0) | −3.8 (−5.6) |
| day before | 0.15 | −4.1 (−5.3) | −1.5 (−1.7) | −3.5 (−3.3) | −4.2 (−4.8) |
| day of | 0.05 | −3.0 (−5.8) | −3.8 (−6.7) | −3.8 (−4.8) | −2.7 (−5.0) |
| day of | 0.10 | −3.2 (−5.3) | −3.2 (−4.8) | −3.1 (−3.4) | −2.2 (−3.3) |
| day of | 0.15 | −2.1 (−2.8) | −2.8 (−3.4) | −2.4 (−2.3) | −2.1 (−2.7) |
