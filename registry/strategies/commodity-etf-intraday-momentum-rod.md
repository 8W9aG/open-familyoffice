# Long-only rest-of-day intraday momentum in gold and silver ETFs

Draw `draw-1202101149`: a revise draw for `commodity-etf-intraday-momentum-timed` (`strategies`, `commodities`, `hourly`), adding trial 3 to `family: commodity-etf-intraday-momentum`. `commodity-etf-intraday-momentum` and `commodity-etf-intraday-momentum-timed` stay published unchanged. This thesis is committed before any test.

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
