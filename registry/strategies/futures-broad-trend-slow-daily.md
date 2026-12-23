# Broad futures on a daily 64/256-day trend, forecast-sized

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
