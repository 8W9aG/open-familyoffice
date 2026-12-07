# Small-cap and emerging-market ETFs held overnight after a daytime selloff

Draw `draw-1207212328`: a revise draw (`strategies`, `equities`, `hourly`) of `equity-etf-overnight`. This unit is trial 3 of `family: equity-etf-overnight`. Earlier family trials stay published unchanged. This thesis is committed before any test.

## In brief

- **Claim:** Holding IWM and EEM overnight only after a large daytime selloff earns a rebound above bills after costs and tax.
- **Rule:** Hold each ETF at 50% from 16:00 to 10:30 New York time when its 10:30–15:30 return falls below minus one 20-day hourly volatility, else bills.
- **Result:** Sharpe −0.08 and +1.0% a year, against bills' +1.9% a year, from 2000 to 2026, with a drawdown of 31%; rejected.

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

## The result

The test: `scripts/backtest.py equity-etf-overnight-daytime-selloff --family`, on Alpha Vantage's hourly `IWM` and `EEM` bars from 2000-06-28 to 2026-12-04 (46,469 hourly periods, 26.4 years after the 140-bar warm-up), with idle cash at FRED's three-month bill rate (`DTB3`), quoted spreads (1 bp `IWM`, 2 bps `EEM`), IBKR US-stock commissions, and UK tax. All three members of `family: equity-etf-overnight` were rerun so each counts three trials. Both earlier members stayed rejected (`equity-etf-overnight` DSR 0.000, `equity-etf-overnight-turn-of-month` DSR 0.347).

**Verdict label: rejected.** The deflated Sharpe ratio is 0.037 against the level 0.95 over 3 trials. StepM does not reject zero alpha at 10% family-wise error. Mean excess return over bills after costs and tax is −0.000003 a period (−0.000004 over exposure-matched buy and hold), so the excess-return gate fails as well.

| Metric | Strategy, net | Bills (the benchmark) |
| --- | --- | --- |
| Total | +31.5% | +65.9% |
| A year | +1.0% | +1.9% |
| Volatility | 7.7% | 0.2% |
| Sharpe ratio | −0.08 | — |
| Sortino ratio | −0.10 | — |
| Max drawdown | −31.4% | 0.0% |

Comparison across `family: equity-etf-overnight` over 2000 to 2026 (three trials):

| Unit | Return / yr | Sharpe | Max drawdown | Costs | Post-2013 Sharpe | DSR (3 trials) |
| --- | --- | --- | --- | --- | --- | --- |
| `equity-etf-overnight` | −6.5% | −0.44 | −86.0% | 103.9% | −0.19 | 0.000 |
| `equity-etf-overnight-turn-of-month` | +3.1% | +0.20 | −16.2% | 71.7% | +0.07 | 0.347 |
| `equity-etf-overnight-daytime-selloff` | +1.0% | −0.08 | −31.4% | 46.7% | +0.31 | 0.037 |

- **Exposure and cost reduction matched the pre-test estimate, yet costs still dominated.** Mean gross exposure was 3.05% (`time in market` 4.32%, passing the 1% minimum), cutting turnover by 78% versus trial 1 (0.061 against 0.281 a period) and cutting total costs from 103.9% to 46.7% of starting capital. Even so, costs took 59% of the pre-cost Sharpe ratio, failing `trading speed` (above Carver's 33% limit).
- **The selloff signal split sharply between `EEM` and `IWM`.** Measuring the 16:00-to-10:30 total return (including dividends on the morning bar) across all sessions after warm-up:

  | Ticker | Selloff nights | Other nights |
  | --- | --- | --- |
  | `IWM` (2000–2026) | +1.3 bps (1,701 nights, t = +0.49) | +3.1 bps (4,921 nights, t = +2.23) |
  | `EEM` (2003–2026) | +6.1 bps (1,149 nights, t = +1.44) | +1.1 bps (4,743 nights, t = +0.59) |

  `EEM` matched the thesis directionally in both halves (+8.8 against +1.8 bps pre-2014; +3.3 against +0.5 bps post-2013), consistent with US daytime selling partially reverting when Asian and European home markets reopen, though t = +1.44 is insignificant and barely covers round-trip costs. `IWM` went the wrong way overall (especially pre-2014, −1.5 against +2.1 bps), indicating US small-cap daytime selloffs carried momentum into the next morning's 09:30–10:30 hour rather than reverting.
- **Crisis-window tail risk.** The max drawdown of −31.4% ran from 2011-07-15 to 2020-09-24, with the worst years in crisis selloffs: 2008 (−14.0% against bills' +1.5%), 2020 (−10.2% against +0.4%), and 2001 (−8.8% against +3.6%). Best years were rebound regimes: 2026 (+35.5%), 2009 (+23.2%), and 2007 (+12.2%). Lower tail exponent was 0.49 ± 0.01 (below 4).
- **Factors and competitor.** In FF5 + momentum over 6,603 daily periods, alpha was −2.3% ± 1.4% a year with market beta +0.144 ± 0.014 (`R² = 0.144`) and Carhart `Mom` +0.022 ± 0.010. `SPY` bought and held beat the rule by 0.000036 a period.
- **After the source (passed).** Split at Lou, Polk and Skouras's sample end (2013-12-31), pre-2014 (23,715 periods) returned +1.8% against bills' +28.4% (Sharpe +0.06, mean excess −0.000008 a period). Post-2013 (22,754 periods, 13 years) returned +29.2% against bills' +29.3% (Sharpe +0.31, mean excess +0.0000015 a period), passing `after the source` and beating both earlier family trials post-2013, though cumulative net wealth still tied bills.
- **The thesis is refuted.** All three pre-registered refutation checks failed: net excess over bills was negative (−0.000003 a period), `IWM` selloff nights earned less than non-selloff nights, and costs took 59% of pre-cost Sharpe. While state-based filtering cut trial 1's 86% drawdown to 31% and lifted Sharpe from −0.44 to −0.08, the overnight-plus-first-hour rebound after daytime drops is too weak to overcome continuous spread and commission costs.

## What it had to do without

- **Official 09:30 opening prints.** Alpha Vantage's hourly grid closes its first bar at 10:30 New York time, so the hold still includes the 09:30 to 10:30 trading hour, where institutional daytime order flow already pushes against the open.
- **Auction execution and live selloff spreads.** The harness charges static half-spreads (1 bp `IWM`, 2 bps `EEM`) plus IBKR commissions. MOC and MOO auctions could remove half-spread crossing, whereas continuous spreads after steep daytime selloffs may be wider than static quotes.

## Literature issues

- #2178: Nagel (2012), *Evaporating liquidity*.
- #2179: Bogousslavsky (2021), *The cross-section of intraday and overnight returns*.
- Lou, Polk and Skouras (2019) is already reviewed in `docs/literature/overnight-intraday-tug-of-war.md`.
