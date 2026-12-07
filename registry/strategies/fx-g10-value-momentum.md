# G10 currency value and 12-1 momentum combined by rank, quarterly

Draw `draw-1207154213`: an explore draw for a quarterly strategy in the FX market. This thesis is committed before any backtest is run.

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
