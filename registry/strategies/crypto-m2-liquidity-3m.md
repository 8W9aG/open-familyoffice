# Crypto allocation on three-month US M2 growth

Draw `draw-1202034159`: a revise draw for `crypto-m2-liquidity` (`strategies`, `crypto`, `quarterly`). This thesis is committed before any test.

## In brief

- **Claim:** A three-month window on US M2 growth reacts faster than a 12-month window, so it beats `crypto-m2-liquidity`.
- **Rule:** At the start of each quarter, hold BTC-USD and ETH-USD in equal shares while three-month US M2 growth is above zero, else bills.
- **Result:** Sharpe +1.04 against the benchmark's +1.12 from 2015 to 2026, with a drawdown of 88% against 88%; candidate.

## The claim

At the start of each quarter, hold `BTC-USD` and `ETH-USD` in equal shares when trailing **three-month** US M2 money stock growth (`fred` `M2SL`, real-time ALFRED vintages) is above zero, and hold three-month Treasury bills otherwise.

This is a second trial in the exact rule family of `crypto-m2-liquidity` (changing only `lookback_months` from `12` to `3`, aligning the money-growth window with the quarterly rebalance horizon). Removing the nine-month base-effect lag of a 12-month window should let the filter exit into bills promptly when US broad money stops expanding and re-enter crypto promptly when quarterly M2 growth resumes, improving net Sharpe ratio, drawdown, and excess return over `1/N` buy-and-hold relative to `crypto-m2-liquidity`.

## The mechanism

In `crypto-m2-liquidity` (`candidate`, +42.0%/yr net vs +49.1%/yr `1/N`, Sharpe +0.86 vs +0.94, max drawdown −87.9% vs −83.4%, mean excess −0.005563/period, StepM fail), the trailing 12-month US M2 growth filter failed specifically because of **base-effect lag**:

1. Trailing 12-month M2 growth remained above zero throughout the entire 2022 monetary-tightening bear market, because elevated 2021 expansion took nearly a full year to roll out of the 12-month window.
2. When 12-month M2 growth finally turned negative, it kept the strategy in Treasury bills for five quarters from `2023-Q2` through `2024-Q2` — sitting out two major recovery quarters (+56.7% and +68.8% in `1/N` crypto) even after broad money had stabilized on a shorter horizon.

Monetary-liquidity models of asset pricing (Baks & Kramer 1999; Kokabian 2025) link scarce, zero-cash-flow assets to shifts in broad money supply. If liquidity contractions do hurt crypto returns in real time, a one-quarter (`lookback_months: 3`) M2 growth filter matches the quarterly decision clock directly: it detects outright monetary contraction two to three quarters earlier than a 12-month trailing average and returns to crypto as soon as broad money resumes expanding over a single quarter, without incurring the high trading costs of daily trend filters.

## The sources

- Kokabian, P. (2025). The M2-Bitcoin elasticity: A cointegration analysis (2015–2025). *Journal of Economics and Social Dynamics* (<https://doi.org/10.63721/25JESD0104>, preprint <https://doi.org/10.20944/preprints202506.1963>). Tracked for full review in #1095.
- Baks, K., & Kramer, C. (1999). Global liquidity and asset prices: Measurement, implications, and spillovers. *IMF Working Paper* WP/99/168. Only its citation and abstract findings were read here; a literature issue will be opened for a full review.
- `crypto-m2-liquidity` (this registry, draw `draw-1201230451`): the prior trial in this exact rule family (`lookback_months: 12`), whose `What it did without` section identified shorter-window M2 growth / deceleration as the natural follow-up trial.
- The three-month lookback (`lookback_months: 3`) is fixed before testing to match one calendar quarter, with no parameter sweep.

## The exact rule

- Tickers: `BTC-USD` and `ETH-USD`, from Yahoo Finance (unchanged from `crypto-m2-liquidity`).
- Datasets: `fred` / `M2SL` (US M2 money stock, monthly real-time ALFRED vintages).
- Horizon: `quarterly`. The rule acts at the start of each quarter.
- Parameters: `lookback_months: 3`, `zero: 0`.
- Signal (`score`): `price` (equal selection of all available coins whenever `when` holds).
- Condition (`when`): `return(series(fred.M2SL), lookback_months) > $zero` (identical AST to `crypto-m2-liquidity`, so the ledger counts this as trial 2 in the same family).
- Sizing: `weights: equal`, `side: long` (equal shares of `BTC-USD` and `ETH-USD` when trailing 3-month US M2 growth is positive; 100% three-month Treasury bills otherwise).
- Benchmark: the default, `1/N` buy-and-hold of `BTC-USD` and `ETH-USD`.

## The result expected, and what refutes it

Expected: compared with `crypto-m2-liquidity`, exiting earlier in the 2022 monetary contraction and re-entering earlier in 2023–2024 should raise mean excess return over `1/N` above zero, lift net Sharpe above `1/N`'s +0.94, reduce maximum drawdown below `1/N`'s −83.4%, pass `DSR` across 2 family trials, and keep trading costs well below Carver's one-third limit.

Refuted if mean excess return over `1/N` buy-and-hold after costs and tax remains at or below zero, if net Sharpe still trails `1/N`, if maximum drawdown is not meaningfully reduced, or if the gross quarterly return during negative three-month M2 quarters is no worse than during positive three-month M2 quarters (which would show that even quarterly US M2 contraction fails to time crypto bear markets).

## The result

The test: `scripts/backtest.py crypto-m2-liquidity-3m`, on Yahoo Finance daily bars for `BTC-USD` and `ETH-USD` and real-time ALFRED vintages of FRED `M2SL` from 2014-09-18 to 2026-12-02 (4,458 periods, 50 calendar quarters). `ETH-USD` enters in November 2017, so `BTC-USD` trades alone before then. Idle cash earns FRED's three-month bill rate (`DTB3`), and fills pay IBKR costs. The returns are before UK tax.

**Verdict label: candidate.** Look-ahead oracle, deflated Sharpe ratio (**DSR 0.998** against 0.95; reported over 1 trial in the standalone backtest store, though this is the second trial in the `crypto-m2-liquidity` rule family), position (91.52% mean gross exposure), UK tax, and trading speed (costs took **31%** of gross Sharpe, inside Carver's one-third limit) passed. **StepM** (does not reject zero alpha at a 10% family-wise error rate), **excess after costs and tax** (−0.000207 a period vs `1/N`), and **competitor** (−0.000207 a period vs `BTC-USD`) failed.

| Metric | Strategy, net | 1/N buy and hold | `crypto-m2-liquidity` (12m) |
| --- | --- | --- | --- |
| Total | +5,899.8% | +12,959.2% | +7,091.6% |
| A year | +39.9% | +49.1% | +42.0% |
| Volatility | 69.4% | 65.8% | 69.1% |
| Sharpe ratio | +0.84 | +0.94 | +0.86 |
| Max drawdown | −87.9% | −83.4% | −87.9% |

Mean gross exposure was 91.5%, and turnover was 0.2% a rebalance. Costs summed to 323.6% of capital over 12 years and took 31% of gross Sharpe (up from 250.1% / 26% in `crypto-m2-liquidity` because the shorter window added an extra round-trip whipsaw in 2023–2024).

**The signal before costs (by quarter).** Separating the 50 calendar quarters into active crypto quarters (45) and Treasury-bill quarters (5: the partial start quarter `2014-Q3` before the first quarterly rebalance, plus 4 quarters where real-time trailing 3-month `M2SL` growth was negative) shows why shortening the window did not fix the timing failure:

- Even on a 3-month window, real-time `M2SL` growth remained positive throughout the entire 2018 and 2022 bear markets — including `2022-Q2` (`M2_3m = +1.89%`, when `1/N` crypto fell **−56.6%**) and `2022-Q4` (`M2_3m = +0.12%`, when `1/N` fell **−14.8%**).
- Real-time 3-month `M2SL` growth first turned negative at the `2023-Q1` rebalance (`M2_3m = −1.30%`), exiting right at the bottom as `1/N` crypto rallied **+72.1%**.
- It stayed in bills for `2023-Q2` (`1/N` +7.0%) and `2023-Q3` (`1/N` −11.5%), re-entered for `2023-Q4` (`M2_3m = +0.11%`, `1/N` +56.7%), then whipsawed back into bills for `2024-Q1` (`M2_3m = −0.28%`), missing the **+68.8%** spot-ETF rally before re-entering in `2024-Q2` (`M2_3m = +0.28%`, `1/N` −12.1%).
- Across the 4 negative-M2 signal quarters (`2023-Q1`, `2023-Q2`, `2023-Q3`, `2024-Q1`), `1/N` crypto averaged **+34.10% a quarter** (75.0% positive), *beating* the 45 active quarters' **+20.81% a quarter** (51.1% positive; active-minus-bill spread **−13.28%/quarter**, Welch `t = −0.57`). Including the partial start quarter `2014-Q3` (−15.4%), the 5 bill quarters averaged **+24.20% a quarter** (60.0% positive).

**The thesis did not hold.** Every refutation condition triggered: mean excess return over `1/N` remained negative (−0.000207/period), net Sharpe (+0.84) trailed both `1/N` (+0.94) and the 12-month original (+0.86), maximum drawdown was unchanged at −87.9%, and negative 3-month M2 quarters actually outperformed positive quarters before costs. US M2 only begins contracting *after* tighter financial conditions and rate hikes have already repriced crypto; combined with FRED's one-month publication lag, even a three-month nominal M2 filter exits after the crash and misses the rebound.

## What it did without

- **Real (inflation-adjusted) or global liquidity.** Nominal US `M2SL` stayed positive in early 2022 even as high CPI inflation turned real money growth negative and the Federal Reserve began tightening. Testing real M2 growth (`M2SL` minus `CPIAUCSL`) or Fed balance-sheet / policy-rate regimes would be a distinct family from nominal M2 level contraction.
- **A survivor-free, regulated sample.** `BTC-USD` and `ETH-USD` are survivors trading on Yahoo's composite of unregulated exchanges (both `survivorship` and `regulated venues` warned).
- **Full literature reviews.** Neither Kokabian (2025) (#1095) nor Baks & Kramer (1999) (#1196) has been read in full yet.

## Literature issues opened

- #1196: Baks & Kramer (1999), *IMF Working Paper* WP/99/168 (Kokabian 2025 is already tracked in #1095).

**2026-12-03 (#1701):** BTC-USD and ETH-USD now take their prices from Coinbase Exchange, a regulated venue, not from Yahoo Finance's composite of crypto exchanges. So the rerun starts on 2015-10-02, not 2014-10-02. The Sharpe ratio went from +0.80 to +1.03. The verdict doesn't change: candidate.
