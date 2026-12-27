# G10 currency value and 12-1 momentum combined by rank, quarterly

Draw `draw-1207154213`: an explore draw for a quarterly strategy in the FX market. This thesis is committed before any backtest is run.

## In brief

- **Claim:** Combining five-year currency value and 12-1 momentum by cross-sectional rank earns a positive excess return over Treasury bills across seven G10 pairs.
- **Rule:** Each quarter, rank AUDUSD, EURUSD, GBPUSD, NZDUSD, USDCAD, USDCHF, and USDJPY by value and 12-1 momentum percentiles and weight long-short by distance from the mean.
- **Result:** −0.4% a year against bills' +1.5% a year (Sharpe −0.27) from 2008 to 2026, with a 30% drawdown; rejected.

## The claim

Across the seven major G10 US-dollar currency pairs (`AUDUSD`, `EURUSD`, `GBPUSD`, `NZDUSD`, `USDCAD`, `USDCHF`, `USDJPY`), combining five-year currency value and 12-1 currency momentum into a single cross-sectional rank-weighted long-short book rebalanced quarterly earns a positive risk-adjusted excess return over three-month US Treasury bills (`DTB3`) after spreads, FX commissions, and carry, and holds out of sample after the primary source's sample end (`2011-07-31`).

Prior single-style FX rules in the registry test five-year value and time-series momentum separately (`fx-five-year-value`, `fx-g10-value-band`, `g10-fx-momentum-3m`, `fx-majors-tsmom`), and neither cross-sectional 12-1 currency momentum nor a single-strategy rank-weighted value-plus-momentum composite has been tested in FX. Combining the two negatively correlated ranks inside one quarterly book nets offsetting leg positions before trading, reducing turnover and cushioning the funding-liquidity drawdowns that hit value alone.

## The mechanism

Asness, Moskowitz and Pedersen (2013) document that value and momentum both earn positive return premia across currencies and are strongly negatively correlated with each other, both within and across asset classes.

- **Value** buys currencies that have depreciated substantially over the prior five years and sells currencies that have appreciated, harvesting slow mean reversion toward purchasing-power equilibrium and macroeconomic risk premia. Its counterparties are trend extrapolators and pro-cyclical capital flows that push exchange rates past long-run equilibrium.
- **Momentum (12-1)** buys currencies that have appreciated over the prior year (skipping the most recent month) and sells those that have depreciated, capturing gradual information diffusion, slow central-bank policy cycles, and institutional capital flows that adjust over multi-quarter horizons. Its counterparties are passive hedgers, official reserve managers rebalancing toward fixed weights, and investors who anchor to recent exchange-rate levels.
- **Why combine them in one rank-weighted book.** Asness, Moskowitz and Pedersen (2013) show that value loads negatively on global funding-liquidity shocks while momentum loads positively, leaving the 50/50 combination nearly neutral to funding stress and raising the standalone currency Sharpe ratio from 0.44 (value) and 0.32 (momentum) to 0.69 in their 1979–2011 sample. Combining the two cross-sectional percentile ranks inside a single strategy nets opposing signals before execution (e.g., a currency that is both cheap on five-year value and falling on 12-1 momentum receives a neutral score rather than generating two offsetting trades) and rebalances only quarterly, keeping turnover and bid-ask costs low on slow-moving annual and five-year signals.

## The sources

- **Primary source:** Asness, C. S., Moskowitz, T. J. and Pedersen, L. H. (2013), "Value and Momentum Everywhere", *Journal of Finance* 68(3), 929–985, doi:10.1111/jofi.12021 (reviewed in `docs/literature/value-momentum-everywhere.md`). Their currency sample covers 10 developed currencies monthly from 1979 to July 2011. **Sample end: `2011-07-31`. Published: `2013`.** Their rule ranks assets cross-sectionally on 12-1 return (momentum) and five-year real exchange-rate reversal (value), weights each asset by its rank minus the cross-sectional mean rank scaled to equal long and short dollar legs, and combines value and momentum 50/50 (reporting gross Sharpe ratios of 0.44 for currency value, 0.32 for currency momentum, and 0.69 for the 50/50 currency combination in Table I). Their backtest is not evidence here; only the harness's result is.
- **Secondary sources:**
  - Menkhoff, L., Sarno, L., Schmeling, M. and Schrimpf, A. (2012), "Currency Momentum Strategies", *Journal of Financial Economics* 106(3), 660–684 (reviewed in `docs/literature/currency-momentum.md`; sample end `2010-01-31`, published `2012`), which finds that standalone cross-sectional currency momentum is concentrated in minor currencies and much weaker after spreads in developed currencies — motivating both quarterly rebalancing and combining momentum with value rather than running developed-currency momentum alone.
  - Kroencke, T. A., Schindler, F. and Schrimpf, A. (2014), "International Diversification Benefits with Foreign Exchange Investment Styles", *Review of Finance* 18(5), 1847–1883 (tracked in literature issue #1950), which documents the diversification benefit of combining currency value, momentum, and carry styles.

## The exact rule

- **Universe (`tickers`):** `AUDUSD`, `EURUSD`, `GBPUSD`, `NZDUSD`, `USDCAD`, `USDCHF`, `USDJPY` (all seven Yahoo Finance G10 dollar pairs with quoted spreads of 1–3 bps, IBKR FX commissions, and FRED OECD three-month interbank base-minus-quote carry).
- **Horizon:** `quarterly`, on daily bars.
- **Benchmark:** `cash` (three-month US Treasury bills, `DTB3`), matching the zero-net-investment benchmark used for long-short currency factors in Asness, Moskowitz and Pedersen (2013) and `docs/literature/value-momentum-everywhere.md`.
- **Parameters (fixed before the test, not tuned):**
  - `value_window: 1260` (five trading years of daily bars, 5 × 252).
  - `mom_window: 231` (eleven trading months of daily bars, 11 × 21).
  - `skip: 21` (one trading month skipped, forming 12-1 momentum).
  - `zero: 0`.
- **Signal (`score`):** At the start of each quarter, compute two cross-sectional components for each pair $i$ with at least 1,260 daily bars:
  1. Five-year nominal value: $v_i = 0 - \text{return}(\text{price}_i, 1260)$.
  2. 12-1 momentum: $m_i = \text{return}(\text{lag}(\text{price}_i, 21), 231)$.
  Convert each component into its cross-sectional percentile rank across available pairs, $p_{i,\text{val}} = \text{percentile}(v_i)$ and $p_{i,\text{mom}} = \text{percentile}(m_i)$, and sum them:
  $$S_i = p_{i,\text{mom}} + p_{i,\text{val}}$$
  written in the closed grammar as `difference(percentile(m_i), difference(value(zero), percentile(v_i)))`. Using `percentile` keeps both ranks on the identical $(0, 1]$ scale even in early years before all seven pairs have five years of history; once all seven pairs are active, $p_i = r_i / 7$, so $S_i - \bar{S}$ is an exact scalar multiple of $(r_{i,\text{mom}} - \bar{r}) + (r_{i,\text{val}} - \bar{r})$.
- **Quote-convention symmetry:** Both $v_i$ and $m_i$ reverse sign when a currency pair is inverted (up to the small arithmetic-vs-log return asymmetry on large moves). A cheap or rising foreign currency scores high on `XXX/USD` (held long: long foreign, short USD) and low on `USD/XXX` (held short: short USD, long foreign). When two foreign currencies sit at opposite extremes, the USD legs offset; when the USD itself is at an extreme across G10, the pairs align to trade the dollar.
- **Sizing:** `weights: score`, `side: long_short` (no `top` cutoff), gross exposure `1.0`. Every pair with $S_i > \bar{S}$ is held long in proportion to $S_i - \bar{S}$ (summing to $+0.50$), and every pair with $S_i < \bar{S}$ is held short in proportion to $\bar{S} - S_i$ (summing to $-0.50$). Because positive and negative deviations from the cross-sectional mean sum to the same magnitude, every pair's weight is strictly proportional to $S_i - \bar{S}$ — implementing Equation (1) of Asness, Moskowitz and Pedersen (2013) at half gross leverage (50 cents long, 50 cents short). Each pair earns or pays its point-in-time FRED OECD short-rate carry, and unencumbered cash earns `DTB3`.

## What it does without

- **Nominal rather than real five-year value.** Asness, Moskowitz and Pedersen (2013) deflate five-year spot changes by relative five-year CPI inflation; the rule grammar cannot currently attach per-ticker CPI series across a seven-pair basket (#1188), so this test uses nominal five-year spot changes (which can bias low-inflation currencies like `JPY` and `CHF`).
- **Seven G10 pairs instead of ten.** Yahoo Finance registrations here cover `AUD`, `EUR`, `GBP`, `NZD`, `CAD`, `CHF`, and `JPY` against `USD`, omitting the Scandinavian currencies (`SEK`, `NOK`, `DKK`) included in the paper's 10-currency developed universe.
- **Shorter sample and OECD monthly rates.** Yahoo FX daily histories begin around 1996–2006 (with five-year warm-up starting active multi-pair trading in the 2000s), omitting the paper's 1979–2000 years, and carry uses point-in-time monthly OECD 3-month interbank rates from FRED rather than daily 1-month FX forward points.
- **Arithmetic vs log returns across quote conventions.** Large multi-year swings create slight magnitude asymmetry between `XXX/USD` and `USD/XXX` pairs (e.g., a 33% fall in a foreign currency is `-33%` on `XXX/USD` versus `+50%` on `USD/XXX`), though cross-sectional rank/percentile transformation dampens extreme magnitude differences.

## Expected result and what refutes it

- **Expected:** A net Sharpe ratio above 0, an annualized net return exceeding three-month Treasury bills (`DTB3`), lower volatility and drawdown than standalone FX value (`fx-g10-value-band`) or momentum (`g10-fx-momentum-3m`), low trading-cost drag under quarterly rebalancing, and positive mean excess return over cash after the source's sample end (`2011-07-31`).
- **Refuted if:** Full-sample net Sharpe ratio is at or below 0, annualized net return fails to beat `DTB3`, mean excess return over cash after `2011-07-31` is at or below 0, or the deflated Sharpe ratio and StepM tests fail to reject zero alpha.

## The test

`uv run python scripts/backtest.py fx-g10-value-momentum`, 1 trial, on Yahoo Finance daily FX bars and FRED OECD three-month interbank rates from `2008-10-02` to `2026-12-06` (4,733 daily periods, 72 quarterly rebalances), with Modal rerun verification passing on separate hardware (`inputs` hash `8967d350e266bb483a9e09c3b673b98de7761cb11546b3889dedd78abe311e85`).

**Verdict label: rejected.** Net returns are before tax (the strategy holds short positions). The deflated Sharpe ratio is `0.066` against the `0.95` threshold over 1 trial (failed), StepM does not reject zero alpha at a 10% family-wise error rate (failed), and mean excess return over `DTB3` after costs is `−0.000088` a period (failed). Both the look-ahead oracle and the position check passed (`100.00%` mean gross exposure, `100%` time in market).

| Metric | Strategy, net | Treasury bills (`DTB3`) |
| --- | --- | --- |
| Total return | −17.7% | +30.0% |
| Return a year | −1.1% | +1.5% |
| Volatility | 6.6% | 0.1% |
| Sharpe ratio | −0.35 | — |
| Sortino ratio | −0.46 | — |
| Max drawdown | −33.1% | 0.0% |
| Mean gross exposure | 100.0% | — |

Trading costs totaled `14.5%` of capital over 18.2 years (`1.54%` average daily turnover), flagging the `trading speed` warning (`4,851%` of gross Sharpe) because gross performance was already negative rather than because quarterly turnover was excessive. Regression alphas against Fama–French five factors plus momentum (`−2.0%/yr`, SE `1.5%`, `R² = 1.1%`) and Carhart four factors (`−2.0%/yr`, SE `1.5%`, `R² = 1.1%`) are negative and indistinguishable from zero, with near-zero equity market beta (`−0.02`) and a small positive loading on equity momentum (`+0.033`, SE `0.008`).

**The `after the source` check.** Split at Asness, Moskowitz and Pedersen (2013)'s sample end (`2011-07-31`):

| Span | Periods | Strategy Sharpe | Benchmark (`DTB3`) Sharpe | Mean excess a period |
| --- | --- | --- | --- | --- |
| `2008-10-02` to `2011-07-31` | 737 | −0.15 | +13.05 | −0.000062 |
| `2011-08-01` to `2026-12-06` | 3,996 | −0.13 | +11.34 | −0.000093 |

The edge did not hold after the source's sample end (`−0.009%` mean excess a period across 3,996 periods), nor did it hold in the overlapping 2008–2011 tail of the paper's sample (`−0.006%` a period).

**The thesis did not hold.** Every refutation criterion triggered: full-sample net Sharpe was `−0.35`, net annualized return (`−1.1%`) trailed bills (`+1.5%`) by `2.6` percentage points a year, post-2011 excess return was negative, and both DSR (`0.066`) and StepM failed.

### Why it failed (quarterly gross decomposition)

Reconstructing the 72 quarterly rebalances (`2008-10` to `2026-10`) before trading costs separates the two legs, spot versus carry, and per-pair contributions:

| Component (gross, 72 quarters) | Mean / quarter | Annualized | Volatility | Gross Sharpe | Positive quarters |
| --- | --- | --- | --- | --- | --- |
| Five-year nominal value rank only | +0.005% | +0.02% | 6.83% | +0.00 | 36 / 72 |
| 12-1 momentum rank only | −0.244% | −0.98% | 6.85% | −0.14 | 34 / 72 |
| Combined value + momentum (total) | −0.310% | −1.24% | 6.33% | −0.20 | 30 / 72 |
| Combined — spot leg | −0.212% | −0.85% | 6.32% | −0.13 | 32 / 72 |
| Combined — carry leg | −0.098% | −0.39% | 0.43% | −0.90 | 24 / 72 |

Four mechanisms explain the loss:

1. **Neither standalone style earned a gross premium over 2008–2026 on these seven G10 pairs.** Five-year nominal value broke even (`+0.02%/yr`), while cross-sectional 12-1 currency momentum lost `−0.98%/yr` gross — consistent with Menkhoff, Sarno, Schmeling and Schrimpf (2012)'s finding that developed-currency cross-sectional momentum weakened sharply after the 1990s.
2. **Weak value–momentum diversification.** The quarterly gross return correlation between the nominal value sleeve and 12-1 momentum sleeve was only `−0.096` (far weaker than the `−0.60` cross-asset correlation reported in Asness, Moskowitz and Pedersen 2013), so combining them lowered annualized volatility only modestly (`6.8%` to `6.3%`) without lifting returns.
3. **Structural carry drag.** The combined book paid carry in two-thirds of quarters (`−0.39%/yr`, `24/72` positive), led by persistent short `USDJPY` exposure (`−3.56%` cumulative carry drag, mean weight `−0.059`) and `NZDUSD` (`−2.98%` carry drag).
4. **Nominal value bias and unintended directional USD exposure.** Without CPI deflation, the rule repeatedly bought `USDCHF` (`mean weight +0.061`, `−9.32%` cumulative spot loss, `−7.94%` total) as low-inflation `CHF` appreciated structurally, and bought `GBPUSD` (`mean weight +0.059`, `−8.66%` spot loss, `−8.84%` total) through sterling's post-2008 and post-Brexit slides. In addition, ranking mixed `XXX/USD` and `USD/XXX` pairs together generated substantial directional dollar exposure (`mean |net USD| = 0.54`, nonzero in `77.8%` of quarters) rather than a dollar-neutral cross-section, amplifying drawdowns in `2011` (`−12.9%`), `2024` (`−10.4%`), and `2025` (`−5.3%`).

## What it did without

- **Per-currency CPI deflation (`oecd-g10-cpi`, high impact).** Ranking five-year nominal spot changes rather than real PPP changes penalized the rule on chronically low-inflation `CHF` and `JPY` (#1188).
- **Daily 1-month FX forward points from 1979 (`LSEG` or `Bloomberg`, medium impact).** Yahoo Finance daily spot histories and monthly OECD interbank rates only begin multi-pair trading in late 2008 after five-year warm-up, omitting 29 years of Asness, Moskowitz and Pedersen (2013)'s 1979–2011 sample.
- **Scandinavian developed pairs (`USDSEK`, `USDNOK`, `USDDKK`, low impact).** Adding the three remaining G10 currencies with registered FRED OECD short rates would broaden the cross-section from seven to ten pairs.

These datasets are recorded under `wanted` in `registry/strategies/fx-g10-value-momentum.yaml`.

## Literature

- Asness, Moskowitz and Pedersen (2013), "Value and Momentum Everywhere", is reviewed in `docs/literature/value-momentum-everywhere.md`.
- Menkhoff, Sarno, Schmeling and Schrimpf (2012), "Currency Momentum Strategies", is reviewed in `docs/literature/currency-momentum.md`.
- Kroencke, Schindler and Schrimpf (2014), "International Diversification Benefits with Foreign Exchange Investment Styles", is tracked in open literature issue #1950.
- No new literature issues were needed because all three cited sources are already covered.

## Rerun with a spread in every month (2026-12-27, #1358)

Yahoo's daily bars of a currency pair have no high or low after 2010-08-03, so the harness can't estimate a spread from them. The registry's quoted spreads held only from 2024. So each fill of a pair from 2010-09 to 2023-12 paid no spread. The quoted spreads now hold from 2010-09-01 (`registry/README.md`, `spread`). Only a fill before that date still pays an estimate from the bars' ranges, so an older remark here on estimated spreads up to 2024 holds only up to 2010-08. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | -0.41% | -0.44% |
| Sharpe ratio, net | -0.269 | -0.273 |
| Maximum drawdown | -29.6% | -29.6% |
| Costs, of capital | 2.2% | 2.7% |
| Deflated Sharpe ratio | 0.125 | 0.122 |

The verdict does not change.
