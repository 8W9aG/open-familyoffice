# Long-only multi-asset time-series momentum in regulated CME futures

Draw `draw-1202011415`: a revision draw for a monthly strategy in the futures market, revising `time-series-momentum`. This thesis is committed before any test.

## The claim

At the start of each month, across eight liquid, regulated CME Group futures spanning all four asset classes of Moskowitz, Ooi and Pedersen (2012) — equity indexes (`ES`, `NQ`), US Treasuries (`ZN`, `ZB`), currencies (`6E`), and commodities (`GC`, `HG`, `ZC`) — hold long each contract whose trailing 252-weekday (~12-month) return is strictly positive. Weight active contracts inversely by their 63-weekday volatility and cap each at 25% (`max_weight: 0.25`) so sidelined slots earn three-month Treasury bills (`DTB3`). Benchmark directly against `cash` (`DTB3`).

This revision stays strictly inside the `futures` market (unlike `time-series-momentum-long-nofut`, which moved out of futures into ETFs and spot FX) while addressing the four concrete failures of `time-series-momentum` (`candidate`, +4.3%/yr vs +9.5%/yr 1/N, `excess` fail, `tax` fail, `regulated venues` fail, costs 57% of gross Sharpe):

1. **Unregulated venues and a BTC-dominated 1/N benchmark.** `time-series-momentum` mixed `BTC-USD` and spot `EURUSD` with equities, bonds, and two commodity futures, failing `regulated venues` and losing to its 1/N benchmark largely because passive `BTC-USD` and `SPY` compounded at +9.5%/yr. Replacing the mix with eight regulated CME Group futures across equities, Treasuries, FX, and commodities restores Moskowitz, Ooi and Pedersen's actual multi-asset futures domain and passes `regulated venues`, while `benchmark: cash` tests net trend-following edge directly against Treasury bills.
2. **Short-leg losses and UK tax exclusion.** `time-series-momentum` (`side: sign`) failed `tax` (short positions fall outside UK tax rules) and lost −1.95%/yr on its short leg (`papers/time-series-momentum/README.md`). Switching to `side: long` with a 25% per-contract cap eliminates short-leg drag, parks idle capital in `DTB3`, and brings UK tax into scope.
3. **Crude oil's negative close.** `CL` recorded −37.63 on 2020-04-20 on Yahoo's continuous front-month series; replacing `CL` with `HG` (copper) and `ZC` (corn) alongside `GC` (gold) keeps three distinct commodity sectors without negative-price distortion.
4. **High turnover and cost drag.** Removing short flips cuts rebalance turnover roughly in half relative to `side: sign` (which swings from +w to −w on every zero crossing), reducing the cost share of gross Sharpe.

## The mechanism

Moskowitz, Ooi and Pedersen (2012) and Hurst, Ooi and Pedersen (2017) document persistent 12-month return continuation across equity index, sovereign bond, currency, and commodity futures driven by slow investor underreaction to macroeconomic shifts, institutional rebalancing frictions, and central-bank policy cycles. Holding long only contracts with positive 12-month momentum harvests upward trends across uncorrelated asset classes (for example, long `ZN`/`ZB` and `GC` during equity bear markets, long `ES`/`NQ` during expansions) while stepping into Treasury bills when trends break down. Because Yahoo Finance's continuous front-month futures remain unadjusted across contract rolls (#464), this test also directly measures whether multi-asset diversification across financial futures (where equity and Treasury roll gaps are smaller than in contango-prone energy/livestock) can overcome Yahoo's continuous-series roll noise and futures spread costs.

## The sources

- Moskowitz, T. J., Ooi, Y. H. and Pedersen, L. H. (2012). Time series momentum. *Journal of Financial Economics* 104(2), 228–250 (reviewed in `docs/literature/time-series-momentum.md`).
- Hurst, B., Ooi, Y. H. and Pedersen, L. H. (2017). A century of evidence on trend-following investing. *Journal of Portfolio Management* 44(1), 15–29 (reviewed in `docs/literature/century-of-trend-following.md`).
- Huang, D., Li, J., Wang, L. and Zhou, G. (2020). Time series momentum: Is it there? *Journal of Financial Economics* 135(3), 774–794 (reviewed in `docs/literature/time-series-momentum-is-it-there.md`).
- `papers/time-series-momentum/README.md` (#652, #1091), which diagnosed `time-series-momentum`'s short-leg drag, futures roll drag, and `benchmark: cash` evaluation standard.

## The exact rule

- Tickers: `ES` (E-mini S&P 500), `NQ` (E-mini Nasdaq-100), `ZN` (10-Year US Treasury Note), `ZB` (30-Year US Treasury Bond), `6E` (Euro FX) — registered in this PR — plus existing `GC` (gold), `HG` (copper), and `ZC` (corn), all on Yahoo Finance continuous front-month series.
- Horizon: `monthly`.
- Benchmark: `cash` (three-month Treasury bills, FRED `DTB3`).
- Parameters: `lookback: 252`, `vol_window: 63`, `zero: 0`, `max_weight: 0.25`.
- Signal (`score`): `return(price(days: weekdays), lookback)`.
- Condition (`when`): `gt(return(price(days: weekdays), lookback), value(zero))`.
- Sizing: `weights: inverse_volatility`, `window: vol_window`, `side: long`, `cap: max_weight`.

## The result expected, and what refutes it

Expected: positive net annualized return over `cash` (`DTB3`) across the 2000–2026 sample (~26 years), lower volatility and shallower drawdown than a static 1/N futures book, passing UK `tax` and `regulated venues`, and substantially lower cost drag than `time-series-momentum`'s 57% of gross Sharpe. However, Yahoo Finance's unadjusted continuous front-month futures (#464) and daily CHL futures spread estimates remain active headwinds, so net excess Sharpe may lag `time-series-momentum-long-nofut`'s ETF/FX version (+0.46 excess Sharpe).

Refuted if mean excess return over `cash` after costs and tax is at or below zero, if gross monthly returns on positive-momentum contract-months fail to beat negative-momentum contract-months before costs, or if the deflated Sharpe ratio fails the harness's 0.95 level.
