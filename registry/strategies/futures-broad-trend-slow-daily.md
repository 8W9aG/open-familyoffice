# Broad futures on a daily 64/256-day trend, forecast-sized

## In brief

- **Claim:** A daily 64/256-day trend across 21 regulated futures beats three-month Treasury bills after costs under forecast sizing and a 10% buffer.
- **Rule:** Hold each contract long or short by `mean(price, 64) / mean(price, 256) - 1`, volatility-targeted at 20%, capped at 2x gross, with a 10% buffer.
- **Result:** Return +2.8% a year against bills' +2.1% from 1998 to 2026 (Sharpe +0.12, drawdown 38.4%, DSR 0.741); rejected.

## Claim

A slow 64/256-day trend filter across 21 regulated futures earns positive excess returns over three-month Treasury bills after costs. Forecast sizing, a 20% volatility target, and a 10% trading buffer control risk and turnover.

## Mechanism

Prices in liquid futures markets adjust slowly to macroeconomic shifts, supply shocks, and central-bank policy changes. Producers and consumers hedge their exposures without chasing price direction, while institutional investors rebalance slowly across asset classes. Those slow flows create multi-month trends across equities, bonds, currencies, metals, energy, grains, softs, and livestock.

Trend followers earn a risk premium for bearing choppy reversals and long drawdowns during range-bound periods. Diversification across 21 contracts in eight sectors reduces single-market noise and turns individual market skew into smoother portfolio returns. Scaling each position inversely by its own volatility keeps no volatile commodity from dominating the book. A 10% trading buffer avoids small daily rebalances that pay spread and commission without changing the signal.

## Sources

- **Main source:** Robert Carver (2023), *Advanced Futures Trading Strategies: 30 fully tested strategies for multiple trading styles and time frames*, Harriman House (`docs/literature/advanced-futures-trading-strategies.md`). The book appeared in 2023 and states no single sample end date across its 102 futures, so the spec sets `published: 2023`. Strategy 9 combines preset trend speeds up to 64/256 days with forecast scaling (average 10, cap 20). It uses a 20% annual volatility target and a 10% trading buffer.
- **Supporting evidence:** Brian Hurst, Yao Hua Ooi, and Lasse Heje Pedersen (2017), "A century of evidence on trend-following investing", *Journal of Portfolio Management* 44(1), 15–29 (`docs/literature/century-of-trend-following.md`). Their sample ends in 2016 and the paper appeared in 2017. Tobias J. Moskowitz, Yao Hua Ooi, and Lasse Heje Pedersen (2012), "Time series momentum", *Journal of Financial Economics* 104(2), 228–250 (`docs/literature/time-series-momentum.md`). Their sample ends in 2009 and the paper appeared in 2012.
- **Relation to existing registry units:** `softs-platinum-trend-daily` tested Carver's faster 16/64-day simple moving average on three thin commodities (`CC`, `SB`, `PL`). This strategy is a fresh explore trial (`draw-1223201838`), not a revision of that family. It tests Carver's slowest 64/256-day speed across all 21 long-history regulated futures, including four of the draw's suggested tickers (`6E`, `CT`, `HE`, `NG`).

## Dependency graph

In the `all-2020-01-01` build (`registry/graphs/suggested-edges.json`, #2437), 14 of the 21 futures have 27 incoming Granger edges, while 7 (`LE`, `NQ`, `SB`, `ZB`, `ZN`, `ZS`, `ZW`) have none. The strongest incoming edges include `yahoo-finance/EURUSD=X -> yahoo-finance/6E=F` (lag 1, sign +1) and `yahoo-finance/GLD -> yahoo-finance/GC=F` (lag 5, sign +1). They also include `yahoo-finance/SLV -> yahoo-finance/SI=F` (lag 5, sign +1) and `yahoo-finance/MGC=F` edges into `CC`, `CT`, `HE`, `NG`, and `ZC`. Those `MGC=F` edges stem from Yahoo's 2012 micro-gold scale break. Eight of the 21 contracts (`CC`, `CL`, `HO`, `NQ`, `PL`, `SB`, `ZB`, `ZC`) have ticker reports in `docs/tickers/`, whose section 4 notes strong volatility clustering in every contract.

This strategy uses none of those cross-series graph edges. Each contract trades strictly on its own 64/256-day price trend.

## Rule and parameters

- **Universe (21 regulated futures, full history from 2000–2001):**
  - Equities: `ES`, `NQ`
  - US Treasury rates: `ZN`, `ZB`
  - Foreign exchange: `6E`
  - Metals: `GC`, `SI`, `HG`, `PL`
  - Energy: `CL`, `HO`, `NG`
  - Grains: `ZC`, `ZS`, `ZW`
  - Softs: `CC`, `CT`, `KC`, `SB`
  - Livestock: `HE`, `LE`
  - We exclude `MGC`, which duplicates `GC` at one-tenth size and starts in April 2012.
- **Horizon and benchmark:** Daily rebalance against three-month Treasury bills (`cash`, `DTB3`).
- **Signal:** For each contract, compute `mean(price, 64) / mean(price, 256) - 1`. Carver (2023) uses exponential moving averages. This spec uses simple moving averages with the same 64-day and 256-day preset windows.
- **Sizing:** Forecast sizing (`weights: forecast`, `side: sign`) uses a 250-day scaling and volatility window (`window: 250`) and a 20% annual volatility target (`target_volatility: 0.20`). It sets a forecast cap of ±2 (`forecast_cap: 2.0`), a gross leverage cap of 2 (`leverage: 2.0`), and a 10% trading buffer (`buffer: 0.10`). We tune no parameters on the data.

## Expected result and refutation

- **Expected:** Across 25+ years of daily bars, the 21-contract book earns a net Sharpe ratio over bills near 0.5 to 0.9. It keeps trading costs below one-third of gross Sharpe ratio and holds a maximum drawdown below 35%. After Carver's 2023 publication date (2024–2026), the strategy maintains positive excess return over bills.
- **Refuted if:** The strategy fails the deflated Sharpe ratio check (`DSR < 0.95`) or fails the trading speed limit because costs consume the trend premium. It also fails if net excess Sharpe ratio is negative on the full sample or after 2023. Finally, it fails if maximum drawdown exceeds 50%.

## Result

The harness evaluated `futures-broad-trend-slow-daily` from `1998-11-06` to `2026-12-21` (7,103 daily bars) in `backtests/futures-broad-trend-slow-daily.json`. The verdict is **rejected**.

- **Full-sample return and risk:** Net return is `+2.6%` a year (`+104.8%` total) against `+2.1%` a year (`+80.4%` total) for three-month Treasury bills. Annualized volatility is `9.9%`, net Sharpe ratio is `+0.10`, Sortino ratio is `+0.13`, and maximum drawdown is `−37.8%`.
- **Blocking checks:** Deflated Sharpe ratio failed (`0.694` against `0.95` over 1 trial). StepM failed to reject alpha against zero at 10% family-wise error. Monthly excess Sharpe over bills beat cash by `+0.082` (`p = 0.2316` over 338 months), failing the 10% threshold. Maximum drawdown (`37.8%` against `50%`) and mean gross exposure (`105.7%` against `1%`) passed.
- **Trading costs and speed:** Daily turnover averaged `1.66%`, and total costs reached `184.3%` of starting capital. Those costs consumed `59%` of the gross Sharpe ratio, failing Carver's one-third trading speed limit.
- **After the source (Carver 2023, split `2023-12-31`):** The post-publication check passed. Over the 748 daily bars from 2024 to 2026, the strategy earned a Sharpe ratio of `+1.16` and mean daily excess return `+0.019%`. Before 2024, those figures were `+0.23` and `+0.0019%`.
- **Thesis outcome:** Refuted on the full sample. The strategy posted positive net excess return, near-zero market beta (`−0.017`), and strong post-2023 excess returns. However, full-sample costs and weak pre-2024 performance left the net Sharpe ratio below the `0.5` to `0.9` expectation and below the `0.95` DSR bar.

## Limitations and wanted data

- **Range-estimated spreads:** Yahoo Finance daily bars lack top-of-book quotes, so the harness estimates spreads from high-low ranges. That estimate drove `59%` cost drag even on a slow 64/256-day signal with a 10% buffer. Quoted CME spreads (`databento-cme`, high impact) would measure net performance accurately.
- **Early single-contract window and roll splices:** Platinum (`PL`) starts in 1997 while the other 20 futures start in 2000–2001. The first two years therefore hold a single contract. Yahoo's continuous front months also contain 471 bad-tick warnings and missing days. Back-adjusted contract histories (`norgate-futures`, medium impact) would remove those artifacts and extend the sample into the 1980s.
- **Simple versus exponential averages:** The spec uses simple 64/256-day moving averages because the grammar has no exponential moving average operator.

## Literature

All three cited sources already have full reviews in `docs/literature/`:

- Carver (2023): `docs/literature/advanced-futures-trading-strategies.md`
- Hurst, Ooi, and Pedersen (2017): `docs/literature/century-of-trend-following.md`
- Moskowitz, Ooi, and Pedersen (2012): `docs/literature/time-series-momentum.md`

We opened no new literature issues.

## Note of 2027-01-02: a second trial

`futures-broad-trend-few-rolls-daily` revises this unit, as trial 2 of its family (`draw-0102075826`). It leaves out the five contracts that roll most often, and it starts only when the universe is listed. It is rejected too. This unit's deflated Sharpe ratio now counts two trials, and its verdict stays rejected.
