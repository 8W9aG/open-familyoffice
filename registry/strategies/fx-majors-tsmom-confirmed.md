# Dual-horizon confirmed time-series momentum across seven major FX pairs

Draw `draw-1202135628`: a revise draw for a weekly strategy in the FX market, revising `fx-majors-tsmom` (trial 2 in the `fx-majors-tsmom` family). The original `fx-majors-tsmom` remains published unchanged. This thesis is committed before any test.

## In brief

- **Claim:** Requiring a 12-month and a 3-month trend to agree makes currency momentum earn more than bills.
- **Rule:** Each week, hold each of seven major FX pairs long or short when its 252-day and 63-day returns agree, weighted by inverse volatility, else bills.
- **Result:** Sharpe -0.07 and +1.6% a year, against bills' +2.2% a year, from 1997 to 2026, with a drawdown of 25%; rejected.

## What failed in `fx-majors-tsmom`

Trial 1 (`fx-majors-tsmom`) held all seven major G10 US-dollar pairs (`EURUSD`, `USDJPY`, `GBPUSD`, `AUDUSD`, `NZDUSD`, `USDCAD`, `USDCHF`) every week with binary `sign(return(price, 252))` and equal weights against the default buy-and-hold benchmark. Even after `ibkr-fx` (#1189) replaced the stock per-share fee with IBKR Pro's 0.20 bp (USD 2.00 minimum) spot FX commission — lifting `fx-majors-tsmom` from −0.8%/yr to +1.4%/yr net (+50.3% total, Sharpe +0.21, DSR 0.874, passing `StepM`) — four concrete weaknesses kept it `rejected`:

- **Always-in binary sign flips drove excessive weekly turnover and failed `trading speed`.** Even under `ibkr-fx`, costs reached **69.2% of capital** (**58% of gross Sharpe**, well above Carver's one-third limit) at 2.66% daily turnover because pairs hovering near a zero 12-month return flipped directly between +100% long and −100% short across weekly rebalances while all seven pairs rebalanced drift every week (hitting IBKR's USD 2.00 per-order minimum).
- **No exit filter during trend reversals (post-2009 decay).** After Moskowitz, Ooi and Pedersen's (2012) 2009 sample end, raw 12-month binary trend earned a **−0.13** net Sharpe across 4,406 daily periods, riding late-cycle currency trends down for months after shorter-term momentum had already turned.
- **Unscaled equal weights across heterogeneous-volatility pairs.** Equal-weighting higher-volatility commodity/funding pairs (`AUDUSD`, `NZDUSD`, `USDJPY`) alongside calmer pairs (`EURUSD`, `USDCAD`) concentrated portfolio variance in the noisiest currencies (max drawdown −40.1%).
- **Distorted default benchmark (`#1184`).** Omitting `benchmark: cash` judged a long/short market-neutral FX trend rule against holding `USDJPY` long from 1996 (+208.1% / +3.8%/yr), rather than three-month Treasury bills (`DTB3`).

## The claim

Require **dual-horizon trend confirmation** across the same seven major G10 FX pairs (`EURUSD`, `USDJPY`, `GBPUSD`, `AUDUSD`, `NZDUSD`, `USDCAD`, `USDCHF`) at the `weekly` horizon: hold a pair **long** only when both its trailing 252-day (12-month) and 63-day (3-month) spot returns are strictly positive, hold it **short** only when both its trailing 252-day and 63-day spot returns are strictly negative, and step to **three-month Treasury bills (`DTB3`)** whenever the 12-month and 3-month trends disagree.

Weight confirmed pairs inversely by their trailing 252-day daily volatility (`weights: inverse_volatility`, `window: 252`) with a `25%` per-pair cap (`cap: 0.25`) so unconfirmed pairs and chop regimes automatically park capital in `DTB3` bills, and benchmark directly against `cash` (`DTB3`). Each held pair continues to earn its point-in-time FRED OECD three-month base-minus-quote carry (#1081).

Requiring 12-month and 3-month agreement creates a natural trend-confirmation buffer: pairs cannot whipsaw directly from long to short around zero, reversing trends exit months earlier into bills rather than absorbing full reversals, and stepping out of choppy pairs reduces active ticket counts and weekly turnover.

## The mechanism

Moskowitz, Ooi and Pedersen (2012) and Hurst, Ooi and Pedersen (2017) document time-series momentum in currencies driven by multi-quarter central-bank interest-rate cycles and slow macroeconomic adjustment. Menkhoff, Sarno, Schmeling and Schrimpf (2012) further show that shorter-horizon (1–3 month) currency momentum captures active directional persistence better than 12-month returns alone, which lose power once trends mature and reverse.

Requiring both the slow 12-month regime (`return(price, 252)`) and the medium-term 3-month trend (`return(price, 63)`) to share the same sign aligns trades with persistent central-bank policy divergences while stepping aside into risk-free bills during inflection points and range-bound regimes. Slow 252-day inverse-volatility weights with a 25% per-pair cap balance risk budgets across G10 pairs without inducing fast volatility-rebalancing churn (Carver 2023). Because both conditions apply pair by pair, the rule works identically across `XXX/USD` and `USD/YYY` quote conventions.

Those who pay the premium are slow-moving international capital flows, central-bank intervention desks leaning against rate-cycle adjustments, and corporate hedgers who react with a lag to monetary-policy shifts.

## The sources

- `fx-majors-tsmom` (this registry): trial 1 in family `fx-majors-tsmom` (+50.3% / +1.4%/yr net under `ibkr-fx`, Sharpe +0.21, DSR 0.874, StepM pass, but costs 69.2% / 58% of gross Sharpe and post-2009 Sharpe −0.13).
- `g10-fx-momentum-3m` (this registry): standalone monthly 3-month G10 FX momentum benchmark (+65.7% / +1.7%/yr net under `ibkr-fx`, Sharpe +0.25, DSR 0.917, costs 66.8% / 53% of gross Sharpe).
- Moskowitz, T. J., Ooi, Y. H. and Pedersen, L. H. (2012). Time series momentum. *Journal of Financial Economics* 104(2), 228–250 (reviewed in `docs/literature/time-series-momentum.md`).
- Menkhoff, L., Sarno, L., Schmeling, M. and Schrimpf, A. (2012). Currency momentum strategies. *Journal of Financial Economics* 106(3), 660–684 (reviewed in `docs/literature/currency-momentum.md`).
- Hurst, B., Ooi, Y. H. and Pedersen, L. H. (2017). A century of evidence on trend-following investing. *Journal of Portfolio Management* 44(1), 15–29 (literature issue #409).
- Carver, R. (2023). *Advanced Futures Trading Strategies* (reviewed in `docs/literature/`).
- Standard literature horizons (`long_window: 252` trading days / 12 months, `short_window: 63` trading days / 3 months, `vol_window: 252`, `cap: 0.25`) fixed before testing.

## The exact rule

- Tickers: `[EURUSD, USDJPY, GBPUSD, AUDUSD, NZDUSD, USDCAD, USDCHF]` (all seven G10 USD pairs in the registry, daily Yahoo FX closes #933, 1–3 bp quoted spreads, `ibkr-fx` fees #1189, and FRED OECD 3-month carry #1081).
- Horizon: `weekly`.
- Family: `fx-majors-tsmom` (trial 2 in the family, so DSR counts both trials; #1217).
- Benchmark: `cash` (three-month Treasury bills, FRED `DTB3`).
- Parameters: `long_window: 252`, `short_window: 63`, `vol_window: 252`, `cap: 0.25`, `zero: 0`.
- Signal (`score`): `return(price, 252)`.
- Condition (`when`): `(return(price, 252) > 0 and return(price, 63) > 0) or (return(price, 252) < 0 and return(price, 63) < 0)`.
- Sizing: `weights: inverse_volatility`, `window: 252`, `side: sign`, `cap: 0.25` (unconfirmed pairs and unallocated slots earn `DTB3`).

## The result expected, and what refutes it

Expected: substantially lower turnover and cost share of gross Sharpe than `fx-majors-tsmom` (69.2% of capital / 58% of gross Sharpe), aiming to pass Carver's one-third `trading speed` limit; smaller maximum drawdown than `fx-majors-tsmom`'s −40.1%; confirmed pair-weeks (where 12-month and 3-month signs agree) outperforming disagreed pair-weeks before costs; higher net Sharpe ratio and positive net excess return over `cash` (`DTB3`), lifting DSR over both family trials toward 0.95 while preserving `StepM`.

Refuted if mean excess return over `cash` after costs is at or below zero, if DSR over both family trials stays below 0.95, if StepM fails to reject zero alpha, if `trading speed` still fails Carver's one-third cost limit under weekly `ibkr-fx` rebalancing, if confirmed trend weeks fail to outperform disagreed weeks before costs, or if post-2009 out-of-sample excess returns over cash remain negative (confirming Menkhoff et al.'s warning that major-currency momentum has faded out of sample).

## The result

The test: `scripts/backtest.py fx-majors-tsmom-confirmed`, on Yahoo Finance daily G10 FX closes (`EURUSD`, `USDJPY`, `GBPUSD`, `AUDUSD`, `NZDUSD`, `USDCAD`, `USDCHF`, #933) evaluated at the `weekly` horizon from 1996-11-01 to 2026-12-02 (7,819 daily periods, 30.1 years), with `family: fx-majors-tsmom` (trial 2 in the family, #1217). Idle cash earns FRED's three-month bill rate (`DTB3`), which is also the `cash` benchmark; held FX pairs earn FRED OECD three-month base-minus-quote carry (#1081). Fills pay 1–3 bp quoted spreads plus IBKR Pro spot FX commissions (`ibkr-fx`, #1189) and the default 0.20%/yr short-borrow fee (#554). Sibling `fx-majors-tsmom` was refreshed so both family members count 2 trials.

**Verdict label: rejected.** Look-ahead oracle, **position** (68.12% mean gross exposure, 87.98% time in market), **risk-free rate** (`DTB3`), and **crisis windows** (covers LTCM/Russia, 2008 financial crisis, and 2020 Covid crash, #557) passed. **Deflated Sharpe ratio** (**DSR 0.197** vs 0.95 over 2 family trials), **StepM** (does not reject zero alpha at a 10% family-wise error rate), and **excess after costs and tax** (**−0.000101** a period vs `cash`) all failed, alongside warnings for **trading speed** (costs took **111%** of gross Sharpe, #391), short positions outside UK tax rules (`tax`), unregulated FX venues (#231), default borrow fee (#554), Yahoo survivorship (#231), lower tail exponent 2.36 ± 0.12 (#455), competitor (`cash`, #961), missing pre-2002 yen carry in 766 of 5,121 held `USDJPY` periods (#1081), **after the source** (4,405 periods after Moskowitz, Ooi & Pedersen's 2009-12-31 sample end: net Sharpe **−0.57** vs cash +10.64, #1342), and bad ticks (#441, #439).

| Metric | `fx-majors-tsmom-confirmed`, net (trial 2) | `fx-majors-tsmom`, net (trial 1) | Cash (`DTB3`) |
| --- | --- | --- | --- |
| Total | −14.4% | +50.3% | +99.2% |
| A year | −0.5% | +1.4% | +2.3% |
| Volatility | 6.0% | 8.0% | 0.2% |
| Sharpe ratio | −0.06 | +0.21 | +13.56 |
| Max drawdown | −56.4% | −40.1% | −0.0% |
| Turnover, a rebalance | 5.6% | 2.7% | |
| Mean gross exposure | 68.1% | 96.7% | |
| Costs, a share of capital | 102.7% | 69.2% | |
| Costs' share of the Sharpe ratio | 111% | 58% | |
| DSR (over 2 family trials) | 0.197 | 0.729 | |
| In-sample Sharpe (to 2009-12-31) | +0.57 | +0.46 | +18.26 |
| Out-of-sample Sharpe (after 2009-12-31) | −0.57 | −0.13 | +10.64 |

**The thesis was decisively refuted on every metric — turnover, costs, drawdown, and post-2009 out-of-sample returns:**

- **Our turnover expectation was backwards.** Requiring 3-month (`r63`) confirmation did not dampen churn: across 8,264 pair-weeks, raw 12-month `sign(r252)` flipped 571 times (6.91%/wk), whereas the dual-horizon gate triggered **1,562 entry/exit transitions (18.90%/wk — 2.74× as many)**. Importing the 3-month signal's zero-crossings into weekly rebalancing more than doubled turnover (2.7% → 5.6%) and lifted costs from 69.2% to **102.7% of capital** (111% of gross Sharpe).
- **The strategy worked in-sample (to 2009-12-31) and collapsed out-of-sample (2010–2026).** Before Moskowitz, Ooi and Pedersen's (2012) sample end, dual-horizon confirmation beat trial 1 (net Sharpe **+0.57** vs +0.46). After 2009-12-31, net Sharpe flipped cleanly to **−0.57** (losing money in both 2010–2019 and 2020–2026).

## Gross signal, transition, and regime decomposition

Evaluating all 8,264 post-warmup weekly pair observations before trading costs isolates both the in-sample/out-of-sample regime break and the single-pair `USDCHF` drag:

| Slice (before costs, weekly, following 12m sign) | Pair-weeks | Mean spot (bps/wk) | Mean carry (bps/wk) | Mean total (bps/wk) | `t`-stat (total) | Win rate |
| --- | --- | --- | --- | --- | --- | --- |
| Confirmed (`sign(r252) == sign(r63)`) — all | 5,478 | −0.29 | +0.35 (`t = +6.62`) | +0.06 | +0.03 | 50.5% |
| Confirmed — in-sample (`<= 2009-12-31`) | 1,396 | — | — | +3.23 | +0.65 | 52.9% |
| Confirmed — out-of-sample (`> 2009-12-31`) | 4,082 | — | — | −1.02 | −0.50 | 49.6% |
| Disagreed (`sign(r252) != sign(r63)`) — all | 2,785 | −0.89 | +0.33 (`t = +4.87`) | −0.56 | −0.21 | 50.2% |
| Disagreed — in-sample (`<= 2009-12-31`) | 717 | — | — | −4.37 | −0.70 | 50.9% |
| Disagreed — out-of-sample (`> 2009-12-31`) | 2,068 | — | — | +0.77 | +0.28 | 50.0% |

Per-pair confirmed weekly gross returns (bps/wk) show why the seven-pair basket lacked broad spot trend alpha:

| Pair | Confirmed weeks | Spot (bps/wk) | Carry (bps/wk) | Total (bps/wk, `t`-stat) | Win rate | Disagreed total (bps/wk, `n`) |
| --- | --- | --- | --- | --- | --- | --- |
| `USDJPY` | 1,022 | +5.06 | +0.96 | +6.02 (`+1.40`) | 52% | +5.14 (`487`) |
| `AUDUSD` | 665 | +1.63 | +1.23 | +2.86 (`+0.41`) | 51% | +2.95 (`352`) |
| `USDCAD` | 761 | +0.87 | −0.05 | +0.82 (`+0.19`) | 49% | −1.72 (`394`) |
| `GBPUSD` | 759 | +0.59 | −0.07 | +0.52 (`+0.10`) | 49% | −7.56 (`385`) |
| `EURUSD` | 758 | −0.02 | +0.10 | +0.08 (`+0.02`) | 51% | −4.98 (`384`) |
| `NZDUSD` | 760 | −2.03 | +0.76 | −1.27 (`−0.19`) | 51% | +1.28 (`382`) |
| `USDCHF` | 753 | −9.80 | −0.61 | −10.41 (`−1.91`) | 49% | −0.18 (`401`) |

- **Zero full-sample gross spot edge (−0.29 bps/wk, `t = −0.14`):** All of the tiny +0.06 bps/wk full-sample confirmed total came from positive carry (+0.35 bps/wk, `t = +6.62`). While the confirmation filter added +7.60 bps/wk in-sample (`+3.23` vs `−4.37` bps/wk through 2009), that spread reversed to **−1.79 bps/wk** out-of-sample (`−1.02` vs `+0.77` bps/wk after 2009).
- **`USDCHF` suffered −10.41 bps/wk (`t = −1.91`)** on confirmed trends across SNB intervention episodes (the 2011 floor and January 2015 −16.15% unpegging shock), while `USDJPY` (+6.02 bps/wk, `t = +1.40`) was the sole strong trend contributor.
- **Net subperiods vs cash (`DTB3`):**
  - **1996–2009 (13.5 yrs, in-sample):** +54.3% (+3.25%/yr, Sharpe +0.56, excess Sharpe +0.04, max DD −17.5%) vs cash +53.6% (+3.22%/yr).
  - **2010–2019 (10.3 yrs, out-of-sample):** −38.9% (−4.65%/yr, Sharpe −0.80, excess Sharpe −0.90, max DD −41.0%) vs cash +5.9% (+0.56%/yr).
  - **2020–2026 (7.1 yrs, out-of-sample):** −9.2% (−1.35%/yr, Sharpe −0.21, excess Sharpe −0.70, max DD −17.6%) vs cash +22.4% (+2.87%/yr).

## What it did without

- **Minor and emerging-market FX forwards (`wanted: wm-reuters-fx-forwards`).** Both trials in `family: fx-majors-tsmom` confirm Menkhoff et al.'s (2012) result that currency momentum is weak in the seven liquid G10 majors and has delivered negative net Sharpe since 2010 (−0.13 in trial 1, −0.57 in trial 2). Recorded `wm-reuters-fx-forwards` under `wanted` (#1039).
- **FX-native short-borrow accounting (#554).** FX shorts still pay a 0.20%/yr default equity borrow fee alongside `ibkr-fx` commissions and spreads.

## Literature issues opened

None new. Moskowitz, Ooi & Pedersen (2012), Menkhoff, Sarno, Schmeling & Schrimpf (2012), and Carver (2023) are already reviewed in `docs/literature/`, and Hurst, Ooi & Pedersen (2017) is tracked in #409.

## Rerun with a spread in every month (2026-12-27, #1358)

Yahoo's daily bars of a currency pair have no high or low after 2010-08-03, so the harness can't estimate a spread from them. The registry's quoted spreads held only from 2024. So each fill of a pair from 2010-09 to 2023-12 paid no spread. The quoted spreads now hold from 2010-09-01 (`registry/README.md`, `spread`). Only a fill before that date still pays an estimate from the bars' ranges, so an older remark here on estimated spreads up to 2024 holds only up to 2010-08. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +1.70% | +1.62% |
| Sharpe ratio, net | -0.059 | -0.073 |
| Maximum drawdown | -23.6% | -25.0% |
| Costs, of capital | 32.2% | 35.3% |
| Deflated Sharpe ratio | 0.279 | 0.249 |

The verdict does not change.
