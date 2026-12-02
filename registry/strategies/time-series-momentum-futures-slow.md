# Slow-weighted long-only time-series momentum in financial and metals CME futures

Draw `draw-1202112035`: a revise draw for `time-series-momentum` (`strategies`, `futures`, `monthly`), adding trial 8 to `family: time-series-momentum`. All prior trials (`time-series-momentum`, `time-series-momentum-etf`, `time-series-momentum-slow-weights`, `time-series-momentum-long-only`, `time-series-momentum-long-capped`, `time-series-momentum-long-nofut`, and `time-series-momentum-futures-long`) stay published unchanged. This thesis is committed before any test.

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
