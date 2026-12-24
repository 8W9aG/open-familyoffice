# High-yield bond ETF at a 10% volatility target, measured on hourly bars

Draw `draw-1215104112`: an explore draw for an hourly strategy in the bonds market. `HYG` is one of the draw's suggested tickers, and it has long hourly bars from Alpha Vantage. This thesis was written before any test.

## In brief

- **Claim:** Scaling HYG each hour to a 10% volatility target raises its Sharpe ratio and cuts its drawdown, as Harvey et al. (2018) claim for credit.
- **Rule:** Each hour, hold HYG at the lesser of 1 and 10% over its 35-hour volatility, kept within a 25% buffer, else bills.
- **Result:** Sharpe +0.17 against HYG's +0.27 from 2007 to 2026, with a drawdown of 25% against 35%; rejected.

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

## The result

**Rejected.** `uv run python scripts/backtest.py hyg-vol-target-hourly --family` ran the spec on Alpha Vantage's hourly `HYG` bars from 2007-04-20 to 2026-12-14 (34,503 hourly periods), net of spread and fees, before UK tax, with idle cash at FRED's three-month Treasury bill rate (`DTB3`). It is the second trial in `family: vwehx-vol-target` (re-running `vwehx-vol-target` lowered its DSR from 0.981 to 0.950 over 2 trials, leaving its verdict unchanged at `candidate`).

| Metric | Strategy, net | HYG bought and held |
| --- | --- | --- |
| Total | +61.7% | +106.5% |
| A year | +2.5% | +3.8% |
| Volatility | 6.7% | 10.2% |
| Sharpe ratio | +0.17 | +0.27 |
| Sortino ratio | +0.23 | +0.37 |
| Max drawdown | −25.4% | −35.2% |

- **Deflated Sharpe ratio:** `0.640` against the `0.95` threshold over 2 trials (`fail`).
- **StepM and excess return:** StepM does not reject zero alpha, and mean excess over `HYG` is `−0.000010` per period (Sharpe over bills trails `HYG` by `−0.004191` per period).
- **Exposure and costs:** Mean gross exposure is `86.3%`, with beta `0.59` to `HYG` and `0.13` to the equity market. Thanks to the 25% buffer, turnover is `0.12%` per rebalance and costs take only `6%` of gross Sharpe (`3.0%` of capital total), well within Carver's one-third limit. Costs did not cause the failure.
- **Exposure-matched null:** The strategy's timing sits at the `0.5%` percentile of random exposure paths with the same exposure profile (`p = 0.995`), with mean excess over exposure-matched `HYG` of `−0.0008%` per bar. On daily Fama–French five factors plus momentum, annualised alpha is `−0.88%` (SE `1.22%`, $t \approx -0.72$).
- **After the source:** Split at Harvey et al.'s sample end (`2017-12-31`, Sharpe ratios without subtracting bills): before it (18,770 periods), Sharpe `+0.27` against `HYG`'s `+0.44` (mean excess `−0.002%` per period); after it (15,733 periods), Sharpe `+0.62` against `HYG`'s `+0.43` (mean excess `+0.000%` per period, passing the `after the source` check).

## Where it won and where it lost

I computed these sub-period figures from the recorded returns in `backtests/hyg-vol-target-hourly.json` after the test; they chose nothing in the rule. Each Sharpe ratio is annualised excess over bills.

| Span | Periods | Strategy Sharpe | HYG Sharpe | Strategy total | HYG total |
| --- | --- | --- | --- | --- | --- |
| 2007 to 2009 | 4,717 | −0.33 | +0.08 | −5.5% | +3.5% |
| 2010 to 2014 | 8,779 | +0.49 | +0.77 | +17.0% | +36.6% |
| 2015 to 2017 | 5,274 | +0.43 | +0.55 | +7.8% | +11.6% |
| 2018 to 2019 | 3,511 | +0.66 | +0.66 | +9.1% | +10.1% |
| 2020 | 1,767 | +1.02 | +0.28 | +9.1% | +3.7% |
| 2021 and 2022 | 3,519 | −0.67 | −0.61 | −8.4% | −8.9% |
| 2023 to 2026 | 6,936 | +0.23 | +0.27 | +24.5% | +25.9% |

- **One year carried the post-2017 split:** In 2020, the 35-hour window worked exactly as hypothesised — scaling down early in March's escalating selloff and earning Sharpe `+1.02` (`+9.1%`) against `HYG`'s `+0.28` (`+3.7%`), reversing `vwehx-vol-target`'s monthly loss in 2020 (`−0.43` vs `+0.43`).
- **Every other stress episode hurt timing:** In 2007–2009, 2010–2014 (the 2010 Flash Crash and 2011 downgrade), 2015–2017 (energy high-yield stress), and 2021–2022, short volatility spikes were followed by high-volatility rebounds while 35-hour volatility remained above 10%. Scaling down after realised volatility rose cut maximum drawdown by 9.8 percentage points (`−25.4%` vs `−35.2%`), but repeatedly sold into stress and missed the snapback, driving the exposure-matched null to `p = 0.995`.

## Did the thesis hold?

No. Over the full 2007–2026 sample, net Sharpe (`+0.17`) fell well below `HYG` bought and held (`+0.27`), the deflated Sharpe ratio failed (`0.640` vs `0.95` over 2 trials), and exposure-matched timing was worse than 99.5% of random exposure paths. Although the after-source split (`2018–2026`) beat `HYG` (`+0.62` vs `+0.43`), that edge came entirely from 2020 while 2018–2019 tied and 2021–2026 trailed. Across both trials of `vwehx-vol-target` (monthly `VWEHX` and hourly `HYG`), unlevered volatility targeting on US high-yield funds cuts maximum drawdown by 5–10 percentage points at the cost of a lower Sharpe ratio — matching Harvey et al.'s (2018) government-bond result rather than their credit claim.

## What it had to do without

- **Pure credit excess returns and leverage:** `HYG` starts only in April 2007 (missing the 1998 and 2001–2002 default cycles), mixes Treasury duration with credit spreads, and the unlevered cap (`gross <= 1`) prevents scaling up during calm credit regimes where Harvey et al. (2018) earn part of their gain. Recorded `cdx-na-hy-intraday` under `wanted`.
- **Pre-2024 quoted spreads:** `HYG`'s quoted 1 bp spread in `registry/tickers/HYG.yaml` begins on `2024-01-01`; earlier years use range-estimated spreads. Recorded `hyg-quoted-spreads-pre-2024` under `wanted` (`impact: low`, since costs took only 6% of gross Sharpe).
- **Exponentially weighted, ex-dividend-adjusted volatility:** `target_volatility` uses a simple 35-bar standard deviation of `Close` returns (without adding back monthly ex-dividend drops, #1251, and mixing the overnight gap into the 09:30 ET bar) rather than Harvey et al.'s exponentially weighted volatility.

## Literature issues

None opened. Harvey et al. (2018), Moreira and Muir (2017), and Cederburg et al. (2020) are already reviewed in `docs/literature/`.
