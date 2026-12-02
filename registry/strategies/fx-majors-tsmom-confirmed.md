# Dual-horizon confirmed time-series momentum across seven major FX pairs

Draw `draw-1202135628`: a revise draw for a weekly strategy in the FX market, revising `fx-majors-tsmom` (trial 2 in the `fx-majors-tsmom` family). The original `fx-majors-tsmom` remains published unchanged. This thesis is committed before any test.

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
