# VNQ while the VIX term structure slopes upward

Draw `draw-1229111704`: a revise draw for a weekly strategy in real estate, revising [`vnq-sell-on-stress-and-downtrend`](vnq-sell-on-stress-and-downtrend.md) as the third trial of the [`vnq-vix-calm-regime-trend`](vnq-vix-calm-regime-trend.md) family. This thesis is committed before any test.

## In brief

- **Claim:** Holding `VNQ` while the VIX curve slopes upward (`VIXCLS < VXVCLS`) and bills when inverted beats buy-and-hold `VNQ`.
- **Rule:** Each week, hold 100% `VNQ` when `VIXCLS < VXVCLS`, else three-month Treasury bills.
- **Result:** Sharpe +0.47 against `VNQ`'s +0.33 from 2007 to 2026, with a drawdown of 42% against 68%; rejected.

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

## Results

The backtest runs from `2007-12-11` to `2026-12-28`, over `4,791` trading days (`229` months; `backtests/vnq-vix-term-structure.json`). Returns are net of costs and UK tax, with open positions not sold at the end. The verdict is **rejected**, and the thesis is refuted on statistical and timing grounds.

| | `vnq-vix-term-structure` | `VNQ` held | Trial 2 (`2005–2026`) | Trial 1 (`2005–2026`) |
| --- | --- | --- | --- | --- |
| Total return | +218.8% | +178.3% | — | — |
| Return a year | +6.3% | +5.5% | +4.5% | +3.5% |
| Volatility | 20.8% | 29.4% | 17.8% | 9.4% |
| Sharpe ratio | +0.36 | +0.33 | +0.24 | +0.21 |
| Sortino ratio | +0.52 | +0.47 | +0.33 | +0.29 |
| Largest drawdown | 49.3% | 67.7% | 50.5% | 21.2% |
| Time in market | 89.2% | 100% | 87% | 59% |

Checks that passed:

- **Maximum drawdown:** `49.3%`, under the `50%` cap (and `18.4` percentage points below `VNQ`'s `67.7%`).
- **Trading speed:** costs took `23%` of pre-cost Sharpe, within Carver's one-third limit.
- **Position:** mean gross exposure `89.2%`.

Checks that failed:

- **Deflated Sharpe ratio:** `0.860` against `0.95`, over the family's `3` trials.
- **StepM:** does not reject zero alpha at a 10% family-wise error rate.
- **Excess after costs and tax:** monthly Sharpe ratio over bills beats `VNQ` by only `+0.0072` (one-sided `p = 0.4448` over `229` months, against `0.10`), with mean daily excess `-0.000071`.
- **Pool candidate / timing:** exposure-null `p = 0.695` (percentile `30.5%`), in-market net return `+0.030%` a day against `VNQ`'s `+0.041%` on those same days, in-market PSR `0.945` against `0.95`.
- **After the source:** `1` period after `2026-12-24` (below the `36` needed), because the thesis rests on `docs/tickers/VNQ.md` and Trial 2's full-sample post-mortem.

The FF5 + momentum alpha is `+1.6% ± 3.8%` a year ($R^2 = 30.2\%$), indistinguishable from zero.

### Why it failed

The revision fixed Trial 2's main design flaw—sitting out for months after crisis bottoms—but could not turn that improvement into a statistically reliable edge after switching costs and whipsaws:

- **Crisis exits improved sharply.** The rule spent `517` days (`10.8%` of the sample) in bills, over which `VNQ` compounded `-42.8%` (`-0.029%` a day) while bills earned `+2.7%`, versus `+0.047%` a day for `VNQ` while the rule was invested. It avoided `-43.4%` in autumn 2008 (`2008-09-16` to `2008-12-15`), `-27.0%` in early 2009 (`2009-02-10` to `2009-03-30`), `-19.1%` in spring 2020 (`2020-03-03` to `2020-05-04`, re-entering three months earlier than Trial 2), and `-8.2%` in August 2011 (`2011-08-02` to `2011-09-06`).
- **Frequent short inversions whipsawed the rule.** The curve inverted `55` times over 19 years, and `VNQ` beat bills in `32` of those `55` spells (`58%`). Short inversions near local troughs missed sharp rebounds—including `+9.2%` in April–May 2025, `+8.0%` in December 2018–January 2019, `+5.1%` in January–February 2008, `+4.9%` in July 2008, and `+3.8%` in October–November 2018.
- **Switching costs and tax ate the residual gain.** Fifty-five round-trip switches consumed `23%` of pre-cost Sharpe (`69.2%` cumulative cost drag) and realized taxable disposals, leaving net Sharpe only `+0.03` above buy-and-hold `VNQ` (`p = 0.4448`) and in-market net returns below random timing (`p = 0.695`).

Across all three trials of `vnq-vix-calm-regime-trend`, VIX-based weekly timing on `VNQ` lowers maximum drawdown during 2008 and 2020, but does not beat buy-and-hold `VNQ` with statistical significance after costs and tax. Both earlier family members were rerun with `3` trials: `vnq-sell-on-stress-and-downtrend`'s DSR fell from `0.862` to `0.811` and `vnq-vix-calm-regime-trend`'s DSR fell from `0.833` to `0.778`; both stay `rejected`.

### What the test had to do without

- **No out-of-sample window:** `sample_end: 2026-12-24` leaves `1` bar after the source.
- **Shorter start than Trials 1 and 2:** `VXVCLS` begins in December 2007, omitting 2005–2007.
- **FRED posting lag and holiday mismatches:** direct Cboe evening closes (`cboe-vix-term-structure`) and historical `VNQ` quoted spreads (`vnq-quoted-spreads`) are recorded under `wanted` in `registry/strategies/vnq-vix-term-structure.yaml`.

### Literature

No new literature issue is needed: Moreira and Muir (2017), Cederburg et al. (2020), Moskowitz, Ooi and Pedersen (2012), and Pierzak (2025) already have pages in `docs/literature/`, and Simon and Campasano (2014) is tracked in open issue `#4095`.

## Rerun with a registered spread (2026-12-30, #4951)

This strategy holds `VNQ`, which had no registered spread. Each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2004-09-23, its inception, `VNQ` now pays Vanguard's quoted 1 bp spread. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +6.28% | +8.58% |
| Sharpe ratio, net | +0.360 | +0.474 |
| Maximum drawdown | -49.3% | -42.1% |
| Costs, of capital | 69.2% | 9.8% |
| Deflated Sharpe ratio | 0.860 | 0.939 |

The verdict does not change.
