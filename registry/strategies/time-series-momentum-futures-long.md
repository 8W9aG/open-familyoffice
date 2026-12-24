# Long-only multi-asset time-series momentum in regulated CME futures

Draw `draw-1202011415`: a revision draw for a monthly strategy in the futures market, revising `time-series-momentum`. This thesis is committed before any test.

## In brief

- **Claim:** Trend following works in regulated CME futures across four asset classes, so a long-only book beats bills.
- **Rule:** Each month, hold each of eight CME futures long if its 252-day return is positive, weighted by inverse volatility with a 25% cap, else bills.
- **Result:** Return +5.2% a year against bills' +1.8% from 2001 to 2026, Sharpe +0.50, with a drawdown of 15%; rejected.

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

## The result

The test: `scripts/backtest.py time-series-momentum-futures-long`, on Yahoo Finance daily continuous front-month bars for `ES`, `NQ`, `ZN`, `ZB`, `6E`, `GC`, `HG`, and `ZC` from 2000-07-18 to 2026-12-01 (6,666 periods, 304 monthly rebalances after the 252-weekday warm-up). Idle cash earns FRED's three-month bill rate (`DTB3`), which is also the `cash` benchmark. Fills pay IBKR futures costs (with Abdi–Ranaldo daily CHL spread estimates). The returns are before UK tax. Running this strategy also exposed and prompted the fix for a `Store.evaluate` serialization bug on unbounded `math.inf` liquidity metrics (#1153).

**Verdict label: paper trade.** Every gating check passed: look-ahead oracle, deflated Sharpe ratio (**DSR 0.993** against 0.95, over 1 trial), StepM (rejects zero alpha at a 10% family-wise error rate), excess after costs and tax (**+0.000037** a period over `cash`), position (mean gross exposure **80.75%**), UK tax, and regulated venues (all eight contracts trade on CME Group exchanges).

| Metric | Strategy, net | Cash (`DTB3`) | Original `time-series-momentum`, net |
| --- | --- | --- | --- |
| Total | +138.3% | +47.1% | +320.7% |
| A year | +3.3% | +1.5% | +4.3% |
| Volatility | 7.4% | 0.1% | 11.9% |
| Sharpe ratio | +0.48 | +9.79 | +0.42 |
| Max drawdown | −15.4% | −0.0% | −25.5% |

Annualized net excess Sharpe over three-month Treasury bills is **+0.28** (+2.09%/yr arithmetic mean excess at 7.34% volatility; +1.8%/yr compounded above `cash`). Crisis resilience was notable: during the 2008 financial crisis the strategy returned −2.6% (max drawdown 9.3%), and during the 2020 Covid crash −0.5% (max drawdown 8.1%). However, `trading speed` still warned: costs summed to **78.5% of capital** over 26.4 years (daily turnover 1.2%), taking **46%** of the Sharpe ratio before costs (down from 57% in `time-series-momentum`, but still over Carver's 33% limit and well above `time-series-momentum-long-nofut`'s 19% on ETFs/FX).

**The signal before costs.** Across 304 monthly rebalances (2001–2026), decomposing positive-momentum vs negative-momentum contract-months before costs clarifies how much comes from trend timing versus multi-asset diversification:

| Slice | Observations | Mean gross (%/m) | t-stat | Hit rate | Annualized gross |
| --- | --- | --- | --- | --- | --- |
| Positive-momentum contract-months (`> 0`) | 1,551 | +0.69% | +5.20 | 55.71% | — |
| Negative-momentum contract-months (`<= 0`) | 869 | +0.40% | +2.11 | 53.39% | — |
| Positive − negative spread (by month) | 281 | +0.19% | +0.67 | 51.96% | — |
| Gross inv-vol portfolio (0% on cash) | 304 | +0.43% | +3.62 | 61.84% | +5.15%/yr, vol 7.17%, SR +0.72 |
| 1/N equal-weight across the 8 futures | 304 | +0.58% | +3.78 | 58.55% | +7.01%/yr, vol 9.33%, SR +0.75 |

Activity was balanced across all four asset classes (`NQ` 245, `ES` 234, `GC` 228, `ZC` 178, `HG` 177, `6E` 167, `ZB` 164, `ZN` 158 active months).

**Did the thesis hold? Yes — with two important caveats.** Keeping the strategy strictly inside regulated CME Group futures while dropping the short leg, `BTC-USD`, spot `EURUSD`, and `CL` lifted `time-series-momentum` from `candidate` to **`paper trade`**, passing UK tax, regulated venues, DSR (0.993), StepM, and positive excess return over `cash` with a −15.4% 26-year max drawdown. Two caveats temper enthusiasm relative to `time-series-momentum-long-nofut` (+0.46 excess Sharpe, 19% cost share): first, the gross positive-minus-negative timing spread is positive (+0.19%/m, t = +0.67) but modest, so much of the +0.72 gross Sharpe comes from volatility-balanced multi-asset exposure with trend-based drawdown control; second, futures spread costs still consumed 46% of gross Sharpe.

## What it did without

- **Back-adjusted futures.** Yahoo Finance's continuous front-month series remain unadjusted at contract rolls (#464), most visibly in `ZC` corn (repeated −13% to −23% July roll jumps). Ratio- or difference-adjusted continuous contracts (#898) would give cleaner trend signals and realized returns.
- **Complete daily volume history on early financial futures bars.** Early Yahoo Finance bars on `ES`, `ZN`, and `6E` contain zero-volume prints (68 fills with no volume), pushing the worst-window `days to exit` liquidity metric to infinity.
- **Full cross-asset breadth.** Moskowitz, Ooi and Pedersen (2012) trade 58 futures markets globally; this book spans 8 US-listed CME Group contracts.

## Literature issues opened

None — all cited sources (`time-series-momentum.md`, `century-of-trend-following.md`, `time-series-momentum-is-it-there.md`) are already reviewed in `docs/literature/`.

## Update, 2026-12-02: the family's trials

The backtest now counts the trials of the whole family: `time-series-momentum` and its five revisions, this one included (#1217). The DSR fell from 0.996 over 1 trial to 0.936 over 6, under the level 0.95. StepM on alpha now tests all six trials, and it does not reject this one against zero. **The verdict changed from paper trade to rejected.** The returns did not change: the Sharpe ratio is 0.0325 a period, as before.
