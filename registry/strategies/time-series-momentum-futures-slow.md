# Slow-weighted long-only time-series momentum in financial and metals CME futures

Draw `draw-1202112035`: a revise draw for `time-series-momentum` (`strategies`, `futures`, `monthly`), adding trial 8 to `family: time-series-momentum`. All prior trials (`time-series-momentum`, `time-series-momentum-etf`, `time-series-momentum-slow-weights`, `time-series-momentum-long-only`, `time-series-momentum-long-capped`, `time-series-momentum-long-nofut`, and `time-series-momentum-futures-long`) stay published unchanged. This thesis is committed before any test.

## In brief

- **Claim:** Long-only futures trend following improves when volatility weights use a year of data and the book skips corn.
- **Rule:** Each month, hold each of seven CME futures long if its 252-day return is positive, weighted by 252-day inverse volatility with a 33% cap, else bills.
- **Result:** Sharpe +0.29 and +3.9% a year, against bills' +1.8% a year, from 2001 to 2026, with a drawdown of 19%; rejected.

## What failed in `time-series-momentum` and `time-series-momentum-futures-long`

The original `time-series-momentum` (`rejected`, +4.9%/yr, Sharpe +0.46, costs 258.9% of capital, DSR 0.901 over 7 trials) mixed unregulated `BTC-USD` and spot `EURUSD` with short legs that lost money and fell outside UK tax. Its pure-futures sibling, `time-series-momentum-futures-long` (`ES`, `NQ`, `ZN`, `ZB`, `6E`, `GC`, `HG`, `ZC`, `benchmark: cash`, `vol_window: 63`, `max_weight: 0.25`), resolved UK tax and regulated venues and passed `excess after costs and tax` (+3.6%/yr vs cash), yet was downgraded to **`rejected`** once family-wide DSR and StepM counted all 7 trials (Sharpe +0.52, DSR 0.899 vs 0.95, StepM fail) while also failing `trading speed` (costs 83.4% of capital, ~46% of gross Sharpe).

Three specific drags kept the pure-futures member below the ETF members (`time-series-momentum-long-capped`, Sharpe +0.88, costs 14.9%):

1. **Fast 63-day volatility estimation churned monthly futures weights.** Using `vol_window: 63` re-weighted every active futures contract each month as short-horizon volatility jumped, paying Yahoo's wide range-estimated futures spreads even when no trend signal changed sign. In the ETF branch (`time-series-momentum-slow-weights`, `time-series-momentum-long-capped`), slowing `vol_window` from 63 to 252 weekdays cut rebalance turnover and lifted net Sharpe.
2. **Unadjusted corn (`ZC`) roll cliffs distorted returns and cost drag (#464).** As flagged directly in `time-series-momentum-futures-long.md`, Yahoo Finance's unadjusted front-month `ZC=F` series contains repeated −13% to −24% mid-July old-crop-to-new-crop roll cliffs that no trader actually suffers on rolled contracts, plus wide agricultural high-low spreads.
3. **25% per-contract cap idled capital during concentrated multi-asset trends.** Raising the per-contract cap from 25% to one-third (`0.3333`, matching `time-series-momentum-long-capped`) lets three concurrent uptrends deploy full capital while still parking sidelined slots in three-month Treasury bills (`DTB3`) when fewer than three contracts trend upward.

## The claim

Stay strictly inside regulated CME Group futures across all four asset classes of Moskowitz, Ooi and Pedersen (2012)—US equity indices (`ES`, `NQ`), US Treasuries (`ZN`, `ZB`), FX (`6E`), and precious/industrial metals (`GC`, `HG`)—and apply the slow-weighted, capped, long-only monthly rule: hold long each contract whose trailing 252-weekday return is strictly positive, weighted inversely by its trailing **252-weekday** volatility (`vol_window: 252`), capped at **one-third** per contract (`max_weight: 0.3333`), with unallocated capital in three-month Treasury bills (`DTB3`, `benchmark: cash`).

The claim is that slowing volatility weighting to 252 weekdays, dropping unadjusted crop-year roll-cliff contract `ZC`, and raising the per-contract cap to one-third reduces futures trading costs toward Carver's one-third speed limit and raises net Sharpe ratio enough to clear the 8-trial family DSR (0.95) and positive net excess return over `cash` (`DTB3`).

## The mechanism

Moskowitz, Ooi and Pedersen (2012) and Hurst, Ooi and Pedersen (2017) attribute 12-month time-series momentum across equity, sovereign bond, currency, and commodity futures to slow institutional repricing of macroeconomic regimes and gradual monetary-policy cycles, while Huang, Li, Wang and Zhou (2020) show that long-only positive-trend exposure accounts for the bulk of net profitability. Carver (2023) demonstrates that blending or slowing volatility estimates (here 252 weekdays rather than 63) preserves risk parity across low-volatility Treasuries (`ZN`/`ZB`) and higher-volatility equities/metals (`ES`/`NQ`/`GC`/`HG`) while avoiding costly monthly position adjustments driven by transient volatility spikes. Dropping `ZC` retains commodity diversification through `GC` (gold) and `HG` (copper) without exposing Yahoo's unadjusted continuous series (#464) to seasonal agricultural crop-year splice cliffs.

## The sources

- Moskowitz, T. J., Ooi, Y. H. and Pedersen, L. H. (2012). Time series momentum (`docs/literature/time-series-momentum.md`, already reviewed).
- Hurst, B., Ooi, Y. H. and Pedersen, L. H. (2017). A century of evidence on trend-following investing (`docs/literature/century-of-trend-following.md`, already reviewed).
- Huang, D., Li, J., Wang, L. and Zhou, G. (2020). Time series momentum: Is it there? (`docs/literature/time-series-momentum-is-it-there.md`, already reviewed).
- Carver, R. (2023). *Advanced Futures Trading Strategies* (`docs/literature/advanced-futures-trading-strategies.md`, already reviewed), on slow volatility estimates and the trading speed limit (costs ≤ 1/3 of gross Sharpe).
- Prior family trials `time-series-momentum`, `time-series-momentum-futures-long`, and `time-series-momentum-long-capped` (this registry).
- Parameters (`lookback: 252`, `vol_window: 252`, `zero: 0`, `max_weight: 0.3333`) are inherited directly from `time-series-momentum-long-capped` and `time-series-momentum-futures-long`, fixed before testing.

## The exact rule

- Family: `time-series-momentum` (trial 8).
- Tickers: `ES`, `NQ`, `ZN`, `ZB`, `6E`, `GC`, `HG` (7 regulated CME/CBOT/COMEX futures spanning equities, Treasuries, FX, and metals; Yahoo Finance continuous front-month series).
- Horizon: `monthly`.
- Benchmark: `cash` (three-month US Treasury bills, FRED `DTB3`).
- Parameters: `lookback: 252`, `vol_window: 252`, `zero: 0`, `max_weight: 0.3333`.
- Signal (`score`): `return(price(days: weekdays), lookback)`.
- Condition (`when`): `return(price(days: weekdays), lookback) > $zero`.
- Sizing: `weights: inverse_volatility`, `side: long`, `window: vol_window`, `cap: max_weight`.

## The result expected, and what refutes it

Expected: compared with `time-series-momentum-futures-long` (Sharpe +0.52, costs 83.4% of capital / 46% of gross Sharpe, DSR 0.899), slowing `vol_window` to 252, dropping `ZC`, and raising the cap to 33.3% should lower cumulative costs as a share of capital and gross Sharpe, lift net annualised return and Sharpe ratio above +0.55–0.65, pass UK `tax`, `regulated venues`, and `excess after costs and tax` over `DTB3`, and test whether a pure Yahoo-futures TSMOM rule can clear DSR ≥ 0.95 across all 8 family trials despite unadjusted roll gaps (#464) and range-estimated futures spreads.

Refuted as a tradable strategy if mean excess return over `cash` (`DTB3`) after costs and UK tax is at or below zero, if `DSR` across all 8 family trials fails 0.95, or if costs still fail Carver's one-third trading speed limit. Refuted as an improvement over `time-series-momentum-futures-long` if net Sharpe ratio or cost share fails to improve over trial 7 (+0.52 Sharpe, 83.4% costs).

## The result

The test: `scripts/backtest.py time-series-momentum-futures-slow`, on Yahoo Finance continuous front-month daily bars for `ES`, `NQ`, `ZN`, `ZB`, `6E`, `GC`, and `HG` from 2000-08-31 to 2026-12-01 (6,634 periods, 26.3 years, 304 monthly rebalances after the 252-weekday warm-up). Idle cash earns FRED's three-month Treasury bill rate (`DTB3`), fills pay IBKR US-futures commissions plus half the Abdi–Ranaldo range-estimated spread (charged twice on scheduled contract rolls), UK tax applies, and the benchmark is `cash` (`DTB3`). All seven sibling backtests in `family: time-series-momentum` were refreshed so all eight trials count the whole family (#1217).

**Verdict label: rejected.** Slowing `vol_window` from 63 to 252 weekdays, dropping `ZC`, and raising the cap from 25% to 33.3% improved total return (+155.0% to **+174.6%**), annualised return (+3.6% to **+3.9%/yr**), net Sharpe (+0.52 to **+0.53**), and DSR (0.899 to **0.909** over 8 family trials), while passing **excess after costs and tax** (**+0.000061 a period** over `DTB3`), UK tax, and regulated venues. However, **DSR (0.909 vs 0.95 over 8 trials)**, **StepM**, and **trading speed (costs 82.1% of capital / 43% of gross Sharpe)** still failed.

| Metric | `time-series-momentum-futures-slow` (trial 8, net) | Gross (no costs/tax) | `time-series-momentum-futures-long` (trial 7, net) | Cash benchmark (`DTB3`) | 1/N buy and hold (7 contracts) |
| --- | --- | --- | --- | --- | --- |
| Total | +174.6% | +309.5% | +155.0% | +64.1% | +402.1% |
| A year | +3.9% | +5.5% | +3.6% | +1.9% | +6.4% |
| Volatility | 7.9% | 7.9% | 7.4% | 0.2% | 11.6% |
| Sharpe ratio | +0.53 | +0.72 | +0.52 | +12.13 | +0.59 |
| Max drawdown | −18.8% | −17.3% | −15.4% | −0.0% | −32.3% |
| Costs (% of capital / % of gross Sharpe) | 82.1% / 43% (fail) | — | 83.4% / 46% (fail) | — | — |

- **Checks passed:** look-ahead oracle, **excess after costs and tax** (+0.000061/period vs `DTB3`), position (86.07% mean gross exposure, 93.58% time in market), risk-free rate (`DTB3`), **UK tax**, and regulated venues (CME/CBOT/COMEX).
- **Checks failed:** deflated Sharpe ratio (0.909 vs 0.95 over 8 family trials), StepM, trading speed (43% of gross Sharpe, over Carver's one-third limit), futures roll (#464), tail exponent (2.67 ± 0.15), survivorship (#231), data quality (168 bad ticks >4σ).

### Cost, subperiod, and contract decomposition

- **Contract roll charges—not monthly weight churn—drove the 82.1% cost drag.** Slowing `vol_window` to 252 weekdays kept monthly one-way rebalance turnover low at just 25.5%/month (2.95×/year), yet cumulative costs barely budged from 83.4% to 82.1% of capital (46% to 43% of gross Sharpe). Because the harness charges double spreads on every quarterly/bi-monthly futures roll across Yahoo's wide range-estimated daily spreads, roll friction dominates any monthly futures rule until quoted CME spreads are available—in stark contrast to ETF sibling `time-series-momentum-long-capped`, which used the identical `vol_window: 252` and `cap: 0.3333` parameters and paid only 14.9% of capital.
- **Before costs, the signal beat 1/N on risk-adjusted return.** Gross return reached +309.5% (+5.52%/yr, Sharpe **+0.72**, excess Sharpe over `DTB3` **+0.49**, max DD −17.3%) versus +0.59 Sharpe and −32.3% max DD for 1/N buy-and-hold of the seven contracts.
- **Net subperiods vs cash (`DTB3`):** Net excess return was positive in every era, though strongest in 2000–2008:
  - **2000–2008 (8.3 yrs):** +70.1% (+6.58%/yr, Sharpe +0.89, excess Sharpe +0.52, max DD −13.8%) vs cash +26.4% (+2.85%/yr).
  - **2009–2019 (11.0 yrs):** +24.9% (+2.05%/yr, Sharpe +0.32, excess Sharpe +0.24, max DD −18.8%) vs cash +6.1% (+0.54%/yr).
  - **2020–2026 (6.9 yrs):** +29.2% (+3.78%/yr, Sharpe +0.44, excess Sharpe +0.13, max DD −15.1%) vs cash +22.4% (+2.97%/yr).
- **Per-contract gross attribution:** Equities and metals generated 100% of gross excess return over bills, while low-volatility Treasury and FX futures absorbed 41.6% of average portfolio weight under inverse-volatility sizing with near-zero or negative excess on Yahoo's unadjusted front-month prices:

| Contract | Active months (/304) | Avg portfolio weight | Gross raw PnL | Gross excess over `DTB3` |
| --- | --- | --- | --- | --- |
| `GC` (Gold) | 228 (75.0%) | 11.8% | +44.3% | +37.8% |
| `NQ` (Nasdaq-100) | 246 (80.9%) | 12.0% | +34.4% | +29.1% |
| `ES` (S&P 500) | 235 (77.3%) | 14.3% | +28.8% | +21.6% |
| `HG` (Copper) | 178 (58.6%) | 6.1% | +24.6% | +21.5% |
| `ZB` (30Y Bond) | 164 (53.9%) | 11.3% | +3.9% | +0.3% |
| `ZN` (10Y Note) | 158 (52.0%) | 16.0% | +0.9% | −4.6% |
| `6E` (Euro FX) | 167 (54.9%) | 14.3% | +2.8% | −4.6% |

### What it did without, and what follows

- **Back-adjusted CME futures with quoted spreads (`wanted: databento-cme-globex`):** Both pure-futures trials in this family failed `trading speed` (46% and 43% of gross Sharpe) and `DSR` solely because Yahoo's continuous futures omit contract-level roll adjustments (#464) and force range-estimated spreads (~20–40 bps) on every roll instead of real CME top-of-book spreads (~0.5–2 bps). Recorded `databento-cme-globex` under `wanted` in `registry/strategies/time-series-momentum-futures-slow.yaml` (#1039).
- **Literature issues opened:** None needed; Moskowitz, Ooi & Pedersen (2012), Hurst, Ooi & Pedersen (2017), Huang, Li, Wang & Zhou (2020), and Carver (2023) are already reviewed in full in `docs/literature/`.
- **Conclusion for this family:** Further parameter tweaks on Yahoo's unadjusted futures cannot solve a structural roll-spread cost wall (82% of capital). Within the current datasets, the ETF branch (`time-series-momentum-long-nofut`, `paper trade`; `time-series-momentum-long-capped`, `candidate`) captures the same multi-asset trend mechanism at one-fifth the cost. Revisit pure-futures TSMOM only once back-adjusted contract data with quoted spreads (#464, #898) land.
