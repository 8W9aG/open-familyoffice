# Yen versus Canadian dollar on US economic policy uncertainty

## In brief

- **Claim:** Elevated US economic policy uncertainty should lift the safe-haven yen against the commodity-linked Canadian dollar, while calm uncertainty should favour the Canadian dollar.
- **Rule:** Each month, hold `JPYUSD` and `USDCAD` long when the 30-day mean of `USEPUINDXD` exceeds its 365-day median, and short both otherwise.
- **Result:** Returned −0.7% a year against bills' +2.3% (Sharpe −0.33, max drawdown −47.3%) from 1996 to 2026; rejected.

## Claim

When US economic policy uncertainty rises above its trailing one-year norm, the Japanese yen should outperform the Canadian dollar. When US economic policy uncertainty sits below that norm, the Canadian dollar should outperform the Japanese yen. A monthly, dollar-neutral rule that holds the yen long and the Canadian dollar short in high-uncertainty months, and reverses the pair in calm months, should beat three-month US Treasury bills after spreads, commissions, and carry.

## Mechanism

Elevated US fiscal, monetary, regulatory, or trade policy uncertainty prompts global investors to cut risky exposures and unwind carry trades funded in low-yielding safe-haven currencies. Capital flows back into the Japanese yen, while commodity-linked and US-trade-exposed currencies such as the Canadian dollar sell off. In calm policy regimes, investors rebuild carry and growth exposures, earning the positive Canada-minus-Japan short-rate differential and bidding up the Canadian dollar against the yen.

The counterparties who lose to the rule are leveraged carry traders who stay long commodity currencies and short the yen into policy-uncertainty spikes, and risk-averse hedgers who keep paying for yen protection after uncertainty has returned to normal levels. Because the book pairs `JPYUSD` with `USDCAD` in equal notional weights of the same sign, the US dollar leg cancels out, isolating the safe-haven-versus-commodity-currency spread.

## Sources

- **Main source:** Yosuke Kido (2016), "On the link between the US economic policy uncertainty and exchange rates," *Economics Letters*, Vol. 144, pp. 49–52. Using a DCC-GARCH model on monthly data from January 2000 to **December 2014** (`sample_end: 2014-12-31`, published **2016**), Kido documents that the correlation between US economic policy uncertainty and real effective exchange rate returns is consistently positive for the Japanese yen and consistently negative for high-yielding and risk-sensitive currencies, with the divergence intensifying during recessions. Kido studies contemporaneous correlations on monthly real effective exchange rates; turning that link into a start-of-month spot trading rule on `JPYUSD` and `USDCAD` using daily news uncertainty is this experiment's own step.
- **Signal source:** Scott R. Baker, Nicholas Bloom, and Steven J. Davis (2016), "Measuring Economic Policy Uncertainty," *Quarterly Journal of Economics*, Vol. 131(4), pp. 1593–1636 (open literature issue #4275), which constructs the newspaper-based US Economic Policy Uncertainty index published daily on FRED as `USEPUINDXD`.

## Dependency graph

Both `JPYUSD` and `USDCAD` (along with `CADUSD`) are members of the latest dependency graph build (`registry/graphs/all.json`, as of `2026-12-15`). Section 4 of `docs/tickers/USDCAD.md` and `docs/tickers/CADUSD.md` records that the latest build finds no usable edge into `USDCAD` or `CADUSD`, and `JPYUSD` has no ticker report in `docs/tickers/` yet. This thesis therefore uses no edge from the dependency graph and rests solely on Kido (2016) and Baker, Bloom, and Davis (2016).

## Exact rule and parameters

- **Horizon:** `monthly` (rebalanced at the start of each month).
- **Tickers:** `JPYUSD` and `USDCAD` (both suggested by `draw-1230012951`).
- **Signal series:** `fred` / `USEPUINDXD` (daily calendar-day US Economic Policy Uncertainty index, read point-in-time as public at the bar).
- **Parameters:** `month = 30` (trailing 30 calendar days) and `year = 365` (trailing 365 calendar days).
- **Score:** `difference(mean(series(fred.USEPUINDXD), month), median(series(fred.USEPUINDXD), year))`.
- **Sizing:** `weights: equal`, `side: sign`. When the 30-day mean of `USEPUINDXD` exceeds its 365-day median, the rule holds `+50% JPYUSD` and `+50% USDCAD` (net `+50% JPY` and `-50% CAD`, with the US dollar cancelling). When the 30-day mean is below the 365-day median, it holds `-50% JPYUSD` and `-50% USDCAD` (net `+50% CAD` and `-50% JPY`). When the difference is zero, it holds three-month US Treasury bills.
- **Carry and costs:** each leg earns or pays its OECD three-month interbank rate differential (`IR3TIB01JPM156N` vs `IR3TIB01USM156N` for `JPYUSD`; `IR3TIB01USM156N` vs `IR3TIB01CAM156N` for `USDCAD`) and pays its quoted spread (`1` bps for `JPYUSD`, `2` bps for `USDCAD`) plus IBKR's FX commission.
- **Benchmark:** `cash` (three-month US Treasury bills).

## Expected and refuting results

- **Expected:** a positive net excess return over three-month US Treasury bills after spreads, commissions, and carry, with a positive Sharpe ratio across the full sample and in the out-of-sample span after Kido's `2014-12-31` sample end, passing the harness's excess-return, deflated Sharpe ratio, StepM, and drawdown checks.
- **Refuted if:** the net return fails to beat three-month Treasury bills after costs and carry, the excess return over cash is not statistically positive, the edge disappears or reverses after `2014-12-31`, or carry drag and turnover erase the regime-switching gain so the strategy fails the harness checks.

## The result

**Verdict: rejected.** The thesis did not hold.

Over `7,836` daily bars from `1996-11-01` to `2026-12-29` (`362` months, `7,835` in-market periods), the strategy returned **−0.7% a year** (−20.0% total) at 8.5% annualised volatility, against **+2.3% a year** (+99.9% total) for three-month US Treasury bills. Its net Sharpe ratio was **−0.33**, Sortino **−0.49**, and maximum drawdown **−47.3%** (inside the 50% cap).

- **Excess after costs and tax (fail):** monthly Sharpe over bills trailed cash by −0.0978 (one-sided `p = 0.9610` over 362 months; per-period excess Sharpe −0.0196, mean excess −0.0103% per period).
- **Deflated Sharpe ratio (fail):** DSR `0.033` against the `0.95` threshold over 1 trial.
- **StepM (fail):** did not reject zero alpha at a 10% family-wise error rate.
- **Pool candidate (fail):** exposure-null `p = 0.982` (1.8th percentile), in-market excess return −0.010%, and in-market PSR `0.033` vs `0.95`.
- **After the source (fail):** split at Kido (2016)'s sample end (`2014-12-31`), the strategy did not beat cash in either window. Over the `4,716` periods before `2014-12-31`, its Sharpe was −0.12 (mean excess −0.014% per period); over the `3,120` out-of-sample periods after `2014-12-31`, its Sharpe was +0.16 against bills' +8.32, with mean excess −0.005% per period.
- **Factor regressions and costs:** Fama–French five-factor plus momentum alpha was −1.8% ± 1.5% a year (`Mkt-RF` beta −0.082 ± 0.013, `R² = 0.039`), and Carhart alpha was −2.0% ± 1.5%. Cumulative costs were 12.1% (838% of pre-cost Sharpe) at a daily turnover of 0.0231.

The contemporaneous correlation between US policy uncertainty and yen strength documented in Kido (2016) does not translate into a profitable start-of-month timing rule. Entering the yen leg after a 30-day rise in newspaper uncertainty arrives after the shock has already moved spot rates while paying negative yen-versus-CAD carry.

## What it did without

- **Early `USDCAD` history:** Yahoo Finance's `USDCAD=X` begins in September 2003 (`6,054` bars) whereas `JPYUSD=X` begins in November 1996 (`7,821` bars), so the first seven years held `JPYUSD` alone without the offsetting `USDCAD` leg.
- **Missing early Japanese carry:** OECD's monthly Japan three-month rate (`IR3TIB01JPM156N`) was unavailable for `1,449` of `JPYUSD`'s `7,835` held periods, leaving those bars without yen carry.
- **Lagged monthly rates and backfilled EPU vintages:** carry relies on lagged OECD monthly averages rather than daily overnight rates or FX forward points, and ALFRED's first vintage of `USEPUINDXD` is `2014-03-27`, so earlier values were backfilled and subject to archive revisions.
- **Tax and borrow-fee approximations:** short legs are evaluated before tax and with a default 0.20% annual borrow-fee warning.

## Wanted datasets

Recorded under `wanted` in `registry/strategies/jpy-cad-policy-uncertainty.yaml`:

- Daily `USDCAD` spot rates before 2003 (FRED H.10 `DEXCAUS`) to pair both legs across the full 1996–2026 sample.
- Daily Japanese and Canadian overnight rates (`TONAR` and `CORRA`) to replace lagged OECD monthly averages and fill the `1,449` periods missing Japanese carry.

## Literature issues

- Issue #4935: Review Kido (2016), "On the link between the US economic policy uncertainty and exchange rates."
- Baker, Bloom, and Davis (2016), "Measuring Economic Policy Uncertainty," is already tracked in issue #4275.
