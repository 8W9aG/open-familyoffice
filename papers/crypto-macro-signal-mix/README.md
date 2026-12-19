# Four Slow Crypto Signals in Equal Shares: Does Mixing Macro and Trend Sleeves Beat 1/N at Matched Exposure?

## Abstract

The portfolio [`crypto-macro-signal-mix`](https://open-familyoffice.com/portfolios/crypto-macro-signal-mix.html) allocates equal quarter weights across four long-only timing sleeves on Bitcoin (`BTC-USD`) and Ether (`ETH-USD`). The four sleeves are 180-day price momentum (`crypto-momentum-180d`), 12-month US M2 growth (`crypto-m2-liquidity`), 63-day broad US dollar depreciation (`crypto-dollar-falling`), and below-median equity volatility (`crypto-vix-calm`). Under protocol version 11 (#2948), its recorded verdict moved from "candidate" to "paper trade". That move happened because the excess check switched from mean excess return ($-0.000592$ per day after costs and UK tax) to the Sharpe ratio gap over three-month Treasury bills ($+0.001257$ per day). Across 4,163 daily bars from 21 July 2015 to 12 December 2026, we test whether the portfolio adds value at the benchmark's exposure and why it fails its own pre-registered thesis. Before tax, the mix earns an annualized excess Sharpe ratio of $1.097$ ($+56.95\%$ a year, $50.83\%$ volatility, $-62.73\%$ maximum drawdown) against $1.001$ ($+62.10\%$ a year, $72.74\%$ volatility, $-88.23\%$ drawdown) for weekly-reset 1/N buy and hold. That $+0.096$ Sharpe lead lies inside its 95% paired circular block-bootstrap interval ($[-0.142, +0.353]$, $P(\Delta\mathrm{SR} \le 0) = 0.235$), shrinks to $+0.021$ on monthly compounded returns ($P = 0.443$), and falls by 75% to $+0.024$ a year after UK capital gains tax. The harness's exposure-matched null test returns $p = 1.000$. Moreover, the combined portfolio trails two of its own members—`crypto-dollar-falling` ($1.470$) and `crypto-vix-calm` ($1.179$)—and trails the naive equal-weight average of its four standalone members ($1.318$) by $3.48$ bp per day ($0.221$ Sharpe). That gap arises because the portfolio inherits the weekly rebalance cadence of its rejected momentum sleeve, re-evaluating three slower macro gates every week and incurring $-11.16$ bp of mean drag on post-rebalance Tuesdays. StepM rejects zero CAPM alpha ($+2.35$ bp per day, $t = 1.512$, $p = 0.064$ at 10,000 replicates) at 10% familywise error across all 50 seeds and block lengths. However, it fails at 5% ($0/50$ seeds), fails whenever we drop 2016, 2017, 2018, or 2022, and fails on both halves of the 2020 and 2022 splits. Distinguishing the mix from weekly-reset 1/N at 80% power would require 202 years of paper trading before tax and 3,238 years after UK tax.

**Status:** Preprint. Work left: #1604, #1593, #1158.

## Note of 16 December 2026

From protocol version 13 (#3118), a paper trade's maximum drawdown must be at most 50%, or at most 50% once vol-targeted to its benchmark's volatility. On the rerun of 16 December 2026, the portfolio's maximum drawdown is 62.7%. The portfolio is already less volatile than its benchmark, so vol-targeting does not scale it down, and the exemption does not apply. So its verdict is now *candidate*. Its other checks still pass, and its returns are the same as before on every shared day. The text below gives the record of the earlier protocol.

## Note of 19 December 2026

From 19 December 2026 (#3552), each sleeve of a portfolio decides at its own horizon. Before, the portfolio asked all four sleeves for new targets each week, at the clock of `crypto-momentum-180d`. This paper named that shared clock as one cause of the cadence-and-rebalancing drag. On a rerun with the same data, the Sharpe ratio over bills goes from 1.15 to 1.31, the maximum drawdown from 62.7% to 58.1%, and the turnover from 1.34% to 1.00% a day. The drawdown is still over the cap of 50%, so the verdict stays *candidate*. The text below gives the results of the earlier clock.

## Note of 20 December 2026

From 20 December 2026 (#2068), each sleeve's book drifts with its prices between the sleeve's own decisions, as it does when the sleeve runs alone. Before, the portfolio rebalanced each sleeve to its last targets each week. On a rerun with the same data, the Sharpe ratio goes from 1.31 to 1.33 and the turnover from 1.00% to 0.92% a day. The maximum drawdown stays 58%, so the verdict stays *candidate*.

## Introduction

In this repository, any portfolio whose recorded backtest receives the verdict "paper trade" requires a standalone research paper before live or paper deployment (#1846). The portfolio [`crypto-macro-signal-mix`](https://open-familyoffice.com/portfolios/crypto-macro-signal-mix.html) revises `crypto-signal-mix`, an earlier three-sleeve crypto portfolio whose daily 20-day moving-average sleeve (`crypto-trend-ma`) generated $6.74\%$ daily turnover and surrendered most of its pre-cost edge to trading costs. To solve both cost drag and signal redundancy, `crypto-macro-signal-mix` combines four slower timing sleeves in equal quarter weights: weekly 180-day price momentum (`crypto-momentum-180d`), quarterly US M2 money-supply growth (`crypto-m2-liquidity`), quarterly broad US dollar depreciation (`crypto-dollar-falling`), and monthly low equity volatility (`crypto-vix-calm`).

On 14 December 2026, protocol version 11 (#2948) moved the portfolio's verdict in `backtests/portfolios/crypto-macro-signal-mix.json` from "candidate" to "paper trade". Under the previous protocol, the excess check required a positive mean excess return after costs and tax. `crypto-macro-signal-mix` failed at $-0.000592$ per day because its mean gross exposure is only $63.05\%$. Protocol 11 replaced mean excess return with the Sharpe ratio gap over three-month Treasury bills after costs and tax so that holding idle cash cannot penalize a risk-adjusted edge. Under that rule, the portfolio passed by $+0.001257$ per day ($+0.024$ annualized). Yet the portfolio's own pre-registered thesis already recorded a refutation because its net Sharpe ratio trailed its best member.

This paper evaluates `crypto-macro-signal-mix` under the project's [research questions](../../docs/research-questions.md) and addresses issue #2982. Our contributions are fourfold:

- We test whether the portfolio adds reliable value at the benchmark's exposure, beta, and volatility, both before and after UK capital gains tax, using paired circular block bootstraps and leveraged financing spreads.
- We decompose member contributions, pairwise correlations, and leave-one-out subsets, uncovering a $3.48$ bp per day ($0.221$ Sharpe) cadence-and-rebalancing drag caused by running monthly and quarterly macro sleeves on the weekly clock of a rejected momentum sleeve.
- We stress-test the StepM CAPM-alpha rejection across seeds, block lengths, single-year omissions, and post-2020 / post-2022 regime splits, and test the Deflated Sharpe Ratio against realistic multi-trial counts and fat-tailed returns.
- We compute Lo (2002) paper-trading horizons and state explicit refutation criteria for live or paper evaluation.

## Related work

Equal-weight allocation across sleeves rests on DeMiguel et al. (2009), who show that $1/N$ portfolios match or beat mean-variance optimizers out of sample because estimation error in expected returns and covariances outweighs theoretical efficiency gains. In our setting, however, all four sleeves trade the exact same two long-only assets (`BTC-USD` and `ETH-USD`) against three-month Treasury bills. Equal weighting therefore diversifies timing signals rather than underlying asset classes, and pairwise correlations remain high ($0.570$ to $0.801$).

Each sleeve draws on a distinct empirical channel. First, Moskowitz et al. (2012) document time-series momentum across futures markets, while Liu and Tsyvinski (2021) document time-series momentum and attention predictors in cryptocurrency returns. Liu et al. (2022) further document a three-week cross-sectional crypto momentum factor across 1,707 coins. `crypto-momentum-180d` applies a 180-day time-series sign filter weekly. Second, Avdjiev et al. (2019) link a stronger broad US dollar to tighter global bank leverage and reduced risk appetite. `crypto-dollar-falling` interprets that mechanism as a quarterly gate on crypto exposure, though Avdjiev et al. (2019) test no cryptocurrency rule. Third, Iyer (2022) documents rising return and volatility spillovers between crypto and equity markets after early 2020. `crypto-vix-calm` reads the CBOE VIX below its 252-day median as a monthly risk-on filter. Fourth, `crypto-m2-liquidity` applies a quarterly 12-month US M2 growth gate (whose motivating cointegration study remains under review in #1095). None of these sources tests the four gates combined.

For statistical evaluation, we follow Bailey and López de Prado (2014) for the Deflated Sharpe Ratio (DSR) and Romano and Wolf (2005) for stepwise multiple testing (StepM) with Newey and West (1987) heteroskedasticity- and autocorrelation-consistent standard errors. We also follow Politis and Romano (1992) and Ledoit and Wolf (2008) for circular block-bootstrap inference on Sharpe ratio differences, and Lo (2002) for Sharpe ratio sampling horizons under serial correlation. Carver (2023) supplies the ceiling that trading costs should consume at most one-third of pre-cost Sharpe ratio.

## Method

`scripts/crypto_macro_signal_mix_study.py` generates all results in this paper deterministically from `backtests/portfolios/crypto-macro-signal-mix.json` and `backtests/portfolios/crypto-signal-mix.json`, writing `results.jsonl`. The sample covers $n = 4,163$ daily calendar bars from 21 July 2015 to 12 December 2026 ($11.41$ years). Prices for `BTC-USD` and `ETH-USD` come from Coinbase Exchange, a regulated venue (#1701). Macro signal inputs come from FRED real-time vintages where available: `M2SL` (US M2 money stock), `DTWEXBGS` (nominal broad US dollar index), and `VIXCLS` (CBOE VIX). Idle cash earns FRED's three-month Treasury bill rate (`DTB3`).

The portfolio engine (`open_familyoffice/portfolios.py`) sets the combined rebalance frequency to the finest horizon among its holdings. Because `crypto-momentum-180d` acts weekly, the combined portfolio acts every ISO week, calling all four sleeves' signal functions weekly and netting target weights before costs:

$$w(a, t) = \frac{1}{4}\sum_{k=1}^{4} w_{k}(a, t), \qquad a \in \{\text{BTC-USD}, \text{ETH-USD}\},$$

with idle capital $1 - \sum_{a} w(a, t)$ invested in bills. By contrast, the recorded `members` series in the backtest JSON simulates each strategy alone at its own native horizon (weekly for `crypto-momentum-180d`, monthly for `crypto-vix-calm`, quarterly for `crypto-m2-liquidity` and `crypto-dollar-falling`), net of its own costs on the same price history. The primary benchmark is weekly-reset 1/N of `BTC-USD` and `ETH-USD`, matching the portfolio's weekly action clock.

Trading costs combine Coinbase venue fees with range-based daily spread estimates. Costs reduce pre-cost Sharpe by $11\%$, inside the one-third ceiling of Carver (2023), at $1.34\%$ daily turnover ($83.19\times$ cumulative cost multiple on initial capital over 11.4 years). Recorded daily returns in `series` are net of costs and before tax. The harness's `excess after costs and tax` check applies UK capital gains tax to realized gains (leaving open positions unrealized at sample end).

To compare the portfolio and benchmark at matched risk, we construct scaled-down benchmark portfolios holding share $c$ in weekly-reset 1/N and $1 - c$ in bills:

$$r^{\text{bench}}(t, c) = r^{\text{bill}}(t) + c\bigl(r^{\text{bench}}(t) - r^{\text{bill}}(t)\bigr),$$

where $c$ matches mean gross exposure ($0.6305$), CAPM beta ($0.6483$), or realized volatility ($0.6987$). Symmetrically, we scale the portfolio up by leverage factor $\lambda \in \{1.5861, 1.4312\}$ to match $100\%$ exposure or benchmark volatility under annual financing spreads $s \in \{0, 150, 500\}$ bp:

$$r^{\text{port}}(t, \lambda, s) = r^{\text{bill}}(t) + \lambda\bigl(r^{\text{port}}(t) - r^{\text{bill}}(t)\bigr) - (\lambda - 1)\frac{s}{365}.$$

We annualize Sharpe ratios over bills by $\sqrt{365}$. Paired inference on $\Delta\mathrm{SR}$ uses 5,000 unstudentized circular block-bootstrap draws (Politis & Romano, 1992), motivated by Ledoit and Wolf (2008), with 30-day blocks on daily returns and 6-month blocks on monthly compounded returns. StepM tests CAPM alpha against zero at 10% and 5% FWER using Newey–West standard errors (harness default: `block = 5`, `lags = 5`, `reps = 1,000`, `seed = 0`).

Two harness diagnostics qualify parametric tests. First, the portfolio's lower tail exponent is $2.19 \pm 0.15$ (more than two standard errors below $4$), so finite-fourth-moment standard errors in DSR and PSR understate sampling error. Second, the recorded DSR ($1.000$) counts only $1$ trial because portfolio specs lack a `family` field (#1554), ignoring both predecessor `crypto-signal-mix` and the ex-post selection of each member from its strategy family.

## Does the portfolio add value at the benchmark's exposure?

![Animated log10 wealth and drawdown comparison from 2015 to 2026](media/wealth.svg)

**Figure 1.** Animated growth of 1 on a log10 scale (top) and drawdown from peak in percent (bottom) for `crypto-macro-signal-mix`, weekly-reset 1/N, `crypto-dollar-falling`, and 1/N scaled to 63.05% exposure, net of costs before tax from 2015 to 2026. The vertical line marks Iyer (11 January 2022).

Before tax, `crypto-macro-signal-mix` delivers a modest point-estimate Sharpe advantage over weekly-reset 1/N, but the gap is statistically indistinguishable from zero and collapses after UK tax. Over 4,163 days, the portfolio compounds $1$ to $170.94$ ($+56.95\%$ a year, $50.83\%$ volatility, Sharpe over bills $1.097$, Sortino $1.647$, maximum drawdown $-62.73\%$). Unscaled weekly-reset 1/N compounds $1$ to $247.00$ ($+62.10\%$ a year, $72.74\%$ volatility, Sharpe $1.001$, Sortino $1.469$, maximum drawdown $-88.23\%$). Figure 1 shows that the mix avoids the deepest troughs of 2018 and 2022 relative to unscaled 1/N, yet trails both unscaled 1/N and its own `crypto-dollar-falling` sleeve ($1,427.8\times$) on terminal wealth.

| Variant | Scale | Financing (bp) | CAGR | Ann. vol | Sharpe (bills) | Sortino | Max DD | CAPM $\beta$ |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `crypto-macro-signal-mix` (net) | 1.00 | 0 | +56.95% | 50.83% | 1.097 | 1.647 | −62.73% | 0.648 |
| Weekly-reset 1/N (100%) | 1.00 | 0 | +62.10% | 72.74% | 1.001 | 1.469 | −88.23% | 1.000 |
| 1/N matched exposure | 0.63 | 0 | +45.62% | 45.86% | 1.001 | 1.469 | −71.48% | 0.630 |
| 1/N matched beta | 0.65 | 0 | +46.62% | 47.15% | 1.001 | 1.469 | −72.60% | 0.648 |
| 1/N matched volatility | 0.70 | 0 | +49.37% | 50.82% | 1.001 | 1.469 | −75.59% | 0.699 |
| Mix scaled to 100% exposure | 1.59 | 0 | +78.62% | 80.62% | 1.097 | 1.647 | −84.09% | 1.028 |
| Mix scaled to 100% exposure | 1.59 | 150 | +77.06% | 80.62% | 1.086 | 1.630 | −84.39% | 1.028 |
| Mix scaled to 100% exposure | 1.59 | 500 | +73.46% | 80.62% | 1.061 | 1.591 | −85.07% | 1.028 |
| Mix scaled to benchmark vol | 1.43 | 0 | +74.17% | 72.74% | 1.097 | 1.647 | −79.52% | 0.928 |
| Mix scaled to benchmark vol | 1.43 | 150 | +73.04% | 72.74% | 1.088 | 1.633 | −79.78% | 0.928 |
| Mix scaled to benchmark vol | 1.43 | 500 | +70.45% | 72.74% | 1.068 | 1.601 | −80.39% | 0.928 |

**Table 1.** Matched-exposure, matched-beta, and matched-volatility comparisons between `crypto-macro-signal-mix` and weekly-reset 1/N over 4,163 daily bars (2015–2026), net of costs before tax.

Table 1 and Figure 2 answer issue #2982 directly. Scaling weekly-reset 1/N down to the portfolio's $63.05\%$ mean exposure yields $+45.62\%$ CAGR and a $-71.48\%$ maximum drawdown. Matching CAPM beta ($0.648$) yields $+46.62\%$ CAGR and $-72.60\%$ drawdown. Matching realized volatility ($50.82\%$) yields $+49.37\%$ CAGR and $-75.59\%$ drawdown. Because leverage-invariant excess Sharpe over bills is $1.001$ for every scaled benchmark variant, the portfolio's pre-tax Sharpe lead is $+0.096$ ($+0.00504$ per day). Scaling the portfolio up to $100\%$ exposure ($1.59\times$) lifts volatility to $80.62\%$ and maximum drawdown to $-84.09\%$, while realistic borrowing spreads of 150 bp (broker margin) to 500 bp (crypto funding) trim the pre-tax Sharpe ratio to $1.086$ and $1.061$.

![Sharpe ratio and CAGR vs volatility at matched exposure](media/matched_risk.svg)

**Figure 2.** Annualized Sharpe ratio over bills with the 95% paired block-bootstrap interval around 1/N (left) and CAGR versus annualized volatility against the 1/N-plus-bills line (right).

Three tests show that this $+0.096$ pre-tax gap is not reliable evidence of timing skill. First, because the portfolio correlates at $\rho = 0.928$ with weekly-reset 1/N, the 30-day paired circular block bootstrap yields a 95% confidence interval of $[-0.142, +0.353]$ and one-sided $P(\Delta\mathrm{SR} \le 0) = 0.235$ (bootstrap SE $0.128$). Compounding to 138 monthly returns with 6-month blocks narrows the point estimate to $+0.021$ (95% CI $[-0.182, +0.222]$, $P(\Delta\mathrm{SR} \le 0) = 0.443$). Second, the harness's exposure-matched random-schedule null test returns $p = 1.000$ ($0.0$th percentile): the portfolio is in the market $99.83\%$ of days ($4,156$ of $4,163$) with an in-market excess return of $-4.56$ bp per day relative to the benchmark. Third, UK capital gains tax hits the actively rebalanced portfolio far harder than buy and hold, cutting the Sharpe gap by 75% from $+0.00504$ per day pre-tax to $+0.001257$ per day ($+0.024$ annualized) after tax.

## Why does the mix trail its own best members and standalone equal weights?

The portfolio's pre-registered thesis named a net Sharpe ratio at or below its best member as a formal refutation. Table 2 shows that `crypto-macro-signal-mix` fails that test decisively and reveals a second, structural flaw inside the portfolio engine.

| Series | CAGR | Ann. vol | Sharpe (bills) | Max DD | $\beta$ (1/N) | $\alpha$ (bp/day) | $\rho$ (1/N) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `crypto-macro-signal-mix` (net) | +56.95% | 50.83% | 1.097 | −62.73% | 0.648 | +2.35 | 0.928 |
| `crypto-signal-mix` (predecessor) | +18.01% | 52.63% | 0.535 | −90.77% | 0.670 | −5.66 | — |
| `ew_standalone_members` (4 sleeves) | +77.15% | 51.94% | 1.318 | −54.18% | 0.659 | +5.60 | — |
| `crypto-momentum-180d` (weekly) | +59.44% | 61.36% | 1.036 | −86.03% | 0.691 | +3.62 | 0.820 |
| `crypto-m2-liquidity` (quarterly) | +64.13% | 71.89% | 1.021 | −88.00% | 0.952 | +1.12 | 0.963 |
| `crypto-dollar-falling` (quarterly) | +89.06% | 50.65% | 1.470 | −67.53% | 0.474 | +10.95 | 0.680 |
| `crypto-vix-calm` (monthly) | +66.06% | 52.97% | 1.179 | −52.86% | 0.521 | +6.71 | 0.716 |
| Subset: drop `crypto-momentum-180d` | +80.82% | 51.25% | 1.367 | −59.96% | 0.649 | +6.26 | — |
| Subset: drop `crypto-m2-liquidity` | +77.63% | 48.18% | 1.387 | −48.63% | 0.562 | +7.09 | — |
| Subset: `dollar` + `vix` (2 sleeves) | +82.61% | 45.91% | 1.491 | −55.39% | 0.497 | +8.83 | — |

**Table 2.** Standalone member performance, predecessor comparison, and equal-weight standalone subsets over the identical 4,163-day span (2015–2026), net of costs before tax.

First, while `crypto-macro-signal-mix` clearly improves on its predecessor `crypto-signal-mix` (lifting Sharpe from $0.535$ to $1.097$ and cutting drawdown from $-90.77\%$ to $-62.73\%$), it trails two of its own four members. `crypto-dollar-falling` earns a Sharpe ratio of $1.470$ (paired $\Delta\mathrm{SR} = -0.373$ for the mix, 95% CI $[-0.845, +0.077]$, $P(\text{mix} \le \text{dollar}) = 0.949$), and `crypto-vix-calm` earns $1.179$ ($\Delta\mathrm{SR} = -0.081$, $P = 0.674$) with a shallower drawdown ($-52.86\%$ against $-62.73\%$). Meanwhile, `crypto-m2-liquidity` correlates at $0.963$ with weekly-reset 1/N because trailing 12-month US M2 growth stayed positive throughout the 2018 and 2022 bear markets, and `crypto-momentum-180d` is already rejected in the registry after 11 trials in its family (DSR $0.911$). Pairwise daily correlations among the four sleeves range from $0.570$ (`dollar` vs `vix`) to $0.801$ (`momentum-180d` vs `m2-liquidity`), leaving modest diversification benefit.

Second, Figure 3 (left) exposes a large **cadence-and-rebalancing drag**. Taking the naive equal-weight daily average of the four recorded standalone member series (`ew_standalone_members`, where each sleeve acts at its own native weekly, monthly, or quarterly cadence) yields $+77.15\%$ CAGR, $1.318$ Sharpe, and $-54.18\%$ maximum drawdown. That standalone average beats the actual combined portfolio ($+56.95\%$ CAGR, $1.097$ Sharpe) by $3.48$ bp per day ($0.221$ Sharpe points). Inspecting `open_familyoffice/portfolios.py` explains why: the portfolio engine sets its action clock to the finest member horizon (weekly, imposed by the rejected `crypto-momentum-180d` sleeve) and calls every member's signal policy every week, while rebalancing the combined book each Monday close. Across 595 post-rebalance Tuesdays, the combined portfolio trails `ew_standalone_members` by $-11.16$ bp on average ($68.4\%$ negative, Appendix Table 7). Daily return dispersion between the two series is $60$ to $85$ bp because the three slower macro gates flip on weekly dates instead of monthly or quarterly dates. Dropping either `crypto-momentum-180d` or `crypto-m2-liquidity` from the standalone mix lifts Sharpe to $1.367$ and $1.387$. Holding only the two promoted macro sleeves (`dollar` + `vix`) reaches $1.491$ Sharpe with a $-55.39\%$ drawdown.

![Member subset Sharpes and StepM leave-one-year-out stability](media/members_and_stepm.svg)

**Figure 3.** Left: annualized Sharpe ratio of standalone member subsets versus the combined weekly mix. Right: StepM CAPM-alpha $t$-statistics when omitting individual calendar years or splitting at Iyer (11 January 2022).

## How stable are StepM, the deflated Sharpe ratio, and crisis protection?

Full-sample CAPM alpha over weekly-reset 1/N is $+2.35$ bp per day ($+8.57\%$ a year, $\beta = 0.648$, Newey–West $t = 1.512$ at 5 lags). Against US equity factors (`FF5 + momentum`, 2,838 trading days), the portfolio carries an equity market loading of $0.486 \pm 0.079$, a negative profitability loading (`RMW` $-0.438 \pm 0.110$), and low explanatory power ($R^2 = 0.051$).

| Perturbation | Sample / setting | $\alpha$ (bp/day) | $t$-stat | StepM $p$ | Pass 10% | Pass 5% |
| --- | --- | --- | --- | --- | --- | --- |
| Harness baseline | `block=5`, `lags=5`, 1,000 reps | +2.35 | 1.512 | 0.0569 | Yes (50/50 seeds) | No (2/50) |
| High-precision baseline | `block=5`, `lags=5`, 10,000 reps | +2.35 | 1.512 | 0.0644 | Yes (50/50 seeds) | No (0/50) |
| Monthly-horizon block | `block=30`, `lags=15`, 5,000 reps | +2.35 | 1.424 | 0.0944 | Yes | No |
| Quarterly-horizon block | `block=60`, `lags=30`, 5,000 reps | +2.35 | 1.308 | 0.0984 | Yes | No |
| Drop 2016 | 3,797 days | +2.01 | 1.210 | 0.1124 | No | No |
| Drop 2017 | 3,798 days | +0.95 | 0.641 | 0.2619 | No | No |
| Drop 2018 | 3,798 days | +1.49 | 0.965 | 0.1734 | No | No |
| Drop 2022 | 3,798 days | +1.54 | 0.995 | 0.1669 | No | No |
| Pre-Iyer: 2015–2022 | 2,366 days | +1.73 | 0.765 | 0.2334 | No | No |
| Post-Iyer: 2022–2026 | 1,797 days | +1.21 | 0.759 | 0.2394 | No | No |
| Pre-2020: 2015–2019 | 1,625 days | +3.40 | 1.184 | 0.1179 | No | No |
| Post-2020: 2020–2026 | 2,538 days | +1.53 | 0.881 | 0.1909 | No | No |

**Table 3.** Romano–Wolf StepM stability across replicate counts, seeds, block/lag lengths, leave-one-year-out exclusions, and regime splits.

Unlike `crypto-nasdaq-trend-two-votes`, the StepM rejection at 10% FWER holds across all 50 seeds (at both 1,000 and 10,000 replicates) and survives wider blocks up to `block = 60, lags = 30` ($t = 1.308$, $p = 0.0984$). However, it never clears the standard 5% threshold ($0/50$ seeds at 10,000 replicates, critical $t = 1.627$) and is fragile to time concentration (Figure 3, right, and Table 3). Omitting any single one of 2016 ($p = 0.112$), 2017 ($p = 0.262$), 2018 ($p = 0.173$), or 2022 ($p = 0.167$) eliminates the 10% rejection. Splitting the sample at Iyer's publication date (11 January 2022) or at 1 January 2020 causes StepM to fail on both halves. Pre-Iyer, the mix's Sharpe ratio ($1.507$) essentially matches 1/N ($1.496$, $\Delta\mathrm{SR} = +0.011$). Post-Iyer, the mix earns $+6.88\%$ a year (Sharpe $0.242$) against $-5.80\%$ for 1/N (Sharpe $0.115$, $\Delta\mathrm{SR} = +0.127$), driven primarily by avoiding part of the 2022 bear market.

| DSR scenario | Trials $N$ | Trial daily $\sigma(\mathrm{SR})$ | Null $\mathbb{E}[\max \mathrm{SR}]$ (ann.) | DSR | Passes 0.95? |
| --- | --- | --- | --- | --- | --- |
| Recorded backtest | 1 | 0.0000 | 0.000 | 1.000 | Yes |
| Portfolio family (`signal-mix` + `macro-mix`) | 2 | 0.0208 | 0.207 | 0.999 | Yes |
| Member search (low dispersion) | 13 | 0.0100 | 0.325 | 0.995 | Yes |
| Member search (medium dispersion) | 13 | 0.0150 | 0.488 | 0.980 | Yes |
| Member search (high dispersion) | 13 | 0.0200 | 0.651 | 0.934 | No |
| Broad crypto search | 50 | 0.0150 | 0.652 | 0.933 | No |

**Table 4.** Deflated Sharpe Ratio sensitivity to the omitted trial count and cross-trial Sharpe dispersion, using sample excess skewness ($+0.138$) and excess kurtosis ($9.931$).

Table 4 evaluates the missing trial count. Counting only the two-trial portfolio family (`crypto-signal-mix` and `crypto-macro-signal-mix`, daily trial $\sigma = 0.0208$) leaves DSR at $0.999$. Yet the four sleeves were chosen with their in-sample results known—each was the highest-Sharpe unit of its signal type in the registry, including `crypto-momentum-180d` from an 11-trial family (with 18 trials across the four member families). At 13 trials with $\sigma = 0.020$ per day (matching the observed portfolio-family dispersion), or 50 crypto trials at $\sigma = 0.015$, DSR drops to $0.934$ and $0.933$, below the $0.95$ threshold. Because the lower tail exponent is $2.19 \pm 0.15 < 4$, even those deflated probabilities remain optimistic.

Across the four major crypto drawdowns, the portfolio cuts losses relative to unscaled 1/N, though losses remain severe. Cumulative returns over the four benchmark peak-to-trough windows are $-54.1\%$ vs $-85.6\%$ in the 2018 winter and $-33.8\%$ vs $-54.7\%$ in the 2020 COVID crash. They are $-47.1\%$ vs $-76.4\%$ in the 2022 bear market and $-44.6\%$ vs $-64.8\%$ in the 2025–2026 drawdown. In 2020 COVID, only `crypto-vix-calm` ($+0.1\%$) protected capital while the other three sleeves fell $55\%$ to $58\%$. In 2022, `crypto-dollar-falling` ($+1.6\%$) carried the defense while `crypto-m2-liquidity` fell $-76.2\%$. In 2025–2026, `crypto-dollar-falling` fell $-61.7\%$ while `crypto-momentum-180d` limited losses to $-34.0\%$. No single sleeve defends every regime, which explains why the mix smooths crisis drawdowns even when it fails to beat its best standalone sleeves.

## What must paper trading show, and for how long?

| Test objective | Target annual Sharpe | Correlation $\rho$ | Years for 80% power (5% one-sided) |
| --- | --- | --- | --- |
| Beat three-month Treasury bills (IID) | 1.097 | — | 8.23 |
| Beat three-month Treasury bills (AC1-adjusted) | 1.097 | — | 7.46 |
| Beat weekly-reset 1/N pre-tax (paired) | 0.096 | 0.928 | 201.81 |
| Beat weekly-reset 1/N after UK tax (paired) | 0.024 | 0.928 | 3,238.44 |

**Table 5.** Lo (2002) paper-trading horizons required to reject a zero Sharpe ratio or zero Sharpe gap at 5% one-sided significance and 80% power.

Table 5 applies Lo (2002) at 5% one-sided significance and 80% power. Detecting a positive excess Sharpe ratio over bills requires $8.23$ years under IID returns, or $7.46$ years adjusting for the series' $-0.047$ lag-1 autocorrelation. Detecting whether the portfolio beats weekly-reset 1/N—even exploiting the $\rho = 0.928$ paired correlation—requires $201.8$ years before tax ($\Delta\mathrm{SR} = +0.096$) and $3,238.4$ years after UK capital gains tax ($\Delta\mathrm{SR} = +0.024$). Paper trading therefore cannot test the portfolio's protocol 11 edge over buy and hold on any human timescale.

If an operator runs paper trading as an operational check, it should monitor three falsifiable failure conditions over 12 to 24 months. First, realized weekly slippage and Coinbase fees should not exceed the backtest's range-spread estimate or push cost drag above one-third of pre-cost Sharpe. Second, cumulative net return should not trail 63%-exposure 1/N by more than one annualized tracking-error standard deviation without cutting drawdown during a $\ge 30\%$ crypto selloff. Third, the mix should not keep trailing standalone `crypto-dollar-falling` and `crypto-vix-calm` once live weekly rebalancing costs appear.

## Discussion

Protocol version 11 fixed a genuine defect in the old mean-excess check, which penalized low-exposure rules simply for holding bills. Yet `crypto-macro-signal-mix` illustrates the opposite failure mode. A portfolio can clear protocol 11's positive Sharpe-gap bar by $+0.001257$ per day after tax while adding no statistically distinguishable value over scaled-down buy and hold ($P = 0.235$ daily, $0.443$ monthly, exposure-null $p = 1.000$). It can also pass while contradicting its own pre-registered thesis.

Our decomposition points to two concrete engineering lessons for portfolio construction in this repository. First, mixing sleeves with heterogeneous rebalance horizons inside `open_familyoffice/portfolios.py` forces slow quarterly and monthly macro rules onto the fastest member's weekly clock, costing $3.48$ bp per day ($0.221$ Sharpe) relative to holding the four standalone sleeves at their native cadences. Decoupling each sleeve's signal-evaluation clock from the portfolio's finest horizon—or dropping the rejected weekly momentum sleeve—would recover most of that drag. Second, combining four long-only gates on the same two volatile coins produces high member correlation ($0.57$ to $0.80$) and heavy tax realization on weekly rebalances, erasing three-quarters of the pre-tax Sharpe lead under UK rules.

## Limitations

- **In-sample member selection and unrecorded family trials.** All four sleeves were chosen after observing their full-sample backtests, and portfolio specs cannot yet record a `family` field (#1554), so the backtest's DSR overstates significance.
- **Two surviving coins and range-based spreads.** The universe holds only `BTC-USD` and `ETH-USD`, which survived a decade of exchange failures, and spread costs rely on daily high-low range proxies rather than quoted order-book depth (#1175).
- **Heavy tails.** With a lower tail exponent of $2.19 \pm 0.15$, fourth-moment asymptotic approximations in DSR and in Lo (2002) understate tail uncertainty.
- **No independent after-tax daily return series.** The recorded JSON stores pre-tax net daily returns in `series` and reports the UK after-tax Sharpe gap ($+0.001257$ per day) and mean excess ($-0.000592$ per day) as summary scalars from the verdict check.
- **Macro regime non-stationarity.** The sample covers only two US tightening cycles (2018 and 2022) and one M2 contraction (2023–2024). Its crisis defense depends heavily on whether future crypto drawdowns coincide with dollar strength or equity volatility spikes.

## Conclusion

`crypto-macro-signal-mix` does not add reliable value at the same exposure as its weekly-reset 1/N benchmark. Before tax, its $+0.096$ Sharpe advantage over 1/N sits inside sampling noise ($95\%$ CI $[-0.142, +0.353]$, $P = 0.235$). On monthly returns the gap narrows to $+0.021$ ($P = 0.443$), the exposure-matched null test gives $p = 1.000$, and UK capital gains tax shrinks the lead by 75% to $+0.024$ a year. The portfolio also fails its own pre-registered thesis by trailing `crypto-dollar-falling` ($1.470$) and `crypto-vix-calm` ($1.179$). It loses $0.221$ Sharpe to weekly cadence drag from its rejected momentum sleeve, relies on four single calendar years for its 10% StepM pass, and would require 202 to 3,238 years of paper trading to detect its edge over 1/N. The recorded "paper trade" verdict is a protocol-11 artifact rather than actionable evidence for deployment.

## References

- Avdjiev, S., Du, W., Koch, C., & Shin, H. S. (2019). *The dollar, bank leverage, and deviations from covered interest parity*. American Economic Review: Insights, 1(2), 193–208. [doi.org/10.1257/aeri.20180322](https://doi.org/10.1257/aeri.20180322).
- Bailey, D. H., & López de Prado, M. (2014). *The deflated Sharpe ratio: Correcting for selection bias, backtest overfitting, and non-normality*. Journal of Portfolio Management, 40(5), 94–107. [doi.org/10.3905/jpm.2014.40.5.094](https://doi.org/10.3905/jpm.2014.40.5.094).
- Carver, R. (2023). *Advanced futures trading strategies: 30 fully tested strategies for multiple trading styles and time frames*. Harriman House. [harriman-house.com](https://harriman-house.com/advancedfuturestradingstrategies).
- DeMiguel, V., Garlappi, L., & Uppal, R. (2009). *Optimal versus naive diversification: How inefficient is the 1/N portfolio strategy?*. Review of Financial Studies, 22(5), 1915–1953. [doi.org/10.1093/rfs/hhm075](https://doi.org/10.1093/rfs/hhm075).
- Iyer, T. (2022). *Cryptic connections: Spillovers between crypto and equity markets*. IMF Global Financial Stability Note 2022/001. [doi.org/10.5089/9781616358068.065](https://doi.org/10.5089/9781616358068.065).
- Ledoit, O., & Wolf, M. (2008). *Robust performance hypothesis testing with the Sharpe ratio*. Journal of Empirical Finance, 15(5), 850–859. [doi.org/10.1016/j.jempfin.2008.03.002](https://doi.org/10.1016/j.jempfin.2008.03.002).
- Liu, Y., & Tsyvinski, A. (2021). *Risks and returns of cryptocurrency*. Review of Financial Studies, 34(6), 2689–2727. [doi.org/10.1093/rfs/hhaa113](https://doi.org/10.1093/rfs/hhaa113).
- Liu, Y., Tsyvinski, A., & Wu, X. (2022). *Common risk factors in cryptocurrency*. Journal of Finance, 77(2), 1133–1177. [doi.org/10.1111/jofi.13119](https://doi.org/10.1111/jofi.13119).
- Lo, A. W. (2002). *The statistics of Sharpe ratios*. Financial Analysts Journal, 58(4), 36–52. [doi.org/10.2469/faj.v58.n4.2453](https://doi.org/10.2469/faj.v58.n4.2453).
- Moskowitz, T. J., Ooi, Y. H., & Pedersen, L. H. (2012). *Time series momentum*. Journal of Financial Economics, 104(2), 228–250. [doi.org/10.1016/j.jfineco.2011.11.003](https://doi.org/10.1016/j.jfineco.2011.11.003).
- Newey, W. K., & West, K. D. (1987). *A simple, positive semi-definite, heteroskedasticity and autocorrelation consistent covariance matrix*. Econometrica, 55(3), 703–708. [doi.org/10.2307/1913610](https://doi.org/10.2307/1913610).
- Politis, D. N., & Romano, J. P. (1992). *A circular block-resampling procedure for stationary data*. In R. LePage & L. Billard (Eds.), Exploring the Limits of Bootstrap (pp. 263–270). Wiley. [stat.purdue.edu](https://www.stat.purdue.edu/research/technical-reports/1991).
- Romano, J. P., & Wolf, M. (2005). *Stepwise multiple testing as formalized data snooping*. Econometrica, 73(4), 1237–1282. [doi.org/10.1111/j.1468-0262.2005.00615.x](https://doi.org/10.1111/j.1468-0262.2005.00615.x).

## Appendices

### Appendix A: Reproduction commands

All tables and figures reproduce deterministically from the recorded backtest files using fixed seeds (`seed = 0` for StepM baseline and grid, `0..49` for the 50-seed sweep, `42` and `43` for daily and monthly paired bootstraps, and `100..103` for member comparisons):

```bash
uv run python scripts/crypto_macro_signal_mix_study.py
uv run python scripts/paper_figures.py
```

Gemini (Antigravity agent) proposed, analyzed, and drafted this paper, and an independent research subagent audited its numerical accuracy and citation coverage.

### Appendix B: Annual returns by calendar year

| Year | Days | Mix (net) | Weekly 1/N | EW(4) standalone | `momentum-180d` | `m2-liquidity` | `dollar-falling` | `vix-calm` |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2015 | 164 | +9.2% | +53.5% | +18.2% | +0.0% | +78.5% | +0.0% | +2.1% |
| 2016 | 366 | +52.4% | +32.6% | +88.4% | +149.0% | +77.5% | +71.9% | +47.4% |
| 2017 | 365 | +2,266.8% | +4,148.2% | +3,325.5% | +3,171.8% | +5,364.3% | +1,384.6% | +4,469.9% |
| 2018 | 365 | −44.9% | −77.5% | −34.8% | −38.9% | −77.1% | +1.5% | −10.5% |
| 2019 | 365 | −6.0% | +39.7% | +35.5% | −30.5% | +40.2% | +124.4% | +24.9% |
| 2020 | 366 | +235.6% | +387.4% | +191.5% | +83.5% | +390.8% | +203.2% | +87.9% |
| 2021 | 365 | +98.9% | +187.3% | +164.1% | +133.7% | +197.5% | +235.1% | +67.5% |
| 2022 | 365 | −34.2% | −65.7% | −31.0% | −19.2% | −65.5% | +2.0% | −36.1% |
| 2023 | 365 | +66.8% | +120.7% | +70.1% | +62.4% | +65.8% | +51.0% | +95.5% |
| 2024 | 366 | +48.4% | +80.0% | +51.2% | +46.9% | +23.2% | +115.5% | +18.7% |
| 2025 | 365 | +12.9% | −7.7% | +19.5% | −26.1% | −4.1% | +91.9% | +33.8% |
| 2026 | 346 | −31.7% | −48.4% | −38.2% | −3.4% | −48.0% | −62.1% | −32.3% |

**Table 6.** Calendar-year compounded returns for `crypto-macro-signal-mix`, weekly-reset 1/N, the standalone equal-weight average, and each member sleeve (2015–2026, net of costs before tax).

### Appendix C: Day-of-week cadence drag

| Day of week | Days | Mean diff (bp) | Std diff (bp) | Share negative |
| --- | --- | --- | --- | --- |
| Monday | 594 | −0.36 | 73.78 | 48.0% |
| Tuesday | 595 | −11.16 | 70.47 | 68.4% |
| Wednesday | 595 | −6.48 | 73.59 | 53.1% |
| Thursday | 595 | +2.21 | 85.35 | 51.1% |
| Friday | 595 | −4.47 | 83.81 | 51.9% |
| Saturday | 595 | −1.37 | 60.22 | 46.2% |
| Sunday | 594 | −2.70 | 68.49 | 50.8% |

**Table 7.** Daily return difference `crypto-macro-signal-mix` minus `ew_standalone_members` by day of week (2015–2026). Negative Tuesday concentration reflects weekly Monday-close rebalancing costs and weekly re-evaluation of slower macro gates.
