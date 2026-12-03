# Equity index futures held overnight only

Draw `draw-1202052531`: an explore draw for an hourly strategy in the futures market. This thesis was written before any test.

## In brief

- **Claim:** Most of the US equity premium is earned overnight.
- **Rule:** Hold ES and NQ futures from 16:00 to 09:00 New York time, else bills.
- **Result:** Sharpe -0.83 against buy and hold's +0.47 from 2024 to 2026, with a drawdown of 23% against 24%; rejected.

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

## The result

The test: `scripts/backtest.py index-futures-overnight`, on Yahoo's hourly continuous ES and NQ futures from 2024-07-12 to 2026-12-02 (13,694 periods), with idle cash at the three-month bill rate and UK tax.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.727 against the level 0.95. StepM doesn't reject a zero alpha, and the mean excess over 1/N after costs and tax is −0.000016 a period.

| Metric | Strategy, net | 1/N of the two, held all the time |
| --- | --- | --- |
| Total | +11.2% | +31.5% |
| A year | +4.5% | +12.2% |
| Volatility | 13.7% | 19.3% |
| Sharpe ratio | +0.39 | +0.69 |
| Max drawdown | −21.5% | −23.5% |

The book was in the market 75.0% of the hours. Costs came to 41.0% of capital, 76% of the Sharpe ratio before costs.

**The thesis did not hold after costs, but did before them.** It named a net Sharpe ratio at or below the benchmark's as a refutation, and 0.39 is below 0.69. But costs take 76% of the Sharpe ratio before costs, which puts that ratio near 1.6, above the benchmark's 0.69, which pays almost no costs. So the overnight hours did earn more per unit of risk than holding all the time, as the paper says. Two trades a day on these costs ate it.

**The costs are likely overstated.** ES and NQ have no quoted spread in the registry, so theirs come from the range estimator, which #1175 found measures volatility on hourly bars, not the spread. An E-mini's quoted spread is one tick, a fraction of a basis point. With real costs, this rule might clear its benchmark, which a rerun after quoted spreads for futures would show.

## What it did without

- **Quoted spreads for futures.** ES and NQ are on the range estimate (#1175).
- **Adjusted futures.** The returns include Yahoo's roll jumps (#464).
- **The cash open.** The rule exits at 09:00, half an hour before the cash open, since Yahoo's bars start on the hour.
- **A long sample.** About two and a half years of hourly bars.

## Literature issues opened

None. Its source is reviewed already (`docs/literature/overnight-intraday-tug-of-war.md`).

## Rerun on closed hourly bars (2026-12-02, #1229)

The harness had shown each hourly Yahoo bar a day after its start, so this rule read yesterday's bars and skipped the days after weekends and holidays. Now a bar is visible at its close. The harness decides at a bar's start and fills at that bar's close (#1001), so a gate on `clock` = c now holds the bar that starts two hours after c, not one hour after (#1235).

The gate (from 15:00 to 08:00 New York time) now holds each bar two hours later than intended: from 17:00 to 10:00. So it holds two hours of the US morning session and leaves out two evening hours.

| Feed | Result |
| --- | --- |
| A day late (before) | `rejected`, net Sharpe ratio +0.39, net total +11.1%, before costs +52.1% (net total plus costs), DSR 0.73 |
| At the close (now) | `rejected`, net Sharpe ratio -0.49, net total -16.2%, before costs +28.4% (net total plus costs), DSR 0.22 |

Both runs used the same store and the same day's data, 2024-07-12 to 2026-12-02. Before costs is the net total plus the costs, as shares of capital.

## The bar that `clock` names (2026-12-02, #1235)

`clock` now reads the start of the bar that the rule acts on (#1235). The rule reads the bars closed by that bar's start, its order fills at that bar's close, and it holds to the close of the next bar (`registry/README.md`, *When a rule acts*). The rule and its parameters are the same, so this is the same trial.

The gate (from 15:00 to 08:00 New York time) now holds from 16:00 to 09:00, the hours that this write-up names.

| `clock` | Result |
| --- | --- |
| The newest closed bar's start (before) | `rejected`, net Sharpe ratio -0.49, net total -16.2%, before costs +28.4%, DSR 0.22 |
| The start of the bar the rule acts on (now) | `rejected`, net Sharpe ratio -0.50, net total -15.0%, before costs +30.4%, DSR 0.22 |

Both runs used one store and the same bars. The only change between them is #1235. Before costs is the net total plus the costs, as shares of capital.
