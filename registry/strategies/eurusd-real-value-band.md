# EUR/USD five-year real value with a nonlinear PPP threshold band

Draw `draw-1202063549`: a revise draw for `eurusd-real-value` (`strategies`, `fx`, `quarterly`). This thesis is committed before any test.

## The claim

At the start of each quarter, hold `EURUSD` long when the euro's trailing five-year real depreciation against the US dollar exceeds **10%** (euro cheap in real purchasing-power terms), hold `EURUSD` short when the euro's trailing five-year real appreciation exceeds **10%** (euro rich in real terms), and hold three-month US Treasury bills whenever the five-year real change sits inside the `[−10%, +10%]` band of inaction.

This revision directly addresses why `eurusd-real-value` (`rejected`, +19.8% / +0.8%/yr net, Sharpe +0.14, DSR 0.750, mean excess over cash −0.000028/period) failed: it stayed 100% invested (`side: sign`) even on tiny 1%–5% real deviations where exchange rates follow a random walk and carry/volatility drown out any purchasing-power-parity (PPP) pull. Restricting trades to large (>10%) real misalignments should raise the Sharpe ratio, improve excess return over three-month Treasury bills (`benchmark: cash`), and reduce unnecessary FX risk and whipsaw while keeping costs well inside Carver's one-third limit.

## The mechanism

Taylor, Peel and Sarno (2001) show that real exchange-rate adjustment toward purchasing power parity is strongly **nonlinear** (ESTAR / threshold mean reversion): because of international goods-arbitrage costs, sticky prices, and non-tradable goods, small real misalignments inside a central band behave nearly like a random walk with negligible reversion speed. Only when real misalignment grows large — outside the band of inaction — does international trade and capital arbitrage exert meaningful mean-reverting force.

In `eurusd-real-value`, flipping between +100% and −100% `EURUSD` around `0%` kept the book fully exposed to FX volatility and adverse carry even when the five-year real exchange rate was near equilibrium. Adding a symmetric ±10% deadband sits safely in three-month Treasury bills during near-equilibrium quarters and commits FX risk only when real misalignment is large enough for nonlinear PPP reversion to overcome carry and trading costs.

## The sources

- Taylor, M. P., Peel, D. A., & Sarno, L. (2001). Nonlinear mean-reversion in real exchange rates: Toward a solution to the purchasing power parity puzzles. *International Economic Review*, 42(4), 1015–1042 (<https://doi.org/10.1111/1468-2354.00144>). Only its citation, abstract, and summary findings were read here; a literature issue will be opened for a full review.
- Asness, C. S., Moskowitz, T. J., & Pedersen, L. H. (2013). Value and momentum everywhere. *Journal of Finance*, 68(3), 929–985. Reviewed in full in `docs/literature/value-momentum-everywhere.md` (defines five-year real exchange-rate change as currency value).
- `eurusd-real-value` (this registry, draw `draw-1202044253`): the prior un-banded trial on the exact same `EURUSD` pair and real-time FRED CPI series (`CP0000EZ19M086NEST` and `CPIAUCSL`).
- Parameters (`window: 1260` daily bars ≈ 5 years, `months: 60` monthly CPI observations = 5 years, `upper_band: 0.10`, `lower_band: -0.10`) are un-tuned symmetric round defaults fixed before testing.

## The exact rule

- Ticker: `EURUSD` (`EURUSD=X`, Yahoo Finance daily bars; earns EUR–USD short-rate carry via FRED under #1081).
- Datasets: `fred` / `CP0000EZ19M086NEST` (Euro-area HICP, real-time ALFRED vintages) and `fred` / `CPIAUCSL` (US CPI, real-time ALFRED vintages).
- Horizon: `quarterly`. The rule acts at the start of each quarter.
- Benchmark: `cash` (three-month US Treasury bills, `DTB3`).
- Parameters: `window: 1260`, `months: 60`, `zero: 0`, `upper_band: 0.10`, `lower_band: -0.10`.
- Signal (`score`): `(0 − return(price, window)) − (return(series(fred.CP0000EZ19M086NEST), months) − return(series(fred.CPIAUCSL), months))` (identical five-year real-value score as `eurusd-real-value`; positive when the euro has depreciated in real terms).
- Condition (`when`): `score > $upper_band or score < $lower_band` (active only when 5-year real misalignment exceeds ±10%).
- Sizing: `weights: equal`, `side: sign` (+100% `EURUSD` when `score > 0.10`, −100% `EURUSD` when `score < −0.10`, 100% three-month Treasury bills inside `[−0.10, +0.10]`).

## The result expected, and what refutes it

Expected: filtering out near-equilibrium quarters inside `[−10%, +10%]` should raise net Sharpe ratio and annualised return well above `eurusd-real-value`'s +0.14 / +0.8%/yr, turn mean excess return over `cash` positive, keep costs well below Carver's one-third limit, and pass `DSR` (0.95).

Refuted if mean excess return over `cash` after costs and carry remains at or below zero, if `DSR` fails 0.95, if net Sharpe fails to beat `eurusd-real-value`'s +0.14, or if gross directional quarterly returns in the extreme outer tail (`|score| > 10%`) are zero or negative (which would refute nonlinear PPP mean-reversion on `EURUSD` over `2003–2026`).
