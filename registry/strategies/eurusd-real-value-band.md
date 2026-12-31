# EUR/USD five-year real value with a nonlinear PPP threshold band

Draw `draw-1202063549`: a revise draw for `eurusd-real-value` (`strategies`, `fx`, `quarterly`). This thesis is committed before any test.

## In brief

- **Claim:** The euro reverts to its real value, so trading only large five-year misalignments beats bills with less whipsaw.
- **Rule:** At the start of each quarter, hold EURUSD long if the euro's five-year real fall is over 10%, short if its real rise is over 10%, else bills.
- **Result:** Sharpe +0.04 and +1.5% a year, against bills' +1.5% a year, from 2009 to 2026, with a drawdown of 19%; rejected.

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

## The result

The test: `scripts/backtest.py eurusd-real-value-band`, on Yahoo Finance daily `EURUSD=X` bars and real-time FRED CPI vintages (`CP0000EZ19M086NEST` and `CPIAUCSL`) from 2003-12-02 to 2026-12-02 (5,968 periods, 23.0 years). Idle cash earns FRED's three-month bill rate (`DTB3`), `EURUSD` positions earn FRED EUR–USD short-rate carry (#1081), fills pay IBKR costs (and a 0.20%/yr default borrow fee on shorts, reported before UK tax), and the benchmark is `cash` (`DTB3`).

**Verdict label: rejected.** Look-ahead oracle, position (34.92% mean gross exposure / time in market), FX carry, and **trading speed** (costs took **23%** of gross Sharpe, down from 27% in `eurusd-real-value` and cleanly inside Carver's one-third limit) passed. **Deflated Sharpe ratio** (**DSR 0.908** against 0.95, over 1 trial — up sharply from 0.750 in `eurusd-real-value`), **StepM** (does not reject zero alpha at a 10% family-wise error rate), **excess after costs and tax** (−0.000011 a period vs `cash`, more than halving `eurusd-real-value`'s −0.000028/period), **competitor** (`cash`, −0.000011 a period), and **tax** (short positions) failed.

| Metric | Strategy, net (before tax) | Cash benchmark (`DTB3`) | `eurusd-real-value` (un-banded) |
| --- | --- | --- | --- |
| Total | +36.7% | +51.3% | +19.8% |
| A year | +1.4% | +1.8% | +0.8% |
| Volatility | 5.4% | 0.2% | 7.7% |
| Sharpe ratio | +0.28 | +11.93 | +0.14 |
| Max drawdown | −19.1% | 0.0% | −32.8% |

Mean gross exposure fell from 78.0% to 34.9%, turnover was 0.2% a rebalance, capital efficiency was −0.8%, and total costs summed to 10.2% of capital (23% of gross Sharpe). Adding the ±10% nonlinear PPP band **doubled net Sharpe (+0.14 → +0.28)**, nearly doubled cumulative return (+19.8% → +36.7%), raised DSR from 0.750 to 0.908, and cut maximum drawdown from −32.8% to −19.1% — yet the strategy still fell slightly short of three-month Treasury bills (+1.4%/yr vs +1.8%/yr).

**The signal before costs (quarterly PPP misalignment bins, 2008–2026).** Separating the active post-warmup quarters by real-time 5-year real-value bin shows *both* why the ±10% band helped and why it still couldn't beat bills:

| Real-value bin (before costs, quarterly `EURUSD`) | Quarters | Spot/quarter | Carry/quarter | Total/quarter | Win rate | `t`-stat |
| --- | --- | --- | --- | --- | --- | --- |
| Outer long (`score > +10%`, euro cheap) | 21 | +0.69% | −0.32% | +0.36% | 61.9% | +0.43 |
| Inner long (`score ∈ [0, +10%]`, dropped) | 19 | −0.05% | −0.42% | −0.47% | 36.8% | −0.51 |
| Inner short (`score ∈ [−10%, 0)`, dropped) | 6 | +0.99% | +0.16% | +1.15% | 66.7% | +1.06 |
| **Outer (`\|score\| > 10%`, spot + carry)** | **21** | **+0.69%** | **−0.32%** | **+0.36%** | **61.9%** | **+0.43** |
| **Inner (`\|score\| ≤ 10%`, spot + carry)** | **25** | **+0.20%** | **−0.28%** | **−0.08%** | **44.0%** | **−0.11** |

- **Nonlinear PPP reversion appeared in spot returns:** When the euro was >10% cheap in 5-year real terms, `EURUSD` spot averaged **+0.69%/quarter (+2.74%/yr, 61.9% win rate, `t = +0.81`)**, whereas small long signals inside `[0, +10%]` averaged **−0.05%/quarter** spot and **−0.47%/quarter** after carry (36.8% win rate). Overall, outer-tail quarters beat inner-band quarters by **+0.45%/quarter (+1.8%/yr)** before costs (Welch `t = +0.39`).
- **Adverse carry consumed half the gross edge:** Whenever the euro became >10% cheap in real terms (e.g., 2015–2017 and 2022–2024), Eurozone short rates sat well below US short rates, costing **−0.32%/quarter (−1.28%/yr)** in negative carry and shrinking the outer-tail edge to +0.36%/quarter (+1.46%/yr) before trading costs — leaving net returns slightly below three-month bills.

**The thesis did not clear its statistical and benchmark hurdles.** Although the ±10% nonlinear PPP band clearly improved on `eurusd-real-value` on every metric (net Sharpe +0.28 vs +0.14, DSR 0.908 vs 0.750, max DD −19.1% vs −32.8%), two refutation conditions still triggered: mean excess return over `cash` remained slightly negative (−0.000011/period) and DSR (0.908) fell short of 0.95. On a single negative-carry currency pair over 23 years, even extreme >10% real PPP misalignments do not generate enough return above adverse carry and trading costs to clear cash cleanly.

## What it did without

- **A multi-currency G10 cross-section.** As noted in `eurusd-real-value`, Asness, Moskowitz and Pedersen (2013) diversify currency value across ten currencies so extreme undervalued/overvalued pairs appear simultaneously and idiosyncratic rate cycles average out; the rule grammar cannot yet read per-ticker CPI series across a multi-pair basket (#1188).
- **Carry conditioning.** Negative EUR–USD carry (−0.32%/quarter) ate nearly half of the outer-tail spot reversion (+0.69%/quarter); combining value with carry (or restricting value to positive-carry currencies) is a standard practitioner refinement, though testing it on one pair lacks power.
- **Full review of Taylor, Peel and Sarno (2001).** Opened as #1241.

## Literature issues opened

- #1241: Taylor, Peel & Sarno (2001), *International Economic Review* 42(4), 1015–1042 (Asness, Moskowitz & Pedersen 2013 is already reviewed in full in `docs/literature/value-momentum-everywhere.md`).

## Rerun with a spread in every month (2026-12-27, #1358)

Yahoo's daily bars of a currency pair have no high or low after 2010-08-03, so the harness can't estimate a spread from them. The registry's quoted spreads held only from 2024. So each fill of a pair from 2010-09 to 2023-12 paid no spread. The quoted spreads now hold from 2010-09-01 (`registry/README.md`, `spread`). Only a fill before that date still pays an estimate from the bars' ranges, so an older remark here on estimated spreads up to 2024 holds only up to 2010-08. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +1.59% | +1.59% |
| Sharpe ratio, net | +0.052 | +0.051 |
| Maximum drawdown | -18.8% | -18.8% |
| Costs, of capital | 0.8% | 0.8% |
| Deflated Sharpe ratio | 0.176 | 0.175 |

The verdict does not change.
