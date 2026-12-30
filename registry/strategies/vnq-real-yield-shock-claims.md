# REITs out only during a real-yield shock while jobless claims rise

Draw `draw-1229071313`: a revise draw for a daily strategy in the real estate market. It revises `vnq-real-yield-unpaid-rise`, and it is trial 4 in the `vnq-real-yield` family. This thesis was written before any test.

## In brief

- **Claim:** A real-yield shock hurts REITs only when the labor market is softening, measured by rising initial jobless claims rather than `VNQ`'s price.
- **Rule:** Each day, hold VNQ, but hold bills while a 126-bar 0.5-point `DFII10` shock band is active and 4-week `ICSA` exceeds 26-week `ICSA`.
- **Result:** Sharpe +0.57 against VNQ's +0.37 from 2004 to 2026, with a drawdown of 42% against 73%; candidate.

## What failed in `vnq-real-yield-unpaid-rise`

Three trials in the `vnq-real-yield` family have been rejected:

- **Trial 1 (`vnq-real-yield`):** left `VNQ` on any 20-day rise in the 10-year TIPS yield (`DFII10`). It held `VNQ` on half of the days, lost 125% of its pre-cost Sharpe ratio to switching costs, and earned less than buy-and-hold.
- **Trial 2 (`vnq-real-yield-shock-band`):** held `VNQ` by default and moved to bills only after a 126-bar rise of more than 0.5 percentage points in `DFII10`, returning when the 126-bar change fell back to zero or below (or after 126 bars past the shock). That fixed the trading costs (3% of pre-cost Sharpe), raised the net Sharpe ratio to +0.58 against +0.37 for `VNQ`, and cut max drawdown from 73.5% to 42.5%. Yet it was rejected: `VNQ` still beat bills in 8 of its 14 spells in bills, its monthly Sharpe excess had p = 0.21, and its deflated Sharpe ratio was 0.877 over 3 trials.
- **Trial 3 (`vnq-real-yield-unpaid-rise`):** dropped the 0.5-point shock band and required a 6-month rise in smoothed `DFII10` together with a price downtrend in `VNQ` (21-day mean below 200-day mean). It failed worse than Trial 2 (net Sharpe +0.28 against +0.33, `VNQ` beat bills in 17 of 20 spells). Reading `VNQ`'s own moving average did not separate growth-driven rate rises from stagflationary ones; it only confirmed that `VNQ` had already fallen, exiting late and missing rebounds.

Trial 3's write-up noted that a next trial in this family should drop the price trend and instead test a measure of economic growth that does not read the price of `VNQ`.

## The claim

A large real-yield shock hurts equity REITs when the real economy is weakening, because falling tenant demand prevents rents from rising to offset higher financing costs. Initial claims for unemployment insurance (`ICSA`) measure labor-market weakening directly each week without reading `VNQ`'s price.

Hold `VNQ` by default. Move to three-month Treasury bills only while both of these hold:

1. A real-yield shock is active under Trial 2's hysteresis band: `DFII10` rose by more than 0.5 percentage points over 126 daily bars, and has not yet fallen back to or below its level 126 bars earlier (with a 126-bar memory cap).
2. The 4-week average of US initial jobless claims (`ICSA`, point-in-time ALFRED vintages) is above its 26-week average.

This rule keeps Trial 2's low turnover and shock filter while avoiding false exits during healthy expansions when real yields rise alongside a strong labor market. It earns a higher Sharpe ratio after costs and tax than buy-and-hold `VNQ`, with a smaller maximum drawdown, and `VNQ` loses to bills in more than half of the rule's spells in bills.

## The mechanism

A REIT's value is its net operating income divided by a capitalisation rate, levered through property debt. A rapid rise of more than 0.5 percentage points in the 10-year real yield raises both the discount rate and refinancing costs faster than multi-year leases can reset.

Whether that shock destroys equity value depends on the macro backdrop. When the labor market is strong and initial jobless claims are falling or below their six-month average, occupancy and rent growth stay firm, so rising cash flows offset part of the higher real rate. When initial jobless claims are rising above their six-month average, layoffs are picking up and demand for commercial and residential space is softening; landlords cannot pass higher real rates through to tenants, and credit lenders tighten terms at the same time.

Because commercial leases, property appraisals, and REIT debt maturities reprice over quarters rather than days, the squeeze can persist for months once both a real-yield shock and labor-market softening are underway. The investors who lose to this rule are buy-and-hold REIT holders who stay fully invested for dividend income through simultaneous real-rate shocks and labor-market deterioration.

The main risk to the thesis is timing lag: weekly jobless claims report layoffs after financial markets have already repriced growth expectations, or a pure valuation shock (like an inflation-driven tightening cycle with a tight labor market) can hit REITs before claims rise above their 26-week mean.

## The sources

- **Main source:** Reid, B. (2018-04-25). *For Real Estate, All Rate Rises Are Not Created Equal.* MSCI. <https://www.msci.com/research-and-insights/blog-post/for-real-estate-all-rate-rises-are-not-created-equal> (literature issue #4747). It argues that the macroeconomic fundamentals driving interest rates determine whether listed REITs rise or fall during rate hikes: rate rises with strong growth support REITs, whereas rate rises with weak growth hurt them. The post presents model scenarios with no sample end date, so the spec sets `published: 2018-04-25` and the harness splits the backtest there. The post proposes no trading rule; pairing the real-yield shock band with initial jobless claims is this thesis's own.
- **Pierzak (2025),** Nareit ([review](../../docs/literature/reits-rising-falling-rates.md), sample end `2024-12-31`, published `2025-02-21`): equity REITs posted positive four-quarter returns in 78.0% of rising-yield periods and 78.1% of falling-yield periods from 1992 to 2024, with severe losses concentrated in weak-growth regimes rather than rising-rate expansions.
- **Banati, van Hofwegen, Wander, and Tremblay (2015)** ([review](../../docs/literature/reit-interest-rate-risk.md), sample end `2014-12-31`): documents the equity-factor dominance and positive contemporaneous bond beta of equity REITs.
- **Internal prior units:** the `126`-bar, `0.5`-point real-yield shock band comes unchanged from `vnq-real-yield-shock-band` (which took `126` and `0.5` from `docs/tickers/DFII10.md`, `data_through: 2026-12-22`). The `4`-week versus `26`-week `ICSA` rule comes unchanged from `ief-jobless-claims-trend` and `ief-jobless-claims-easing`.

**What was known before the test.** The author read the full spell tables of `vnq-real-yield-shock-band` and `vnq-real-yield-unpaid-rise`, knew that `VNQ` fell sharply in 2008 and 2022 while `DFII10` spiked, and knew that `vnq-real-yield-shock-band` had a Sharpe ratio of +0.58 with 8 of 14 spells losing to `VNQ`. This carries hindsight beyond the four trials counted by the deflated Sharpe ratio.

## What the dependency graph says

The ticker report on `VNQ` (`docs/tickers/VNQ.md`, `data_through: 2026-12-24`) and the report on `DFII10` (`docs/tickers/DFII10.md`, `data_through: 2026-12-22`) both state that the latest dependency graph records no usable edge for either series. `registry/graphs/all.json` holds zero edges targeting `VNQ`. This thesis uses no graph edge, and the graph gives it no support.

## The exact rule

- **Ticker:** `VNQ`, from Yahoo Finance's daily bars.
- **Series:** FRED's `DFII10` (10-year TIPS yield, daily) and `ICSA` (initial claims for unemployment insurance, weekly), both read point-in-time from ALFRED vintages.
- **Horizon:** daily, from the draw.
- **Real-yield shock band:** let `shock_active` be `band(DFII10 - lag(DFII10, lookback), open=shock, close=passed, window=memory) > zero`, with `lookback: 126`, `shock: 0.5`, `passed: 0`, `memory: 126`, `zero: 0`.
- **Labor-market weakening:** let `claims_rising` be `mean(ICSA, claims_short) > mean(ICSA, claims_long)`, with `claims_short: 4` and `claims_long: 26`.
- **Out:** hold three-month Treasury bills while both `shock_active` and `claims_rising` are true.
- **In:** hold `VNQ` with the whole book on every other day (`not (shock_active and claims_rising)`).
- **Benchmark:** `VNQ` bought and held.
- **Family:** `vnq-real-yield`.

No parameter was tuned for this trial. Every window and threshold comes directly from `vnq-real-yield-shock-band` and `ief-jobless-claims-trend`.

## The result expected, and what refutes it

Expected: `VNQ` is held on 80% to 95% of days, with fewer than 15 spells in bills and costs taking less than 10% of pre-cost Sharpe. Requiring rising jobless claims filters out most of Trial 2's false exits during expansions, so `VNQ` earns less than bills in more than half of the spells in bills, net Sharpe after costs and tax exceeds buy-and-hold `VNQ`, and max drawdown stays below 50%.

Refuted if any of these holds:

- Net Sharpe ratio after costs and tax is at or below buy-and-hold `VNQ`.
- `VNQ` beats bills in half or more of the spells in bills.
- The rule stays in `VNQ` through major real-yield shocks (such as 2022) because claims lag, leaving drawdown or post-2018 performance no better than buy-and-hold `VNQ`.

## The result

The test: `scripts/backtest.py vnq-real-yield-shock-claims --family`, on Yahoo Finance's daily bars of `VNQ` from 2004-10-01 to 2026-12-28 (5,595 periods). It read `DFII10` and `ICSA` as known at each time from ALFRED vintages. Idle cash earned FRED's three-month bill rate (`DTB3`).

**Verdict label: rejected.** Two checks that decide the verdict failed:

- The deflated Sharpe ratio is 0.806 against the level 0.95, over 4 trials.
- After costs and UK tax, the monthly Sharpe ratio over bills beats that of `VNQ` by 0.0464 over 267 months, with a one-sided p-value of 0.1360 against the 0.10 threshold (mean excess +0.0065% a period).

The other checks passed: StepM rejects zero alpha at a 10% family-wise error rate, maximum drawdown is 42.5% (under the 50% cap), and the rule qualifies as a shared pool candidate (5,180 in-market periods, null p = 0.004, in-market return +0.049%, in-market PSR 0.996).

The returns, Sharpe ratios, and drawdowns in this table are net of costs and before UK tax.

| Metric | Strategy | VNQ bought and held |
| --- | ---: | ---: |
| Total | +952.3% | +339.3% |
| A year | +11.2% | +6.9% |
| Volatility | 23.5% | 28.1% |
| Sharpe ratio | +0.56 | +0.37 |
| Sortino ratio | +0.81 | +0.52 |
| Max drawdown | −42.5% | −73.5% |

- **Time in REITs:** 92.6% of the days (5,180 of 5,595 periods), inside the 80% to 95% expected.
- **Costs:** 3% of the Sharpe ratio before costs (total costs 35.2%, daily turnover 0.45%), well within Carver's limit of a third.
- **Chance:** against the exposure-matched random null, the rule is at the 99.7th percentile (p = 0.004). That null does not adjust for the hindsight in choosing the shock band from Trial 2.
- **Factors:** FF5 plus momentum alpha is +3.5% a year (SE 3.5%), and Carhart alpha is +4.0% a year (SE 3.5%).
- **After the source:** before the publication of Reid (2018) on 2018-04-25 (3,415 periods), the rule's Sharpe ratio was +0.69 against `VNQ`'s +0.45. After 2018-04-25 (2,180 periods), it was +0.57 against +0.44, with mean excess +0.008% a period. The `after the source` check passed.

## The spells in bills

The rule exited to bills in 12 spells totaling 415 trading days.

| Spell | Days | VNQ | Bills |
| --- | ---: | ---: | ---: |
| 2006-05-08 to 2006-09-29 | 102 | +10.9% | +2.0% |
| 2007-06-25 to 2007-07-31 | 26 | −8.8% | +0.5% |
| 2008-09-04 to 2009-02-04 | 106 | −51.2% | +0.2% |
| 2013-07-15 to 2013-07-19 | 5 | +1.6% | +0.0% |
| 2013-10-28 to 2013-11-29 | 24 | −7.8% | +0.0% |
| 2013-12-23 to 2014-01-14 | 15 | +2.3% | +0.0% |
| 2015-12-29 to 2016-02-04 | 26 | −3.6% | +0.0% |
| 2016-12-20 to 2017-01-06 | 12 | +2.7% | +0.0% |
| 2017-04-03 to 2017-04-17 | 10 | +3.3% | +0.0% |
| 2022-05-31 to 2022-09-23 | 81 | −15.6% | +0.7% |
| 2022-12-12 to 2022-12-16 | 5 | −2.0% | +0.1% |
| 2025-04-16 to 2025-04-21 | 3 | −0.7% | +0.1% |

`VNQ` beat bills in 5 of the 12 spells (lost to bills in 7 of 12), reversing Trial 2 (8 of 14) and Trial 3 (17 of 20). The jobless-claims filter removed Trial 2's losing expansion exits in 2005, 2018 (+9.5%), and 2023–2024 (+7.2%), while still catching the 2008–2009 crash (−51.2%) and the May–September 2022 leg (−15.6%).

The next table reports annualized Sharpe ratios over bills after leaving out whole calendar years.

| Years | Strategy | VNQ |
| --- | ---: | ---: |
| All | 0.49 | 0.31 |
| Without 2022 | 0.54 | 0.38 |
| Without 2008 and 2009 | 0.47 | 0.42 |
| Without 2008, 2009 and 2022 | 0.53 | 0.53 |
| To 2014 | 0.66 | 0.38 |
| From 2015 | 0.31 | 0.24 |

## Did the thesis hold?

**In direction, yes, but not strongly enough to pass statistical thresholds.** None of the three pre-test refutation conditions triggered: net Sharpe (+0.56 vs +0.37) beat buy-and-hold, `VNQ` beat bills in fewer than half of the spells (5 of 12), drawdown fell from 73.5% to 42.5%, and post-2018 Sharpe held up (+0.57 vs +0.44). Replacing Trial 3's price trend with weekly initial jobless claims kept `VNQ` invested 92.6% of the time (up from 76.7% in Trial 2), tightened the monthly excess p-value from 0.21 to 0.1360, and matched Trial 2's annual return (+11.2% vs +11.1%).

Yet the family remains **rejected** for two reasons:

1. **Sample concentration:** leaving out 2008–2009 and 2022 eliminates the entire Sharpe gap (0.53 vs 0.53). As `docs/tickers/DFII10.md` notes, much of the autumn 2008 spike in `DFII10` came from TIPS illiquidity rather than a higher real rate, leaving 2022 as the main clean real-rate shock.
2. **Multiple-testing drag:** over 4 trials in the `vnq-real-yield` family, a 0.56 Sharpe ratio produces DSR 0.806 (below 0.95) and monthly Sharpe excess p = 0.1360 (above 0.10). Two decades of daily `VNQ` data contain too few independent real-yield shocks to establish statistical significance at the family level.

## What it did without

- **Pre-2004 history:** `DFII10` starts in 2003 and `VNQ` in 2004, leaving only two major rate-and-recession shocks in the entire test.
- **Direct commercial rent growth:** weekly initial jobless claims are a broad labor-market proxy rather than a point-in-time measure of property rent growth and occupancy. The `wanted` list records a commercial rent growth index alongside quoted `VNQ` bid/ask spreads.

## The family

This trial raises the `vnq-real-yield` family count to four. All four members were rerun together with `--family` through 2026-12-28. Every earlier member stays `rejected`, with its 4-trial DSR updated:

- `vnq-real-yield`: DSR 0.005 to 0.003 (Sharpe −0.20, DD −70.0%, rejected).
- `vnq-real-yield-shock-band`: DSR 0.877 to 0.825 (Sharpe +0.58, DD −42.5%, rejected).
- `vnq-real-yield-unpaid-rise`: DSR 0.409 to 0.332 (Sharpe +0.28, DD −49.4%, rejected).

## Literature issues

None opened. All cited sources are already covered by `docs/literature/reits-rising-falling-rates.md` (Pierzak 2025), `docs/literature/reit-interest-rate-risk.md` (Banati et al. 2015), and open literature issue #4747 (Reid 2018).

## Rerun with a registered spread (2026-12-30, #4951)

This strategy holds `VNQ`, which had no registered spread. Each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2004-09-23, its inception, `VNQ` now pays Vanguard's quoted 1 bp spread. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | candidate |
| Return a year, net | +11.16% | +11.53% |
| Sharpe ratio, net | +0.557 | +0.572 |
| Maximum drawdown | -42.5% | -42.5% |
| Costs, of capital | 35.2% | 5.5% |
| Deflated Sharpe ratio | 0.807 | 0.959 |

The verdict changes from `rejected` to `candidate`.
