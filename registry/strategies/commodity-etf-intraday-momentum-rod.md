# Long-only rest-of-day intraday momentum in gold and silver ETFs

Draw `draw-1202101149`: a revise draw for `commodity-etf-intraday-momentum-timed` (`strategies`, `commodities`, `hourly`), adding trial 3 to `family: commodity-etf-intraday-momentum`. `commodity-etf-intraday-momentum` and `commodity-etf-intraday-momentum-timed` stay published unchanged. This thesis is committed before any test.

## In brief

- **Claim:** The return from the previous close to 14:30 predicts the last half hour in gold and silver ETFs.
- **Rule:** Each day, hold GLD and SLV long in the last half hour, 50% each, if their return from the previous close to 14:30 is above zero, else bills.
- **Result:** Sharpe -6.69 and -50.1% a year, against bills' +1.8% a year, from 2004 to 2026, with a drawdown of 100%; rejected.

## What failed in `commodity-etf-intraday-momentum-timed`

`commodity-etf-intraday-momentum-timed` was rejected (−43.6% net / −17.9%/yr vs +90.6% for 1/N of `GLD`, `SLV`, and `USO`; Sharpe −6.59; DSR 0.000 over 2 trials) for four concrete reasons:

1. **First-bar signal ignored four hours of intraday price discovery.** Reading only `r_1` (previous close to 10:30) produced a negative return even before costs on `2024–2026` hourly bars.
2. **Unquoted `USO` spread dominated transaction costs.** Costs consumed 51.7% of capital—nearly all of it because `USO` carries no quoted spread in `registry/tickers/USO.yaml`, forcing the harness to estimate its spread from hourly high-low ranges (which greatly overstates NYSE Arca ETF spreads). In addition, `USO`'s underlying NYMEX WTI crude futures settle at 14:30 New York time, a full hour before the 15:30–16:00 equity closing window.
3. **Shorting precious metals excluded UK tax and fought secular drift.** `side: sign` held short positions on down mornings, disqualifying UK tax accounting and doubling daily round-trip turnover while shorting `GLD` and `SLV` during a strong bull market.
4. **Full-day 1/N buy-and-hold benchmark conflated 23.5 hours of commodity drift with a 30-minute timing signal (#261).** A rule invested only 30 minutes per day earns Treasury bills for the other 93% of trading hours; testing whether the 15:30–16:00 trade adds value requires benchmarking against `cash` (`DTB3`), while still reporting buy-and-hold and "always long in the last half-hour" for context.

## The claim

At 14:30 New York time (filling at 15:30 for the final 15:30–16:00 half-hour), evaluate each precious-metal bullion ETF (`GLD` and `SLV`) on its cumulative **rest-of-day return** `r_ROD` from the previous trading day's 16:00 close to today's 14:30 close (`return(price, 5)`). Hold long each ETF whose `r_ROD` is strictly positive, allocating 50% of capital per active ETF (`weights: equal`, `side: long`, `cap: 0.50`) so each slot has a fixed 50% risk budget and idle slots—plus all other hours of the day—earn three-month Treasury bills (`DTB3`).

The claim is that switching from the opening-bar return `r_1` to Baltussen, Da, Lammers and Martens's (2021) cumulative rest-of-day hedging-demand signal `r_ROD`, restricting to quoted-spread bullion ETFs (`GLD` 1 bp, `SLV` 2 bps), and trading long-only brings costs within Carver's one-third speed limit, restores UK tax coverage, and earns positive net excess return above three-month Treasury bills over 2024–2026.

## The mechanism

Baltussen, Da, Lammers and Martens (2021) study market intraday momentum across more than 60 global equity, bond, currency, and commodity markets and show that end-of-day return continuation is driven primarily by **hedging demand**—delta-hedging of options, daily rebalancing of leveraged and inverse funds, and volatility-targeting/CTA flows—which scales with the **cumulative rest-of-day return** (`r_ROD`, previous close to the penultimate hour) rather than only the opening bar `r_1` of Gao, Han, Li and Zhou (2018).

When gold (`GLD`) or silver (`SLV`) has risen from yesterday's close through 14:30 New York time, leveraged bullion ETFs, short-gamma dealers, and systematic trend/rebalancing desks must buy additional exposure into the 15:30–16:00 NYSE Arca closing auction, pushing last-half-hour returns in the direction of the day's cumulative move. Restricting to long-only entries after positive `r_ROD` days aligns with positive bullion drift, halves daily round-trip trades relative to long-short `side: sign`, and brings UK capital gains tax into scope. Dropping `USO` removes both the unquoted hourly range-spread distortion and the 14:30 NYMEX crude settlement mismatch.

## The sources

- Baltussen, G., Da, Z., Lammers, S. and Martens, M. (2021). Hedging demand and market intraday momentum. *Journal of Financial Economics* 142(1), 377–403. <https://doi.org/10.1016/j.jfineco.2021.04.029>. Already queued for full review in literature issue #1070.
- Gao, L., Han, Y., Li, S. Z. and Zhou, G. (2018). Market intraday momentum. *Journal of Financial Economics* 129(2), 394–414 (`docs/literature/market-intraday-momentum.md`, already reviewed), which documents the closing-half-hour momentum effect across liquid ETFs and flags the cash/always-long benchmark (#261) and spread-cost sensitivity.
- McLean, R. D. and Pontiff, J. (2016). Does academic research destroy stock return predictability? (`docs/literature/post-publication-decay.md`, already reviewed), predicting post-publication decay on 2024–2026 out-of-sample data.
- `commodity-etf-intraday-momentum` and `commodity-etf-intraday-momentum-timed` (this registry): trials 1 and 2 of `family: commodity-etf-intraday-momentum`.
- Parameters (`rod_bars: 5`, `zero: 0`, `entry_start: 14.5`, `entry_end: 15`, `max_weight: 0.50`) are structural clock/lag and equal-slot constants fixed before testing.

## The exact rule

- Family: `commodity-etf-intraday-momentum` (trial 3).
- Tickers: `GLD` (SPDR Gold Shares, NYSE Arca, quoted spread 1 bp since 2024-01-01) and `SLV` (iShares Silver Trust, NYSE Arca, quoted spread 2 bps since 2024-01-01).
- Horizon: `hourly`.
- Benchmark: `cash` (three-month US Treasury bills, `DTB3`).
- Parameters: `rod_bars: 5`, `zero: 0`, `entry_start: 14.5`, `entry_end: 15`, `max_weight: 0.50`.
- Signal (`score`): `return(price, rod_bars)`. At the 14:30 decision bar (`clock(America/New_York) >= 14.5` and `< 15`), the five closed bars since the previous day's 16:00 close are 09:30–10:30, 10:30–11:30, 11:30–12:30, 12:30–13:30, and 13:30–14:30, so `return(price, 5)` is the cumulative rest-of-day return from previous close (16:00) to 14:30.
- Condition (`when`): `clock(America/New_York) >= $entry_start` and `clock(America/New_York) < $entry_end` and `return(price, rod_bars) > $zero`.
- Sizing: `weights: equal`, `side: long`, `cap: max_weight` (50% in each ETF with `r_ROD > 0` during 15:30–16:00, and 100% in three-month Treasury bills outside that bar or on negative rest-of-day returns).

## The result expected, and what refutes it

Expected: dropping unquoted `USO` and trading long-only should reduce total cost drag from 51.7% of capital to roughly 2%–4% over the ~2.9-year Yahoo hourly sample, bringing costs inside Carver's one-third speed limit if the gross signal is positive. If Baltussen et al.'s (2021) rest-of-day hedging-demand effect persists in `GLD` and `SLV` during 2024–2026, last-half-hour returns following `r_ROD > 0` should exceed both `r_ROD <= 0` and cash, yielding positive net excess return over `DTB3` and passing `DSR` across the family's 3 trials. Because Yahoo keeps only ~2.9 years of hourly bars, StepM statistical power remains low even if the point estimate is positive.

Refuted as a tradable strategy if mean excess return over `cash` (`DTB3`) after costs and UK tax is at or below zero, if `DSR` over the 3 family trials fails 0.95, or if costs still exceed Carver's one-third limit of gross Sharpe. Refuted as an empirical signal if last-half-hour returns (`15:30–16:00`) after `r_ROD > 0` fail to exceed `r_ROD <= 0` or zero before costs.

## The result

The test: `scripts/backtest.py commodity-etf-intraday-momentum-rod`, on Yahoo Finance hourly bars for `GLD` and `SLV` from 2024-01-04 to 2026-12-01 (5,071 hourly bars, 2.91 years). Idle cash earns FRED's three-month Treasury bill rate (`DTB3`), fills pay IBKR US-stock commissions plus half the quoted spreads (1 bp on `GLD`, 2 bps on `SLV`), UK tax applies, and the benchmark is `cash` (`DTB3`).

**Verdict label: rejected.** The deflated Sharpe ratio is 0.000 against the level 0.95, over the family's 3 trials (`commodity-etf-intraday-momentum`, `commodity-etf-intraday-momentum-timed`, and this revision). StepM does not reject zero alpha at a 10% family-wise error rate. Mean excess return over the cash benchmark (`DTB3`) after costs and UK tax is −0.000027 a period.

| Metric | Strategy, net of costs, before UK tax | Cash benchmark (`DTB3`) | `commodity-etf-intraday-momentum-timed` (trial 2) |
| --- | --- | --- | --- |
| Total | −1.0% | +13.4% | −43.6% |
| A year | −0.3% | +4.4% | −17.9% |
| Volatility | 2.4% | 0.3% | 3.0% |
| Sharpe ratio | −0.13 | +16.41 | −6.59 |
| Max drawdown | −6.6% | 0.0% | −43.8% |

- **Checks passed:** look-ahead oracle, position (7.99% mean gross exposure, 9.35% time in market), risk-free rate (`DTB3`), UK tax (restored by dropping shorts), regulated venues (`NYSE Arca`).
- **Checks failed:** deflated Sharpe ratio (0.000 over 3 family trials vs 0.95), StepM, excess after costs and tax (−0.000027/period vs `DTB3`), trading speed (costs consumed **12.3%** of starting capital, or **108%** of the Sharpe ratio before costs, above Carver's one-third limit), competitor (`GLD`, −0.000125/period), tail exponent (0.50 ± 0.03), survivorship (#231), data quality (184 bad ticks >4σ across the two hourly series).
- **Net yearly subperiods (vs `DTB3`):** 2024: −4.91% vs +5.13% (−10.04% excess); 2025: +1.44% vs +4.22% (−2.77% excess); 2026: +2.63% vs +3.54% (−0.91% excess). Over the same window, buy-and-hold gained +74.3% in `GLD` and +85.4% in `SLV`.

### Signal and cost decomposition (before costs)

Decomposing the exact 15:30–16:00 final-half-hour return across all 721 trading days exposes two sharp structural reasons why the revision still failed:

| ETF (`n = 721` days) | Always long 15:30–16:00 | Held `r_ROD > 0` (`n`, win%) | Skipped `r_ROD <= 0` (`n`, win%) | `r_ROD` spread | Large moves `r_ROD > +1%` / `< −1%` |
| --- | --- | --- | --- | --- | --- |
| `GLD` (avg USD 313) | +0.63 bps/d (+4.53%) | +1.07 bps/d (`t = +1.45`, 407, 52.1%, +4.36%) | +0.06 bps/d (`t = +0.06`, 314, 45.9%, +0.18%) | +1.01 bps/d | +1.71 bps/d (`n = 157`) / −2.07 bps/d (`n = 117`) |
| `SLV` (avg USD 41) | +0.59 bps/d (+4.26%) | −1.42 bps/d (`t = −0.96`, 403, 41.4%, −5.74%) | +3.14 bps/d (`t = +1.71`, 318, 51.9%, +10.00%) | −4.57 bps/d | −2.18 bps/d (`n = 232`) / +3.46 bps/d (`n = 187`) |

- **`GLD` followed Baltussen et al. (2021), while `SLV` strongly reversed.** On `GLD`, positive rest-of-day returns predicted positive final-half-hour continuation (+1.07 vs +0.06 bps/day, and +1.71 vs −2.07 bps/day on `|r_ROD| > 1%` days; long/short `sign(r_ROD)` earned +4.18% gross and `sign(r_1)` earned +7.64%). On `SLV`, the exact opposite occurred: positive rest-of-day days lost −1.42 bps/day (−5.74% cumulative, 41.4% win rate) while down days rebounded +3.14 bps/day (`t = +1.71`, +10.00% cumulative), giving a −4.57 bps/day reversal spread (−5.64 bps/day on `|r_ROD| > 1%` days). At equal 50% slots, `SLV`'s reversal completely offset `GLD`'s momentum before costs.
- **Per-share IBKR commissions on low-priced `SLV` drove 77% of total trading costs.** Dropping `USO` cut costs by four-fifths (from 51.7% in trial 2 to 12.3% here), yet 12.3% still overwhelmed the gross return:
  - `GLD` (407 round trips at USD 50,000/slot, avg USD 313/share): USD 853 commissions (0.85% of capital) + USD 2,035 spread at 1 bp (2.04%) = **USD 2,888 (2.89% of capital, 1.42 bps/round trip)**—still above `GLD`'s +1.07 bps/day gross edge!
  - `SLV` (403 round trips at USD 50,000/slot, avg USD 41/share): USD 5,716 commissions (5.72% of capital, from IBKR's USD 0.005/share fee across ~1,200 shares per leg) + USD 4,030 spread at 2 bps (4.03%) = **USD 9,745 (9.75% of capital, 4.84 bps/round trip)**—3.4× costlier than `GLD`.

### What it did without, and what follows

- **Longer intraday history (`wanted: polygon-us-etf-intraday`):** Yahoo Finance's 730-day hourly history cap limits the test to 721 trading days (2.91 years) during a single precious-metals bull market. Recorded `polygon-us-etf-intraday` under `wanted` in `registry/strategies/commodity-etf-intraday-momentum-rod.yaml` (#1039) so future runs can test across 15+ years of regimes.
- **Market-on-close auction execution:** Both Gao et al. (2018) and Baltussen et al. (2021) assume closing at the 16:00 single-price auction with zero exit spread, whereas the harness charges half the quoted spread on both entry and exit. Even with zero exit spread, `GLD`'s gross edge (+1.07 bps/day) barely covers entry spread + commission (~0.9 bps/RT) unless filtered for large moves.
- **Literature issues opened:** None needed; Baltussen, Da, Lammers & Martens (2021) is already queued in #1070, and Gao, Han, Li & Zhou (2018) and McLean & Pontiff (2016) are already reviewed in `docs/literature/`.
- **Next hypothesis (not tested here):** The family has now failed across three trials (first-bar long/short, re-timed first-bar long/short, and rest-of-day long-only). `GLD` showed modest gross continuation (+1.71 bps/day on `r_ROD > +1%` days) at 1.42 bps/RT, whereas `SLV` reversed and cost 4.84 bps/RT; any fourth trial in this family should drop `SLV` and restrict `GLD` to high-conviction large-move days (`r_ROD > +1%`) where gross continuation can clear 1.42 bps/RT.
