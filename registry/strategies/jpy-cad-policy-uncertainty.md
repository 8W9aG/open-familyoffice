# Yen versus Canadian dollar on US economic policy uncertainty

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
