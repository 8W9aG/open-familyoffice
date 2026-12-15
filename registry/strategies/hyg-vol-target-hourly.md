# High-yield bond ETF at a 10% volatility target, measured on hourly bars

Draw `draw-1215104112`: an explore draw for an hourly strategy in the bonds market. `HYG` is one of the draw's suggested tickers, and it has long hourly bars from Alpha Vantage. This thesis was written before any test.

## The claim

Scaling high-yield corporate credit to a constant volatility raises its Sharpe ratio and cuts its left tail, as Harvey et al. (2018) report for risk assets (equities and credit), when volatility is measured on hourly bars rather than on a slow multi-month daily window. An hourly rule that holds `HYG` (iShares iBoxx $ High Yield Corporate Bond ETF) at the lesser of `1` and a `10%` annual volatility target over its trailing 35 hourly bars (five trading sessions), kept within a 25% rebalancing buffer and holding three-month Treasury bills with the rest, earns a higher net Sharpe ratio than `HYG` bought and held and cuts its maximum drawdown.

## The mechanism

High-yield corporate bonds behave as a risk asset with an equity-like leverage effect: when credit spreads widen and prices fall, volatility rises and persists while near-term expected returns do not rise proportionally. Scaling exposure inversely with trailing volatility shrinks the position during turbulent selloffs, when return per unit of risk is lowest, and returns to full exposure in calm credit regimes, when high-yield coupons compound steadily.

Why hourly measurement matters here: in `vwehx-vol-target`, the monthly volatility-targeting rule on `VWEHX` used a 63-day daily window and failed to beat buy-and-hold Sharpe (+0.38 against +0.41) because it scaled down too late in fast credit selloffs (2008 and March 2020) and stayed scaled down through the sharp post-crash rebounds. Measuring realised volatility on 35 hourly bars (one trading week of 7-bar Alpha Vantage sessions) and reviewing the size hourly allows the rule to cut exposure within a day or two of a credit shock and scale back up within a week once intraday turbulence subsides — the same hourly mechanism that improved Sharpe and cut drawdown on equities in `spy-vol-target-hourly`. The 25% buffer prevents hourly noise from generating excessive spread costs.

Who loses to it: buy-and-hold credit investors and fixed-weight funds that keep full high-yield exposure through volatility spikes, and forced sellers who liquidate into widening spreads after turbulence has already begun.

## The sources

- **Harvey, C. R., Hoyle, E., Korgaonkar, R., Rattray, S., Sargaison, M., and Van Hemert, O. (2018)**, "The Impact of Volatility Targeting", *The Journal of Portfolio Management* 45(1), Fall 2018, pp. 14–33. Reviewed in [`docs/literature/impact-of-volatility-targeting.md`](../../docs/literature/impact-of-volatility-targeting.md). The paper scales positions to a 10% annual volatility target and claims that volatility targeting raises the Sharpe ratio of risk assets — equities and credit — while cutting left-tail risk and the volatility of volatility across all asset classes. Its samples end in `2017` and it was published in `2018`, so the spec sets `sample_end: 2017` and `published: 2018` for the after-source split. The review notes that credit results are stated in prose without a separate exhibit table, and explicitly lists "daily or intraday data" among the trials to count (#7).
- **Moreira, A. and Muir, T. (2017)**, "Volatility-Managed Portfolios", *Journal of Finance* 72(4), pp. 1611–1644. Reviewed in [`docs/literature/volatility-managed-portfolios.md`](../../docs/literature/volatility-managed-portfolios.md).
- **Cederburg, S., O'Doherty, M. S., Wang, F., and Yan, X. (2020)**, reviewed in [`docs/literature/volatility-managed-portfolios-reply.md`](../../docs/literature/volatility-managed-portfolios-reply.md), which shows that volatility-managed alphas often fail in real time and motivates a sceptical prior.
- **Related repo units:** [`vwehx-vol-target`](vwehx-vol-target.md) tested Harvey et al. (2018) on high-yield credit (`VWEHX`) at the monthly horizon with a 63-day window and a 5% target, ending `candidate` (DSR 0.995) but failing to beat VWEHX's Sharpe (+0.38 vs +0.41). Because this unit tests the same credit volatility-targeting thesis at a faster horizon and on a tradable high-yield ETF, it joins `family: vwehx-vol-target` so that the deflated Sharpe ratio counts both credit volatility-targeting trials (#7, #1217). [`spy-vol-target-hourly`](spy-vol-target-hourly.md) applied the same 35-bar hourly window and 25% buffer to `SPY` and earned a higher net Sharpe (+0.46 vs +0.40) and smaller drawdown (−41.0% vs −56.2%).

## What the dependency graph says

No research report exists yet for `HYG` in `docs/tickers/`. In `registry/graphs/suggested-edges.json` (`all-2020-01-01`, built `2020-01-01`), three incoming Granger edges point to `yahoo-finance/HYG`: `fred/IR3TIB01GBM156N` (lag 5, sign −1, monthly, q = 9.4e-15), `fred/IR3TIB01EZM156N` (lag 4, sign −1, monthly, q = 4.4e-05), and `yahoo-finance/VWEHX` (lag 5, sign +1, daily, q = 5.6e-04). Those are monthly and daily cross-series edges. This rule reads only `HYG`'s own hourly return volatility and uses none of those edges, so the spec lists no `edges`.

## The exact rule

- **Ticker:** `HYG`, on Alpha Vantage's regular-session hourly bars (`alpha-vantage-intraday`, seven bars per session; the first bar of each day includes the overnight move).
- **Horizon:** `hourly`, so the position size is checked at the close of each hourly bar.
- **Score:** `price`, so `HYG` is always eligible.
- **Sizing:** `weights: equal`, `side: long`, `window: 35`, `target_volatility: 0.10`, `buffer: 0.25`. Each hour, the interpreter computes the annualised standard deviation $\sigma_{35}$ of the last 35 hourly returns and targets a share $\min(1,\, 0.10 / \sigma_{35})$ of `HYG` (unlevered: scale-down only, never above `1`), with the remainder in three-month Treasury bills (`DTB3`). The `0.25` buffer holds the current share unchanged whenever the target stays within 25% of it.
- **Parameters (fixed before testing, zero tuning):**
  - `window: 35` (one trading week of 7-bar sessions, taken directly from `spy-vol-target-hourly`).
  - `target: 0.10` (Harvey et al. 2018's universal 10% volatility target, chosen from the paper without fitting to `HYG`'s sample volatility).
  - `buffer: 0.25` (taken directly from `spy-vol-target-hourly` and `crypto-vol-managed-hourly`).
- **Family:** `vwehx-vol-target` (trial 2 of the credit volatility-targeting family).
- **Benchmark:** `HYG` bought and held.

## The result expected, and what refutes it

**Expected:** a net Sharpe ratio modestly above `HYG` bought and held (Harvey et al. report gains on the order of 0.1 for risk assets), a substantially smaller maximum drawdown than `HYG`, low turnover thanks to the 25% buffer (keeping costs well below a third of gross Sharpe), and a lower annualised return than `HYG` because idle capital sits in bills during volatile spells.

**Refuted if:** the net Sharpe ratio is at or below `HYG` bought and held over the full sample or after the source's sample end (`2017-12-31`), if trading costs eat the gain, or if the harness rejects the unit on the deflated Sharpe ratio across the two-trial `vwehx-vol-target` family. A smaller drawdown without a higher net Sharpe ratio would again match Harvey et al.'s government-bond result rather than their credit claim, refuting the thesis.
