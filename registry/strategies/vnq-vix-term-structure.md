# VNQ while the VIX term structure slopes upward

Draw `draw-1229111704`: a revise draw for a weekly strategy in real estate, revising [`vnq-sell-on-stress-and-downtrend`](vnq-sell-on-stress-and-downtrend.md) as the third trial of the [`vnq-vix-calm-regime-trend`](vnq-vix-calm-regime-trend.md) family. This thesis is committed before any test.

## Claim

Holding `VNQ` with the whole book each week while Cboe's 30-day VIX (`VIXCLS`) is below its 93-day volatility index (`VXVCLS`), and holding three-month Treasury bills only when the curve is flat or inverted (`VIXCLS >= VXVCLS`), earns a higher net Sharpe ratio and a smaller maximum drawdown than buying and holding `VNQ`.

This is the third trial of the `vnq-vix-calm-regime-trend` family, and it directly addresses why both earlier trials failed:

- **Trial 1 (`vnq-vix-calm-regime-trend`)** held `VNQ` scaled to 12% volatility only when `VIXCLS < 25` *and* `VNQ`'s 126-day return was positive. It stayed in the market 59% of the time (46% mean exposure), missed most of `VNQ`'s return, and ended at Sharpe `+0.21` against `VNQ`'s `+0.36` (exposure-null `p = 0.83`).
- **Trial 2 (`vnq-sell-on-stress-and-downtrend`)** kept binary 0/100% sizing and exited only when `VIXCLS >= 25` *and* the 126-day return was not positive. It still failed at Sharpe `+0.24` against `+0.36`, drawdown `50.5%`, and exposure-null `p = 0.99`. In 20 of 28 exits `VNQ` beat bills. Outside 2008, both warnings arrived after most of the drop and stayed on for months after the bottom: in 2020 the rule exited in March, missed a 42% rebound from late March to August while `VIXCLS` remained above 25 and the 126-day return stayed negative, and in 2011 and 2022 `VIXCLS >= 25` fired repeatedly during elevated but normalizing volatility.

This revision replaces both the fixed `VIXCLS = 25` cutoff and the lagging 126-day return with a single parameter-free market signal: the slope of the VIX term structure (`VIXCLS < VXVCLS`).

## Mechanism

`VIXCLS` prices implied S&P 500 volatility over the next 30 days, while `VXVCLS` prices it over the next 93 days. In normal markets the curve slopes upward (`VIXCLS < VXVCLS`) because uncertainty grows with horizon. The curve inverts (`VIXCLS >= VXVCLS`) only when option buyers pay more for immediate protection than for three-month protection, which marks an acute liquidation shock rather than lingering background volatility.

Listed equity REITs (`VNQ`) carry leverage, refinance debt, and exhibit an equity beta of `1.10` to `SPY` with severe volatility clustering (`docs/tickers/VNQ.md`). During acute credit and equity panics, forced selling drives deep multi-week drawdowns. Stepping into Treasury bills only while the VIX curve is inverted targets those acute liquidation spells, and returning as soon as the curve slopes upward again avoids Trial 2's main failure: sitting in cash for months after the trough while a 126-day return and a fixed VIX level of 25 take months to reset.

The rule earns money if acute panics last for weeks after the curve inverts and if curve normalization signals that forced liquidation has passed. The counterparties who lose are leveraged or constrained holders who sell late into inverted-curve panics.

The case against the rule is strong. Short-lived volatility spikes invert the curve for a few days right at the local bottom, so a weekly rule that leaves on an inversion and returns after the rebound can pay spread and miss the bounce. Because `VNQ` has strongly negative lag-1 autocorrelation (`-0.157`), rapid mean-reversion rallies after panic days can hurt any trend or volatility exit.

## Sources

- **Main source: `VNQ`'s research report** ([`docs/tickers/VNQ.md`](../../docs/tickers/VNQ.md), `data_through: 2026-12-24`) and **Trial 2's post-mortem** ([`vnq-sell-on-stress-and-downtrend`](vnq-sell-on-stress-and-downtrend.md), covering `2005-04-05` to `2026-12-24`). Both read the full sample through `2026-12-24`, so this revision carries hindsight. The spec sets `source` with `sample_end: 2026-12-24`, leaving no out-of-sample window after the source.
- [Moreira and Muir (2017)](../../docs/literature/volatility-managed-portfolios.md): reducing risk after high volatility improves the Sharpe ratio of the US equity market (sample ends 2015, published 2017).
- [Cederburg et al. (2020)](../../docs/literature/volatility-managed-portfolios-reply.md): real-time volatility management fails to beat buy-and-hold on the US equity market, which is the main empirical reason to doubt any VIX-based timing rule on `VNQ`.
- [Moskowitz, Ooi and Pedersen (2012)](../../docs/literature/time-series-momentum.md): trailing trend filters lose sharply during fast post-crisis rebounds such as March–May 2009, the exact failure mode this revision removes by dropping the 126-day price trend.
- [Pierzak (2025)](../../docs/literature/reits-rising-falling-rates.md): REIT crashes concentrate in recessionary panics rather than orderly rate hikes.
- **Related work:** Simon and Campasano (2014), *The VIX Futures Basis: Evidence and Trading Strategies* (open literature issue `#4095`, not read for this draw).

## What the dependency graph says

Section 4 of [`docs/tickers/VNQ.md`](../../docs/tickers/VNQ.md) records that the latest dependency graph finds no usable edge for `VNQ`. This thesis therefore uses no graph edge.

## Rule

At the start of each week (`horizon: weekly`, evaluated on daily bars):

1. Read the latest posted closes of FRED `VIXCLS` (30-day VIX) and FRED `VXVCLS` (93-day VIX3M). Both series are listed in `open_familyoffice/storage/late_posts.py`, so the harness reads both one business day after their close.
2. Hold `VNQ` with 100% of the book when `series(fred.VIXCLS) < series(fred.VXVCLS)`.
3. Hold three-month Treasury bills with 100% of the book otherwise (`VIXCLS >= VXVCLS`).

There are no tuned parameters, no volatility target, and no price lookback window. The benchmark is `VNQ` bought and held.

**Known data limits before the test:**

- `VXVCLS` starts in December 2007, so this backtest starts in late 2007 rather than April 2005 (as in Trials 1 and 2). It still covers every major stress episode in `VNQ`'s history: 2008–2009, 2011, 2015, 2018, 2020, and 2022.
- FRED's archive first records a vintage for `VXVCLS` on `2011-06-06`; before that date, the harness estimates publication dates from the posting lag.
- Since May 2022, FRED occasionally posts a `VIXCLS` value on US holidays without a matching `VXVCLS` value; on weekly rebalances that follow a holiday, the two latest values can be one session apart.

## Expected and refutation

Expected: time in the market around 85% to 90%, a net Sharpe ratio above buy-and-hold `VNQ` (around `+0.45` to `+0.55`), a maximum drawdown well below `VNQ`'s `73%` and under the `50%` cap, and exposure-null `p <= 0.05` (improving sharply on Trial 2's `p = 0.99`).

The thesis is refuted if:

- The net Sharpe ratio is at or below buy-and-hold `VNQ` over the same sample.
- The exposure-null `p` is above `0.05`, meaning the weeks spent in bills do no better than random timing at the same exposure.
- The maximum drawdown exceeds the `50%` cap, or the strategy fails the 3-trial deflated Sharpe ratio (`< 0.95`) or StepM test.
