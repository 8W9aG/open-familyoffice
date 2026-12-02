# Equity index futures held overnight only

Draw `draw-1202052531`: an explore draw for an hourly strategy in the futures market. This thesis was written before any test.

## The claim

Most of the US equity premium is earned overnight, between the cash market's close and its next open, not during the trading day. Equity index futures trade nearly around the clock, so they can hold the overnight hours alone. Hold E-mini S&P 500 (ES) and Nasdaq-100 (NQ) futures from 16:00 to 09:00 New York time and bills during the day, and earn a higher Sharpe ratio than holding them all the time.

## The mechanism

Lou, Polk and Skouras find a tug of war: some investors, such as retail traders and those who trade at the open, push prices one way overnight, and others, such as institutions trading through the day, push them the other way. For the market as a whole, the average overnight return is larger than the intraday one. News that arrives outside trading hours, and the risk of holding through it, may also carry a premium. The ones who pay it are the investors who close positions at the end of each day to avoid overnight risk.

## The sources

- Lou, D., Polk, C. and Skouras, S. (2019). A tug of war: Overnight versus intraday expected returns. *Journal of Financial Economics* 134(1), 192–213. Reviewed in `docs/literature/overnight-intraday-tug-of-war.md`. Its Table 2 gives the CRSP value-weighted market an average return of 0.55% a month overnight and 0.38% intraday. Its overnight and intraday are measured on stocks, from close to open.
- `precious-metals-overnight` tests an overnight rule on GLD and SLV.

## The exact rule

- Tickers: ES and NQ, Yahoo's continuous front-month futures, hourly bars.
- Horizon: hourly.
- Signal: hold while `clock(America/New_York) >= $evening or clock(America/New_York) < $morning`, with `evening: 15` and `morning: 8`. A bar's position is held from its close to the next bar's close, so acting on the bars that start from 15:00 to 07:00 holds the futures from 16:00 to 09:00. The cash market opens at 09:30, so the last half hour before the open is out.
- Sizing: equal shares of the two, long only, and bills during the day.
- Benchmark: the default, 1/N of the two held all the time.

Yahoo keeps about two years of hourly bars, so the sample is short.

## The result expected, and what refutes it

Expected: a higher net Sharpe ratio than holding the two all the time, since the overnight hours carry most of the return with less of the volatility.

Refuted if the net Sharpe ratio is at or below the benchmark's, or the mean excess over bills after costs is at or below zero, or the deflated Sharpe ratio is below the harness's level. The rule trades twice a day, and futures' spreads come from the range estimator (#1175), so costs may decide it.
