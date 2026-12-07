# Small-cap and emerging-market ETFs held overnight after a daytime selloff

Draw `draw-1207212328`: a revise draw (`strategies`, `equities`, `hourly`) of `equity-etf-overnight`. This unit is trial 3 of `family: equity-etf-overnight`. Earlier family trials stay published unchanged. This thesis is committed before any test.

## What failed, and what this changes

Both earlier members of `family: equity-etf-overnight` have now been tested on Alpha Vantage's 26-year hourly history (`2000-05-26` to `2026-12-02`, 46,595 bars):

- **`equity-etf-overnight` (trial 1)** held `IWM` and `EEM` every night from the 16:00 close to 10:30 New York time. Over 26 years it returned −6.4% a year (−82.7% total, Sharpe −0.44, max drawdown −86.0%) against bills' +1.9% a year. Daily round trips cost 103.9% of starting capital, and its return was negative even before costs.
- **`equity-etf-overnight-turn-of-month` (trial 2)** cut trading to the four turn-of-month nights each month. That raised net return to +3.1% a year (Sharpe +0.20, max drawdown −16.2%) and passed the excess-return check. Yet costs still took 45% of gross Sharpe, its DSR was 0.424 over 2 trials, and its post-2013 Sharpe fell to +0.07.

Trial 2 showed that selectivity cuts drawdowns and improves the overnight hold, but calendar dates ignore market state. This revision replaces unconditional or calendar-timed entry with a state-dependent filter: hold each ETF overnight only after a large daytime selloff.

## The claim

Holding `IWM` and `EEM` from the 16:00 close to 10:30 New York time only on nights after a large daytime selloff, and holding three-month bills otherwise, earns more than bills after costs and tax.

## The mechanism

Two documented mechanisms converge after a steep daytime drop:

- **Intraday-to-overnight reversal.** Lou, Polk and Skouras (2019) show that intraday returns reverse strongly overnight (monthly long-short spread −1.81%, t = −8.44) and that short-term reversal earns all its abnormal return overnight. Bogousslavsky (2021) links these opposing session returns to institutional daytime order flow and closing-hour imbalances.
- **Overnight liquidity provision.** Nagel (2012) shows that short-term reversal profits compensate liquidity providers for absorbing selling pressure, especially when volatility rises and liquidity evaporates. When an ETF sells off hard between 10:30 and 15:30, dealers and arbitrageurs absorb supply into the close and carry unhedgeable overnight gap risk. Investors who demand immediate daytime exit pay an overnight rebound premium to holders willing to carry that risk until morning.

Filtering for large daytime selloffs addresses both prior failures. First, it cuts round trips by roughly three quarters relative to trial 1, lowering spread and commission drag. Second, it concentrates overnight exposure on sessions with acute daytime selling pressure rather than holding through calm sessions or fixed calendar dates.

## The sources

- Lou, D., Polk, C. and Skouras, S. (2019). A tug of war: Overnight versus intraday expected returns. *Journal of Financial Economics* 134(1), 192–213. Reviewed in `docs/literature/overnight-intraday-tug-of-war.md`. Sample end: 2013 (US stocks, 1993 to 2013). Published: 2019. This is the family's primary source and sets the spec's `source` split.
- Nagel, S. (2012). Evaporating liquidity. *The Review of Financial Studies* 25(7), 2005–2039. Sample: January 1998 to December 2010. Published: July 2012. A literature issue will be opened for it.
- Bogousslavsky, V. (2021). The cross-section of intraday and overnight returns. *Journal of Financial Economics* 141(1), 172–194. Sample: 1986 to 2015. Published: February 2021. A literature issue will be opened for it.

## The exact rule

- Tickers: `IWM` (quoted spread 1 bp), `EEM` (quoted spread 2 bps).
- Horizon: `hourly`. Benchmark: `cash` (three-month Treasury bills, `DTB3`). `family: equity-etf-overnight`.
- Parameters: `close_hour: 15.5`, `day_bars: 5`, `vol_window: 140`, `threshold: -1`, `max_weight: 0.50`.
- Decision bar: `clock(America/New_York) >= $close_hour` (the 15:30 bar, filling at the 16:00 close and exiting at 10:30 the next morning, matching trials 1 and 2).
- Signal: at the 15:30 decision, `return(price, day_bars)` measures each ETF's five-hour daytime return from the 10:30 close (`lag(price, 5)`) to the 15:30 close (`price`). `volatility(price, vol_window)` is the standard deviation of one-bar returns over the last 140 hourly bars (20 sessions of 7 bars, matching `spy-intraday-momentum-large-move`).
- Entry condition (`when`): `clock(America/New_York) >= $close_hour and ratio(return(price, day_bars), volatility(price, vol_window)) < $threshold`.
- Score: `price`. Sizing: `weights: equal`, `side: long`, `cap: max_weight`. Each qualifying ETF gets a 50% weight. If only one ETF qualifies, the other 50% stays in bills. If neither qualifies, 100% stays in bills.

All parameters are fixed here from prior conventions before any test and are not tuned.

## The result expected, and what refutes it

Expected: because overnight gaps inflate hourly `volatility(price, 140)` relative to daytime hours, a threshold of −1 hourly standard deviation on the five-hour daytime return should trigger on roughly 20% to 30% of sessions per ETF (~50 to 75 nights a year). That puts mean gross exposure near 3% to 4%, safely above the 1% minimum while cutting trading by roughly three quarters versus trial 1. I expect positive gross returns on qualifying nights, much lower cost drag and drawdown than trial 1, and a modest net result near or slightly above bills. Because the hold still includes the 09:30 to 10:30 trading hour and pays half the spread plus commission on every round trip, the net edge may still fall short of the 0.95 DSR bar over three family trials.

Refuted if any of the following holds:

- The mean excess return over three-month bills after costs and tax is at or below zero.
- Qualifying daytime-selloff nights earn no higher mean return from 16:00 to 10:30 than non-selloff nights.
- Trading costs consume more than one third of the pre-cost Sharpe ratio (`trading speed` failure).

The unit is not accepted unless the family's deflated Sharpe ratio exceeds 0.95 over three trials and StepM rejects zero alpha at 10% family-wise error.
