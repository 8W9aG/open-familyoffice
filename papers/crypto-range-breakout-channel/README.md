# A Smoothed Donchian Channel on Bitcoin and Ether: Real Timing That Daily Drift Rebalancing and UK Tax Nearly Erase

A trend filter that holds a volatile asset half the time can beat buy and hold through lower turnover, better timing, or both. We test `crypto-range-breakout-channel`, a daily rule on bitcoin and ether. Each day it holds a coin at 50% of capital while the 15-day mean of its normalized 60-day Donchian channel position exceeds zero, and three-month Treasury bills otherwise. From October 2015 to December 2026 on Coinbase Exchange, net of fees and range-estimated spreads, the rule grew 1 to 150.3 (56.4% a year). Its Sharpe ratio over bills was 1.09 with a 60.6% maximum drawdown, against buy and hold's 0.98 and 90.5%. Under protocol version 11, which compares after-tax Sharpe ratios over bills rather than mean excess returns, the strategy holds the verdict "paper trade". We replicate the recorded run across all 4,089 days and ask whether the rule adds value at its 51.8% mean exposure. The timing signal is real: only 1.2% of 1,000 spell-preserving random gates (1.4% gross) and 2.0% of 100 circular time-shifts match its Sharpe ratio, while the inverted rule loses 11.7% a year (Sharpe −0.08). Yet against passive alternatives at matched exposure, the registered rule's net edge is fragile. Its pre-tax Sharpe lead over buy and hold (+0.11, 95% interval −0.33 to +0.56) reverses without 2018 (−0.02), and UK capital gains tax shrinks the after-tax lead to +0.012 a year (+0.000633 a day). Against a passive book that holds the same 51.8% exposure in bitcoin and ether reset once a quarter with no signal, the rule trails on Sharpe ratio (1.09 vs 1.14 pre-tax, 0.99 vs 1.03 after UK tax). Its drawdown matches that passive book closely (60.6% vs 61.3%). Daily drift rebalancing drives 28% of the rule's turnover. Removing it lifts net Sharpe to 1.18 (1.08 after tax) and doubles ending wealth to 295.3. After Carver's April 2023 publication date, the rule earned 5.9% a year (Sharpe 0.21) against buy and hold's −1.8% (0.15) and the quarterly passive control's 9.3% (0.29). Confirming the rule's net Sharpe lead over buy and hold in a paper trade would take over five centuries pre-tax and over 42,000 years after UK tax.

**Status:** Published 2026-12-15. Changes since are in the addenda at the end.

## Introduction

Trend-following rules give up upside during sharp rebounds in exchange for stepping aside during long bear markets. In cryptocurrencies, where annual volatility exceeds 65% and peak-to-trough losses reach 80% to 90%, that trade-off looks attractive before costs. Yet daily trading on retail spot venues pays steep fees and wide spreads, and active exits trigger capital gains tax that a passive holder defers. A breakout rule that wins gross can lose its edge once turnover, daily rebalancing drift, and tax take their share.

This paper evaluates [`crypto-range-breakout-channel`](https://open-familyoffice.com/strategies/crypto-range-breakout-channel.html) ([`strategies/crypto-range-breakout-channel.html`](https://open-familyoffice.com/strategies/crypto-range-breakout-channel.html)), the second trial in the `crypto-range-breakout` family. The parent strategy, `crypto-range-breakout`, held bitcoin and ether in uncapped equal shares whenever the highest close of the last 60 days fell in the last 10 days (`channel: 60`, `hold: 10`), so for up to 10 days after a close above the prior 50-day high. That parent generated 4.87% daily turnover, lost 36% of its gross Sharpe ratio to Coinbase fees and range-estimated spreads, and stayed at the verdict "candidate". The revision replaced the 10-day timer with a smoothed Donchian channel over the same 60-day lookback (`channel: 60`, `smooth: 15`), drawn from the strategy specification's reference to Carver's (2023) breakout framework. It also capped each coin at 50% of capital so one coin's entry or exit never forces trades in the other. Under protocol version 11, which changed the excess test from mean excess return to the after-tax Sharpe ratio gap over bills, the revision moved from "candidate" to "paper trade". By the project's rule, every unit with that verdict requires a standalone paper before live deployment.

Because the rule holds an average gross exposure of only 51.8%, comparing it directly with unscaled buy and hold mixes timing skill with holding nearly half the book in Treasury bills. Moreover, its after-tax Sharpe ratio beats buy and hold by only 0.000633 a day, while its mean excess return is −0.000624 a day. This paper asks whether the smoothed Donchian channel adds reliable value at the same exposure, why it improved on its parent, and whether its advantage survives costs, UK tax, and post-publication data.

Our contributions are these:

- An exact replication of `backtests/crypto-range-breakout-channel.json` across all 4,089 days (matching within the $10^{-6}$ tolerance) and of the UK after-tax Sharpe ratio gap (+0.000633 a day).
- Matched-exposure and matched-volatility comparisons against quarterly-rebalanced, daily-rebalanced, and frictionless blended passive controls, showing that a quarterly 52% passive book earns a higher Sharpe ratio (1.14) than the registered rule (1.09).
- Spell-preserving random-gate tests (1,000 draws) and synchronous circular time-shifts (100 shifts) through the full costed harness, showing that the breakout signal beats random timing both net and gross.
- A step-by-step cost and turnover decomposition from `crypto-range-breakout` through the uncapped channel and registered rule to a no-drift variant that doubles ending wealth to 295.3.
- Out-of-sample tests after Carver's (2023) publication date (1,334 days), regime and calendar-year sensitivity, diagnostic parameter and fee grids, factor regressions, and paper-trading length bounds.

This paper bears on research question 13 in [`docs/research-questions.md`](../../docs/research-questions.md), which asks what the strategies with the verdict "paper trade" found.

## Related work

Trend-following across asset classes has an extensive empirical record. Moskowitz et al. (2012, [review](../../docs/literature/time-series-momentum.md)) document time-series momentum across 58 futures contracts from 1985 to 2009. They report a diversified gross Sharpe ratio above 1 and strong returns during extreme market moves. Hurst et al. (2017, [review](../../docs/literature/century-of-trend-following.md)) extend that evidence back to 1880 across 67 markets. They find positive net returns in every decade (full-sample Sharpe ratio 0.76 after costs and fees) and positive returns in 8 of the 10 largest 60/40 drawdowns. However, Huang et al. (2020, [review](../../docs/literature/time-series-momentum-is-it-there.md)) challenge the asset-by-asset predictability of time-series momentum. They show that much of the pooled significance reflects differences in unconditional mean returns rather than dynamic timing. That critique motivates testing any long-only trend filter against an exposure-matched passive control and against spell-preserving random gates.

The cost ceiling and parameter-pooling discipline come from Carver (2023, [review](../../docs/literature/advanced-futures-trading-strategies.md)) and Carver (2015, [review](../../docs/literature/systematic-trading-carver.md)). Carver (2023) evaluates 30 systematic futures rules on roughly 100 instruments, sets a trading-speed limit of one-third of pre-cost Sharpe ratio, pools scalars across instruments, uses preset parameters and position buffering to curb costs and overfitting. Carver's (2015) open blog framework likewise measures costs in Sharpe ratio units and warns against fitting weights to noisy sample means. The specific midpoint-centred Donchian formula, the $N/4$ smoothing preset, and the 18 April 2023 publication split come from the strategy's own registry specification (`registry/strategies/crypto-range-breakout-channel.md`), which cites Carver's unreviewed pysystemtrade breakout note alongside Carver (2023). Our test differs from Carver (2023) in three ways. It trades two unlevered spot cryptocurrencies rather than 100 diversified futures. It uses a binary on/off rule rather than a continuous volatility-scaled forecast. It also pays retail Coinbase taker fees plus spreads from the close-high-low estimator of Abdi and Ranaldo (2017, [review](../../docs/literature/abdi-ranaldo-chl-spread.md)), which those authors tested only on US equities. The parent strategy took its original fixed-hold breakout form from Brock, Lakonishok, and LeBaron's trading range breakout study. Because the repository lacks a review of that article's full text (issue #1269), we do not cite its empirical numbers here.

Transaction-cost and tax studies directly frame our two main findings. Gârleanu and Pedersen (2013, [review](../../docs/literature/dynamic-trading-transaction-costs.md), working paper version) show that optimal dynamic trading depends on cost structure: under linear costs such as spreads and proportional fees, the optimal policy holds a no-trade band rather than rebalancing small daily drifts. Novy-Marx and Velikov (2016, [review](../../docs/literature/trading-costs-anomalies.md)) demonstrate across 23 equity anomalies that strategies turning over more than half the portfolio a month rarely survive trading costs, whereas a simple buy/hold band cuts turnover by 41% and costs by 42%. On taxes, Chaudhuri et al. (2020, [review](../../docs/literature/tax-loss-harvesting.md)) show how after-tax alpha depends critically on whether unrealised gains face liquidation tax at sample end or remain deferred, directly explaining why active realisations penalise our rule relative to buy and hold under UK tax.

Cryptocurrency empirical work highlights both momentum and data pitfalls. Liu et al. (2022, [review](../../docs/literature/crypto-risk-factors.md), working paper version) find that three crypto-native factors (market, size, and momentum) price the weekly cross-section of coin returns. Ammann et al. (2022, [review](../../docs/literature/crypto-survivorship-bias.md)) show that roughly one-third of coins traded between 2014 and 2021 exited the market, so selecting bitcoin and ether in 2026 introduces survivorship selection. On venue integrity, Cong et al. (2023, [review](../../docs/literature/crypto-wash-trading.md)) find no evidence of wash trading on regulated exchanges such as Coinbase in 2019, which motivates restricting this test to Coinbase Exchange closes.

Evaluating technical rules also demands guards against data snooping and post-publication decay. Aronson (2006, [review](../../docs/literature/evidence-based-technical-analysis.md)) tests 6,402 technical rules on the S&P 500 and finds that none survive multiple-testing adjustment for data-mining bias. DeMiguel et al. (2009, [review](../../docs/literature/optimal-versus-naive-diversification.md)) show that naive 1/N diversification is hard to beat out of sample, explaining why the harness benchmarks multi-asset rules against equal-weighted buy and hold and 1/N. McLean and Pontiff (2016, [review](../../docs/literature/post-publication-decay.md)), whose split design underlies this repository's `after the source` test, find that 97 published stock predictors earn 26% less out of sample and 58% less after publication. Falck et al. (2022, [review](../../docs/literature/strategy-decay.md), preprint version) similarly find that published equity anomalies lose roughly half their Sharpe ratio after publication, and Harvey and Liu (2015, [review](../../docs/literature/backtesting-haircut-sharpe.md)) derive Sharpe ratio haircuts as the number of tried rules grows.

This repository's evaluation combines five econometric tools. It uses the deflated Sharpe ratio of Bailey and López de Prado (2014, [review](../../docs/literature/deflated-sharpe-ratio.md)) and the stepwise multiple-testing test (StepM) of Romano and Wolf (2005, [review](../../docs/literature/stepwise-multiple-testing.md)) with Newey and West (1987, [review](../../docs/literature/newey-west-hac.md)) standard errors. It adds Lo's (2002, [review](../../docs/literature/statistics-of-sharpe-ratios.md)) Sharpe ratio standard error and paired circular-block bootstrap tests following Politis and Romano (1992, [review](../../docs/literature/circular-block-bootstrap.md)) and Ledoit and Wolf (2008, [review](../../docs/literature/sharpe-ratio-difference-test.md)). This paper also builds on five earlier studies in this repository. It applies the exposure-matched controls of [`crypto-dollar-rising-half`](../crypto-dollar-rising-half/README.md), the rebalancing lessons of [`crypto-mayer-multiple`](../crypto-mayer-multiple/README.md), and the parent-comparison rule of [`crypto-vol-managed-trend`](../crypto-vol-managed-trend/README.md). It follows [`regime-gates-random`](../regime-gates-random/README.md) by preserving exposure and spell lengths in random timing nulls, and uses [`paper-trading-length`](../paper-trading-length/README.md) for forward test horizons.

## Method

**Terms and estimators.** For each daily period $t$, the *excess return* is $e_t = r_t - r_{f,t}$, where $r_t$ is the strategy's net return and $r_{f,t}$ is the daily three-month Treasury bill return from FRED's `DTB3` series. Because cryptocurrencies trade every calendar day, the annualised *Sharpe ratio over bills* is

$$
S = \frac{\bar{e}}{s_e}\sqrt{365},
$$

where $\bar{e}$ and $s_e$ are the sample mean and standard deviation of $e_t$. Its standalone standard error follows Lo (2002), scaling the daily IID-normal error by $\sqrt{365}$: $\mathrm{SE}(S) = \sqrt{365}\,\sqrt{(1 + s_d^2/2)/n} = \sqrt{(1 + S^2 / 730)/T}$, where $s_d = \bar{e}/s_e$ is the daily Sharpe ratio and $T = n/365$ years. That formula yields 0.30 across every run in Table 1, and it can understate uncertainty under serial correlation or fat tails. The *Sortino ratio* divides $\bar{e}$ by the root-mean-square downside deviation below $r_{f,t}$, annualised by $\sqrt{365}$. *Maximum drawdown* is the largest percentage drop in cumulative wealth from any prior peak. *CVaR* (conditional value at risk) is the mean of the worst 5% of daily returns. *Capital efficiency* is the ratio of mean net profit to mean locked capital, which equals gross exposure in an unlevered spot book. *Turnover* is the daily mean of $\sum_i |w_{i,t}^{\text{target}} - w_{i,t}^{\text{drifted}}|$, and *mean gross exposure* is the daily mean of $\sum_i |w_{i,t}|$.

**Protocol version 11 and statistical tests.** The harness assigns one of three verdicts: *rejected*, *candidate*, or *paper trade*. A *paper trade* runs forward on unseen live data with no money at risk. Promotion requires four gates. First, the harness plants a *look-ahead bias* oracle that reads future prices and aborts if the test fails to catch it. Second, the *deflated Sharpe ratio* (DSR) must reach at least 0.95. DSR is the probability that the true Sharpe ratio exceeds the expected maximum over the family's trials, adjusted for skewness and kurtosis (Bailey & López de Prado, 2014). Third, *StepM* must reject zero alpha at a 10% family-wise error rate (Romano & Wolf, 2005). Fourth, the strategy must pass the *excess after costs and tax* test. Under protocol version 11 (#2948), that test compares the strategy's per-period Sharpe ratio over bills after costs and tax against the benchmark's. It replaced the earlier mean-excess test so holding idle cash does not penalise an unlevered rule. *Data snooping* means choosing a rule after testing many variants on the same history, which DSR accounts for across registered family trials. *Survivorship bias* occurs when assets enter a study after surviving to its end. *In-sample* data precede the source's publication date (`2023-04-18`), and *out-of-sample* data follow it.

**Market, data, and rule.** The strategy trades `BTC-USD` and `ETH-USD` on regulated Coinbase Exchange daily closes from 3 October 2015 to 12 December 2026 ($n = 4,089$ daily periods, 11.20 years). Ether closes start on Coinbase in May 2016, so the strategy trades bitcoin alone until ether completes its 74-bar warm-up. At each decision bar $t$, the harness feed reveals only closes strictly before $t$ (up to $t - 1$), executing at bar $t$'s close and holding to $t + 1$. For each coin with trailing 60-day low $L_{60,t} = \min_{0 \le j < 60} P_{t-1-j}$ and high $H_{60,t} = \max_{0 \le j < 60} P_{t-1-j}$, the normalised channel position is

$$
b_t = \frac{(P_{t-1} - L_{60,t}) - (H_{60,t} - P_{t-1})}{H_{60,t} - L_{60,t}} \in [-1, +1].
$$

The rule holds a coin at target weight 0.50 when its 15-day simple moving average $\bar{b}_t = \frac{1}{15}\sum_{k=0}^{14} b_{t-k}$ exceeds zero, and holds three-month Treasury bills (`DTB3`) otherwise. Total risky weight is therefore 1.00 when both coins qualify, 0.50 when one qualifies, and 0.00 when neither qualifies. The strategy's author fixed `channel: 60`, `smooth: 15`, and `cap: 0.5` before testing from the parent's 60-day channel and the specification's $N/4$ smoothing preset, with no tuning sweep.

**Costs, tax, and family trials.** Every fill pays Coinbase Advanced US Intro fees (0.90% taker) plus half of the monthly-lagged daily close-high-low spread estimator of Abdi and Ranaldo (2017). The harness also caps each fill at a share of bar volume. Daily return series in `backtests/crypto-range-breakout-channel.json` are net of costs and before tax. For the protocol 11 excess test, the harness applies UK individual tax rules: capital gains tax on realised exits and income tax on bill interest, with open positions unsold at sample end. The family `crypto-range-breakout` holds two trials: the parent `crypto-range-breakout` (trial 1, verdict "candidate", DSR 0.999) and `crypto-range-breakout-channel` (trial 2, verdict "paper trade", DSR 1.000).

**Replication, controls, and statistical tests.** The script `scripts/range_breakout_channel_study.py` loads Coinbase Exchange closes from the shared local store at the recorded run timestamp (`2026-12-13T15:17:29.812694+00:00`). It runs every comparison through the harness's own simulator, cost model, and UK tax engine. Our replicated daily net returns match the recorded backtest within $10^{-6}$ on all 4,089 days, and our pure signal implementation matches the grammar's target weights on every bar. The script writes no study run to the trial ledger. Beside the registered rule (`rule`), we simulate:

- *52% quarterly control* (`control-qtr`): holds `BTC-USD` and `ETH-USD` in equal shares summing to the rule's mean gross exposure (51.84%), reset once each calendar quarter and when ether lists, with the rest in bills (actual mean exposure 54.1% from intra-quarter drift).
- *52% daily control* (`control-daily`): resets daily to 51.84% split equally across listed coins, paying Coinbase daily rebalancing costs.
- *52% blended control* (`control-blend`): frictionless daily blend $r_{f,t} + 0.5184(r_{\text{bh},t} - r_{f,t})$ of the harness's buy-and-hold benchmark and bills, matching the harness's exposure-matched excess metric with zero extra rebalancing cost.
- *Volatility-matched control* (`control-vol`): frictionless blend $r_{f,t} + 0.673(r_{\text{bh},t} - r_{f,t})$ matching the rule's exact 50.9% annualised volatility.
- *Benchmarks*: harness buy and hold (`bh`, which holds bitcoin from start and buys ether at listing with equal weight, then lets weights drift), daily-reset 1/N (`equal-daily`), and `BTC-USD` buy and hold (`btc`).
- *Ablations and parent*: the parent `crypto-range-breakout` (`parent`), the smoothed channel without `cap: 0.5` (`no-cap`), and a drift-tolerant twin (`no-drift`) that trades only on the 116 coin signal flips. We also test the inverted channel rule (`inverted`), which holds a coin at 50% when $\bar{b}_t \le 0$.

Paired Sharpe ratio differences use a circular-block bootstrap (Politis & Romano, 1992) with 30-day blocks, 5,000 replicates, and seed 0. We report percentile 95% intervals and the share of replicates at or below zero. Because percentile intervals are not studentised (Ledoit & Wolf, 2008), they serve as a baseline measure of sampling uncertainty. Timing nulls run 1,000 spell-preserving random gates and 100 synchronous circular time-shifts through both the costed and zero-cost harness. Each random gate shuffles ON and OFF spell lengths independently per coin over its tradable dates (seed 1), preserving exact exposure, flip counts, and spell-length multisets. Per-coin ON and OFF returns report Welch $t$-statistics and 5-day Newey–West HAC $t$-statistics (Newey & West, 1987).

**The figures.** Figure 1 moves: it reveals cumulative log wealth one calendar year at a time across 2015–2026 and marks Carver's publication date (`2023-04-18`). The motion shows when the rule pulls ahead during bear markets and how daily drift rebalancing compounds over time. Figures 2, 3, and 4 stay still.

## Does the rule add value at the same exposure, and after UK tax?

At matched exposure, the verdict depends sharply on the passive control, and UK capital gains tax erases nearly all of the rule's Sharpe ratio advantage over buy and hold. Table 1 compares the registered rule against all passive controls, benchmarks, the parent, and structural ablations over all 4,089 days. Net of costs and before tax, the rule grew 1 to 150.3 (56.4% a year) with 50.9% volatility. Its excess Sharpe ratio over bills was 1.09 ($\pm$ 0.30), with a Sortino ratio of 1.71 and a maximum drawdown of 60.6%. Buy and hold (`bh`) grew 1 to 209.8 (61.2% a year) with 75.7% volatility, a Sharpe ratio of 0.98 ($\pm$ 0.30), and a 90.5% maximum drawdown.

**Table 1.** Full-sample performance from 3 October 2015 to 12 December 2026 (4,089 daily periods), net of Coinbase fees and range-estimated spreads. Standalone Sharpe standard error is 0.30 for every run. UK after-tax Sharpe uses the harness's UK tax engine.

| Run | Growth of 1 | A year | Volatility | Sharpe (bills) | UK after-tax Sharpe | Sortino | Max drawdown | Mean exposure | Daily turnover |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| The rule (`60/15`, 50% cap) | 150.3 | 56.4% | 50.9% | 1.09 | 0.99 | 1.71 | 60.6% | 51.8% | 2.02% |
| 52% quarterly control (`control-qtr`) | 103.9 | 51.4% | 42.0% | 1.14 | 1.03 | 1.80 | 61.3% | 54.1% | 0.15% |
| 52% blended control (`control-blend`) | 40.8 | 39.3% | 39.2% | 0.98 | 0.98 | 1.53 | 67.0% | 51.8% | 0.00% |
| 52% daily control (`control-daily`) | 29.9 | 35.4% | 37.8% | 0.93 | 0.84 | 1.45 | 65.2% | 51.8% | 0.83% |
| Volatility-matched control (`control-vol`) | 81.5 | 48.1% | 50.9% | 0.98 | 0.98 | 1.51 | 77.4% | 67.3% | 0.00% |
| Buy and hold (`bh`, verdict benchmark) | 209.8 | 61.2% | 75.7% | 0.98 | 0.98 | 1.49 | 90.5% | 100.0% | 0.05% |
| Daily-reset 1/N (`equal-daily`) | 186.0 | 59.4% | 72.9% | 0.98 | 0.94 | 1.48 | 88.7% | 99.9% | 1.03% |
| Bitcoin buy and hold (`btc`) | 197.5 | 60.3% | 66.9% | 1.01 | 1.01 | 1.55 | 83.8% | 100.0% | 0.02% |
| Parent (`crypto-range-breakout`) | 74.7 | 47.0% | 49.5% | 0.98 | 0.88 | 1.62 | 63.5% | 38.2% | 4.87% |
| Channel without 50% cap (`no-cap`) | 123.4 | 53.7% | 60.7% | 0.98 | 0.91 | 1.50 | 76.2% | 62.9% | 3.23% |
| Same signals, no daily drift (`no-drift`) | 295.3 | 66.2% | 53.0% | 1.18 | 1.08 | 1.88 | 59.2% | 52.4% | 1.44% |
| Inverted channel ($\bar{b}_t \le 0$) | 0.25 | −11.7% | 46.5% | −0.08 | −0.12 | −0.05 | 88.1% | 45.3% | 1.86% |

The registered rule beats both the frictionless 52% exposure-matched blend (`control-blend`, Sharpe 0.98, growth 40.8, drawdown 67.0%) and the daily-rebalanced 52% control (`control-daily`, Sharpe 0.93, growth 29.9, drawdown 65.2%). At matched 50.9% volatility (`control-vol`), buy and hold blended with bills grows 1 to 81.5 (48.1% a year) with a 77.4% drawdown, trailing the rule on compound growth and worst loss. Because the rule compounds at 56.4% against `control-blend`'s 39.3%, the harness's metric of daily mean excess over exposure-matched buy and hold is positive (+6.1 bp a day).

Yet a fourth passive control overturns any simple claim of superiority. A passive portfolio holding the same 51.8% risky share split equally between bitcoin and ether and reset once a calendar quarter (`control-qtr`, zero signal, 0.15% daily turnover) earns a Sharpe ratio of 1.14 pre-tax and 1.03 after UK tax. Its maximum drawdown is 61.3%, within 0.7 percentage points of the rule's 60.6%. That passive book beats the registered rule on Sharpe ratio (+0.054 pre-tax, +0.033 after tax), Sortino ratio (1.80 vs 1.71), and lower volatility (42.0% vs 50.9%). Two forces explain that lead. First, quarterly resets avoid the cost and daily-mean-reversion drag of daily rebalancing between volatile coins (as `crypto-mayer-multiple` showed for equal-weight crypto), and a constant quarterly crypto-and-bills book likewise reached Sharpe 1.15 in `crypto-dollar-rising-half`. Second, `control-qtr` pays only one-thirteenth of the rule's trading turnover. Figure 1 traces cumulative growth across 11.2 years and shows that removing daily drift rebalancing from the rule (`no-drift`) restores its lead over every passive alternative, reaching 295.3 times initial capital (Sharpe 1.18 pre-tax, 1.08 after tax).

![Figure 1. The rule grew 1 to 150 versus 104 for the 52% quarterly control and 210 for buy and hold. Dropping daily drift rebalancing lifts it to 295.](media/growth.svg)

**Figure 1.** Weekly growth of 1, net of costs and before tax, on a log scale from October 2015 to December 2026 for the registered rule, its no-drift twin, the 52% quarterly passive control, and buy and hold. The vertical dashed line marks Carver's (2023) publication date (18 April 2023). The animation builds one calendar year at a time.

Paired circular-block bootstrap tests show that the registered rule's Sharpe ratio sits inside noise against every passive benchmark (Table 2). Pre-tax, the rule's +0.107 Sharpe lead over buy and hold has a 95% interval from −0.331 to +0.561, with 32.5% of replicates at or below zero. Against `control-qtr`, the gap is −0.054 (−0.414 to +0.326, with 62.2% at or below zero). Only two comparisons exclude zero. The rule beats the inverted channel rule by +1.172 (95% interval +0.302 to +2.061, $p = 0.006$). Conversely, it trails its own no-drift twin by −0.090 (95% interval −0.157 to −0.024), with 99.7% of replicates favouring dropping daily drift rebalancing.

**Table 2.** Paired circular-block bootstrap (30-day blocks, 5,000 replicates, seed 0) of the registered rule's Sharpe ratio over bills minus each comparator, full sample (4,089 days).

| Comparator | Tax basis | Sharpe gap | 2.5% | 97.5% | Replicates $\le 0$ | Ending wealth ratio |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 52% quarterly control (`control-qtr`) | Pre-tax | −0.054 | −0.414 | +0.326 | 62.2% | 1.45 |
| 52% blended control (`control-blend`) | Pre-tax | +0.107 | −0.331 | +0.561 | 32.5% | 3.68 |
| 52% daily control (`control-daily`) | Pre-tax | +0.158 | −0.279 | +0.611 | 24.2% | 5.02 |
| Buy and hold (`bh`) | Pre-tax | +0.107 | −0.331 | +0.561 | 32.5% | 0.72 |
| Daily-reset 1/N (`equal-daily`) | Pre-tax | +0.112 | −0.323 | +0.565 | 31.0% | 0.81 |
| Bitcoin buy and hold (`btc`) | Pre-tax | +0.081 | −0.441 | +0.608 | 38.2% | 0.76 |
| Parent (`crypto-range-breakout`) | Pre-tax | +0.112 | −0.306 | +0.527 | 28.9% | 2.01 |
| Channel without 50% cap (`no-cap`) | Pre-tax | +0.109 | −0.092 | +0.289 | 14.9% | 1.22 |
| Same signals, no daily drift (`no-drift`) | Pre-tax | −0.090 | −0.157 | −0.024 | 99.7% | 0.51 |
| Inverted channel ($\bar{b}_t \le 0$) | Pre-tax | +1.172 | +0.302 | +2.061 | 0.6% | 605.0 |
| Buy and hold (`bh`) | UK after-tax | +0.012 | −0.448 | +0.472 | 49.8% | — |
| 52% quarterly control (`control-qtr`) | UK after-tax | −0.033 | −0.405 | +0.350 | 57.9% | — |
| Parent (`crypto-range-breakout`) | UK after-tax | +0.114 | −0.291 | +0.528 | 28.5% | — |

Table 2 also explains the razor-thin margin behind the protocol version 11 verdict. Buy and hold sells only once (to buy ether at listing) and leaves later gains unrealised, so UK tax cuts its Sharpe ratio by just 0.002 (from 0.983 to 0.981, or 0.051329 a day). By contrast, `crypto-range-breakout-channel` realises capital gains across 116 coin signal flips (about 58 exits) and daily drift trims, cutting its Sharpe ratio by 0.096 (from 1.089 to 0.993, or 0.051962 a day). The resulting after-tax gap is +0.000633 a day (+0.012 annualised), matching the recorded backtest to all six decimal places. Almost half of bootstrap draws (49.8%) place the after-tax gap at or below zero.

## Could spell-preserving random gates or time shifts match the rule?

Although the registered rule trails a quarterly 52% passive book after costs, its breakout signal beats random timing decisively at the same turnover and spell structure. Figure 2 plots the net Sharpe ratio distribution of 1,000 spell-preserving random gates and 100 synchronous circular time-shifts. Each random gate shuffles each coin's ON and OFF spell lengths independently over its tradable dates, matching the rule's exact exposure, flip count, and mean turnover (2.01% vs 2.02%).

![Figure 2. Only 1.2% of 1,000 spell-preserving random gates and 2.0% of 100 circular shifts reach the rule's Sharpe of 1.09, yet the 52% quarterly control reaches 1.14.](media/placebo.svg)

**Figure 2.** Histogram of net Sharpe ratios over bills for 1,000 spell-preserving random gates (bars) and 100 synchronous circular time-shifts (ticks below axis), simulated through the full costed harness. Vertical lines mark buy and hold (0.98), the registered rule (1.09), and the 52% quarterly passive control (1.14).

The median spell-preserving random gate earns a net Sharpe ratio of 0.62 (5th to 95th percentile: 0.30 to 0.95). Only 1.2% of the 1,000 random gates reach the rule's 1.09, and only 0.9% match its ending wealth ratio over `control-qtr` (1.45). Circular time-shifts keep both spell autocorrelation and cross-coin synchrony. Their median net Sharpe ratio is 0.52 (95th percentile 0.98), and only 2.0% reach 1.09. To test whether costs alone create this gap, we also ran all 1,000 random gates and 100 shifts at zero cost. The rule's gross Sharpe ratio of 1.32 still beats 98.6% of random gates (gross median 0.87, 95th percentile 1.20, $p = 0.014$) and 98.0% of circular shifts (gross median 0.77, 95th percentile 1.24, $p = 0.020$). By contrast, the harness's `pool candidate` test in `backtests/crypto-range-breakout-channel.json` fails at $p = 0.100$ (90.1st percentile). That test compares daily in-market returns against exposure-matched random subsets without charging the random subsets for the rule's turnover or preserving its multi-month spells.

Per-coin pre-cost diagnostics show why the timing signal beats random gates (Table 3). Across the full sample, `BTC-USD` averages +28.3 bp a day when the smoothed channel is ON (5-day Newey–West $t = 3.86$, conditional Sharpe 1.51) versus +7.2 bp a day when OFF ($t = 0.91$). That spread is +21.1 bp a day (Welch $t = 1.91$). `ETH-USD` shows a wider separation: +45.6 bp a day when ON ($t = 3.78$, conditional Sharpe 1.68) versus +1.6 bp a day when OFF ($t = 0.15$), a spread of +44.1 bp a day (Welch $t = 2.86$). The channel stays ON for an average spell of 70.1 days on bitcoin (66 flips) and 77.1 days on ether (50 flips). The parent rule stayed ON for only 23.5 days (110 flips) on bitcoin and 20.6 days (104 flips) on ether.

**Table 3.** Pre-cost daily signal separation by coin and sample span for the smoothed channel (`60/15`) and the parent (`60/10`), on each coin's tradable days.

| Coin and span | Rule | ON days (share) | ON mean (NW5 $t$) | OFF mean (NW5 $t$) | ON − OFF gap (Welch $t$) | Flips | Mean ON spell | Gross sleeve Sharpe | Coin Sharpe |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `BTC-USD`, full | Channel | 2,312 (57%) | +28.3 bp (+3.86) | +7.2 bp (+0.91) | +21.1 bp (+1.91) | 66 | 70.1 d | 1.13 | 1.01 |
| `BTC-USD`, full | Parent | 1,290 (32%) | +38.9 bp (+3.94) | +10.0 bp (+1.57) | +28.9 bp (+2.46) | 110 | 23.5 d | 1.18 | 1.01 |
| `ETH-USD`, full | Channel | 1,928 (51%) | +45.6 bp (+3.78) | +1.6 bp (+0.15) | +44.1 bp (+2.86) | 50 | 77.1 d | 1.19 | 0.93 |
| `ETH-USD`, full | Parent | 1,070 (28%) | +69.7 bp (+4.22) | +6.0 bp (+0.71) | +63.6 bp (+3.50) | 104 | 20.6 d | 1.34 | 0.93 |
| `BTC-USD`, pre-Carver | Channel | 1,565 (57%) | +37.2 bp (+3.75) | +9.7 bp (+0.90) | +27.5 bp (+1.84) | 43 | 71.1 d | 1.35 | 1.22 |
| `ETH-USD`, pre-Carver | Channel | 1,260 (51%) | +64.2 bp (+3.73) | +5.3 bp (+0.37) | +58.9 bp (+2.73) | 31 | 78.8 d | 1.48 | 1.25 |
| `BTC-USD`, post-Carver | Channel | 747 (56%) | +9.7 bp (+1.08) | +2.3 bp (+0.23) | +7.4 bp (+0.54) | 23 | 62.2 d | 0.51 | 0.40 |
| `ETH-USD`, post-Carver | Channel | 668 (50%) | +10.6 bp (+0.89) | −5.1 bp (−0.38) | +15.7 bp (+0.86) | 19 | 66.8 d | 0.40 | 0.09 |

## Why did the revision beat its parent, and what does daily drift rebalancing cost?

The revision's net win over `crypto-range-breakout` came entirely from cutting transaction costs, not from a stronger gross signal. Figure 3 sets gross and net Sharpe ratios beside daily turnover across the four evolutionary steps from the parent to the drift-tolerant twin, alongside the 52% quarterly passive control.

![Figure 3. The parent had higher gross Sharpe (1.53 vs 1.32), but 4.87%/d turnover sank it. Cutting daily drift rebalancing lifts net Sharpe from 1.09 to 1.18.](media/decomposition.svg)

**Figure 3.** Left: gross (open rings) versus net (filled dots) Sharpe ratio over bills, with the connecting bar showing total cost drag. Right: mean daily turnover as a percentage of capital across the five strategies on the same 4,089 days.

Before costs, `crypto-range-breakout` earned a gross Sharpe ratio of 1.53, above the smoothed channel's 1.32, because buying immediately after fresh 60-day highs captures short momentum bursts (Table 3). Yet the parent's 10-day exit timer and uncapped equal weights produced 4.87% daily turnover (17.8 times capital a year), paying 27.0% of capital a year in Coinbase fees and spreads. That drag destroyed 36.2% of gross excess Sharpe, failed Carver's one-third trading-speed limit, and cut net Sharpe to 0.98.

Decomposing the revision step by step isolates each design choice (Table 4). First, replacing the 10-day timer with the 15-day smoothed channel while leaving weights uncapped (`no-cap`) cut turnover from 4.87% to 3.23% a day. Ending wealth rose by a factor of 1.65 (from 74.7 to 123.4), yet cross-coin rebalancing still took 23.1% of gross Sharpe and left net Sharpe flat at 0.98. Second, adding the 50% per-coin cap (`rule`) ended forced cross-coin trades when one coin enters or exits. Turnover dropped to 2.02% a day, and cost drag fell to 17.3% of gross excess Sharpe (11.6% of capital a year, inside Carver's one-third ceiling). Net Sharpe rose to 1.09, and ending wealth rose by a further factor of 1.22 (to 150.3).

Third, a large implementation drag stays inside the registered rule. Because the strategy grammar lacks a stateful no-trade band (#1429, #1640), the rule resets bitcoin and ether back to 50% each day whenever it holds both coins. It trims routine daily relative drift at Coinbase Intro's 0.90% taker fee plus half the range spread. Removing that daily drift rebalance (`no-drift`: trading only on the 116 coin signal flips and letting weights drift while held) cuts daily turnover by 28%, from 2.02% to 1.44% a day. Cost share falls from 17.3% to 11.7%, net Sharpe rises by +0.090 (95% interval +0.024 to +0.157, $p = 0.003$) to 1.18 (1.08 after UK tax), and ending wealth nearly doubles by a factor of 1.96 (from 150.3 to 295.3).

**Table 4.** Top: step-by-step cost and wealth decomposition from `parent` to `no-drift`, plus `control-qtr`. Bottom: fee-tier sensitivity of the registered rule keeping range-estimated spreads unchanged.

| Variant or fee setting | Gross Sharpe | Net Sharpe | Cost share of gross Sharpe | Annual cost drag | Daily turnover | Wealth step ratio |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Parent (`crypto-range-breakout`) | 1.53 | 0.98 | 36.2% | 27.0% | 4.87% | — |
| Channel without 50% cap (`no-cap`) | 1.27 | 0.98 | 23.1% | 17.6% | 3.23% | 1.65× over parent |
| Registered rule (`cap: 0.5`, 90 bp fee) | 1.32 | 1.09 | 17.3% | 11.6% | 2.02% | 1.22× over no-cap |
| Same signals, no daily drift (`no-drift`) | 1.34 | 1.18 | 11.7% | 8.2% | 1.44% | 1.96× over rule |
| 52% quarterly control (`control-qtr`) | 1.17 | 1.14 | 1.9% | 1.0% | 0.15% | — |
| Registered rule at 60 bp fee (+ spreads) | 1.32 | 1.13 | 14.0% | — | 2.02% | — |
| Registered rule at 40 bp fee (+ spreads) | 1.32 | 1.16 | 11.7% | — | 2.02% | — |
| Registered rule at 25 bp fee (+ spreads) | 1.32 | 1.18 | 10.1% | — | 2.02% | — |
| Registered rule at 10 bp fee (+ spreads) | 1.32 | 1.21 | 8.4% | — | 2.02% | — |
| Registered rule at 0 bp fee (+ spreads) | 1.32 | 1.22 | 7.3% | — | 2.02% | — |

Fee sensitivity in Table 4 illustrates the same friction from another angle. Under Coinbase Advanced US Intro fees (90 bp taker), explicit fees account for 0.13 of the 0.23 total Sharpe drag, and range-estimated spreads account for the remaining 0.10. Moving to a 25 bp or 10 bp fee tier (through limit maker orders or higher monthly volume) lifts the registered rule's net Sharpe ratio from 1.09 to 1.18 or 1.21. Compound annual growth rises from 56.4% to 64.2% or 66.0%, surpassing `control-qtr` without changing any trade signal.

## Did the rule hold after Carver's publication, across regimes, and across windows?

**Out-of-sample split at Carver (2023).** Table 5 splits the record at the registry's publication date for Carver (2023), 18 April 2023, into 2,755 in-sample days and 1,334 out-of-sample days (3.65 years). The harness's `after the source` warning reports raw Sharpe ratios without subtracting bills (+0.35 for the rule vs +0.24 for buy and hold). Table 5 reports excess Sharpe ratios over `DTB3` bills, which yielded roughly 3.6% to 5.4% (averaging 4.5%) during 2023–2026. After April 2023, cryptocurrency trend returns cooled sharply across every rule, consistent with post-publication decay as McLean and Pontiff (2016) and Falck et al. (2022) document, and with lower market volatility. Even so, the registered rule kept a modest edge over unscaled buy and hold (+5.9% vs −1.8% a year, Sharpe 0.21 vs 0.15, drawdown 44.0% vs 69.2%). It also beat its parent (−6.1% a year, Sharpe −0.19) and the inverted rule (−15.7% a year, Sharpe −0.38). At the same time, it trailed bitcoin alone (+13.1% a year, Sharpe 0.40) because ether lagged, and trailed the 52% quarterly passive control (+9.3% a year, Sharpe 0.29, drawdown 37.9%). Pre-cost ON minus OFF spreads stayed positive on both coins after April 2023 (+7.4 bp a day on bitcoin, +15.7 bp a day on ether, Table 3), though neither reaches statistical significance on 3.65 years of data.

**Table 5.** Performance before and after the registry's publication split for Carver (2023) (18 April 2023), net of costs, Sharpe ratio over bills.

| Span (days) | Run | A year | Volatility | Sharpe (bills) | UK after-tax Sharpe | Max drawdown | Mean exposure |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Pre-Carver (2,755) | The rule | 89.0% | 57.1% | 1.38 | 1.25 | 60.6% | 51.3% |
| Pre-Carver (2,755) | 52% quarterly control | 77.2% | 47.5% | 1.42 | 1.29 | 61.3% | 55.0% |
| Pre-Carver (2,755) | Buy and hold (`bh`) | 104.9% | 84.2% | 1.26 | 1.26 | 90.5% | 100.0% |
| Pre-Carver (2,755) | Parent (`crypto-range-breakout`) | 82.6% | 56.2% | 1.33 | 1.20 | 59.5% | 39.0% |
| Pre-Carver (2,755) | No daily drift (`no-drift`) | 104.6% | 59.8% | 1.48 | 1.34 | 59.2% | 52.1% |
| Post-Carver (1,334) | The rule | 5.9% | 34.7% | 0.21 | 0.21 | 44.0% | 53.0% |
| Post-Carver (1,334) | 52% quarterly control | 9.3% | 27.3% | 0.29 | 0.19 | 37.9% | 52.2% |
| Post-Carver (1,334) | Buy and hold (`bh`) | −1.8% | 53.7% | 0.15 | 0.15 | 69.2% | 100.0% |
| Post-Carver (1,334) | Bitcoin buy and hold (`btc`) | 13.1% | 47.2% | 0.40 | 0.40 | 65.5% | 100.0% |
| Post-Carver (1,334) | Parent (`crypto-range-breakout`) | −6.1% | 31.3% | −0.19 | −0.21 | 50.3% | 36.5% |
| Post-Carver (1,334) | No daily drift (`no-drift`) | 8.1% | 34.9% | 0.27 | 0.26 | 43.3% | 53.0% |

**Market regimes and single-year concentration.** Table 6 shows where the channel filter protects capital and where its 15-day smoothing lag hurts. In multi-quarter bear markets—2018 (−34.1% vs buy and hold's −79.4%, mean exposure 19%), 2022 (−54.2% vs −74.3%, exposure 24%), and the 2026 pullback (−10.8% vs −48.5%, exposure 43%)—the rule steps into bills and limits losses. By contrast, during the sudden 46-day Covid crash of February–March 2020, the 15-day smoothing lag kept mean exposure at 59%. The rule fell −41.5% (drawdown 44.2%), close to buy and hold's −45.9%, whereas the faster parent fell only −13.6%. During explosive bull markets (2017 and 2020–2021), the rule captured +1,509% and +706% with shallower drawdowns than buy and hold, though it lagged unscaled crypto on raw return. A leave-one-year-out jackknife across all 12 calendar years (Table A1) reveals high concentration. Omitting 2018 alone flips the full-sample Sharpe gap `rule − bh` from +0.107 to −0.022 (1.24 vs 1.26). Omitting any other single year keeps the gap positive (+0.053 to +0.199). Against `control-qtr`, the gap stays negative in 9 of 12 omitted years (−0.158 to +0.013).

**Table 6.** Cumulative return and maximum drawdown across major cryptocurrency market regimes, net of costs, before tax.

| Regime (days) | Rule return (max DD, exp.) | 52% quarterly control (max DD) | Buy and hold (max DD) | Parent return |
| --- | ---: | ---: | ---: | ---: |
| 2017 bull (365) | +1,508.6% (47.6%, 84%) | +1,249.6% (36.6%) | +3,185.6% (55.9%) | +1,616.0% |
| 2018 bear (365) | −34.1% (52.9%, 19%) | −47.9% (61.3%) | −79.4% (90.5%) | −26.0% |
| Covid crash, Feb–Mar 2020 (46) | −41.5% (44.2%, 59%) | −31.3% (38.5%) | −45.9% (57.4%) | −13.6% |
| 2020–2021 bull (589) | +706.1% (32.9%, 72%) | +505.8% (34.3%) | +1,993.0% (54.7%) | +132.3% |
| 2022 bear (416) | −54.2% (58.7%, 24%) | −43.6% (45.7%) | −74.3% (76.8%) | −31.6% |
| 2023–2025 cycle (988) | +38.1% (44.0%, 57%) | +75.7% (27.6%) | +81.8% (48.6%) | −10.5% |
| 2026 pullback (346) | −10.8% (28.6%, 43%) | −21.4% (28.4%) | −48.5% (58.3%) | −11.3% |

**Diagnostic parameter stability and factor loadings.** To test whether `(channel: 60, smooth: 15)` sits on a narrow overfit peak or a broad plateau, Figure 4 plots diagnostic sweeps (not trials, and ineligible for post-hoc selection). It varies channel length $N \in \{20, 40, 60, 90, 120\}$ with Carver's $N/4$ smoothing, and varies smoothing length $S \in \{1, 5, 10, 15, 20, 30\}$ at $N = 60$. Faster breakouts earn higher gross Sharpe ($1.55$ at $N = 20, S = 5$ and $1.51$ at $N = 60, S = 1$) but collapse net of costs ($0.94$ and $0.97$) under 4.6% to 5.3% daily turnover. Across $N = 40$ to $120$ at $N/4$ smoothing, net Sharpe forms a flat plateau from 1.06 to 1.10. Across $S = 10$ to $30$ at $N = 60$, it runs from 1.09 to 1.23. Thus `(60, 15)` is neither an isolated spike nor an optimal cherry-pick.

![Figure 4. Across 40 to 120-day channels at N/4 smoothing, net Sharpe stays on a flat plateau (1.06 to 1.10), while unsmoothed breaks (S = 1) lose 0.54 Sharpe to churn.](media/windows.svg)

**Figure 4.** Diagnostic sensitivity sweeps (not trials). Left: channel length $N$ from 20 to 120 days with smoothing $S = N/4$. Right: smoothing window $S$ from 1 to 30 days at $N = 60$. Open dots give gross Sharpe, filled dots give net Sharpe, large dots mark the registered `(60, 15)` rule, and dashed lines mark buy and hold (0.98) and the 52% quarterly control (1.14).

Equity factors explain little of the rule's returns. From the recorded backtest across 2,785 days with Fama–French data (43 days omitted), the five-factor plus momentum regression gives an $R^2$ of 0.035 and an annualised alpha of 51.1% ($\pm$ 16.4%). Its loadings are 0.44 ($\pm$ 0.10) on the market, −0.30 ($\pm$ 0.11) on profitability (`RMW`), and small or insignificant values on size (0.16 $\pm$ 0.11), value (0.01 $\pm$ 0.11), investment (−0.03 $\pm$ 0.18), and equity momentum (0.01 $\pm$ 0.06). Carhart's four factors yield nearly identical results ($R^2 = 0.033$, alpha 50.5% $\pm$ 16.4%, market loading 0.46 $\pm$ 0.10). That large alpha reflects the coins' own market return, which equity factors do not span, rather than timing alpha from the breakout filter. We do not fit the crypto-specific factors of Liu et al. (2022) here. The rule's equity market beta is 0.55 in down equity markets versus 0.36 in up equity markets (benchmark beta 0.52). That downside asymmetry occurs because sudden equity risk-off shocks hit before the 15-day smoothed channel exits.

## What could make it fail, and what must a paper trade show?

**Failure modes and refutation criteria.** Five risks could cause `crypto-range-breakout-channel` to fail live:

- *Market-structure change and lower trend persistence.* Post-2023 buy-and-hold volatility dropped from 84.2% to 53.7%, coinciding with the arrival of spot bitcoin and ether exchange-traded funds and deeper institutional participation. If that shift persists, a 15-day smoothed breakout may suffer more false entries and lagged exits in choppy ranges.
- *Crowding and execution slippage.* Donchian breakouts on bitcoin and ether are simple and widely watched. Capacity is ample for a private family office book across 116 flips in 11 years, yet concentrated stops around 60-day ranges can widen realised slippage beyond Abdi–Ranaldo estimates.
- *Fee-tier and spread sensitivity.* At Coinbase Advanced US Intro's 90 bp taker fee, costs take 17.3% of gross Sharpe and daily drift rebalancing costs 0.09 Sharpe a year. Wider realised spreads or failure to reach lower fee tiers would push net Sharpe below buy and hold.
- *UK tax drag.* Under UK individual capital gains tax, frequent exits convert unrealised compounding into annual tax bills, shrinking the after-tax Sharpe lead over buy and hold to +0.012. Higher tax rates or smaller annual allowances would turn after-tax excess negative.
- *Fast crashes.* As the 2020 Covid crash showed (−41.5% in 46 days), a 15-day smoothing filter cannot exit flash crashes or exchange-failure shocks in time.

Live data would refute the rule over a full cryptocurrency cycle (at least one drawdown exceeding 40% and one recovery) under three conditions. First, the pre-cost ON minus OFF daily return spread across bitcoin and ether falls to zero or below. Second, realised daily turnover exceeds 2.5% or costs consume more than one-third of gross Sharpe. Third, net Sharpe still trails both buy and hold and the 52% quarterly passive control across a bear market where the filter aims to protect capital.

**What paper trading must show, and for how long.** From [How long must a paper trade run?](../paper-trading-length/README.md), a one-sided 5% test with 80% power on independent returns requires calendar time

$$
T = \frac{(z_{0.95} + z_{0.80})^2}{S^2} \approx \frac{6.18}{S^2} \text{ years},
$$

which does not depend on sampling frequency to first order. Applying this single-series formula directly to a paired Sharpe ratio difference $\Delta S$ is our own heuristic that omits the correlation factor $2(1 - \rho)$, yet it illustrates the order of magnitude required for live confirmation:

- Testing whether the rule beats Treasury bills requires **5.2 years** at its full-sample Sharpe of 1.09, or **145 years** at its post-Carver Sharpe of 0.21. Beating bills tests the crypto market premium, not the breakout filter.
- Testing whether the rule's Sharpe ratio beats buy and hold requires **545 years** pre-tax ($\Delta S = 0.107$), **1,913 years** at the post-Carver gap ($\Delta S = 0.057$), and **42,217 years** after UK capital gains tax ($\Delta S = 0.012$).
- Testing whether the rule beats its parent (`crypto-range-breakout`) requires **491 years** ($\Delta S = 0.112$).
- Against the 52% quarterly passive control (`control-qtr`), the observed Sharpe gap is already negative (−0.054 pre-tax, −0.033 after tax), so no finite paper-trade horizon can confirm a positive edge.

Paper trading therefore cannot confirm the rule's Sharpe lead over passive crypto within a practical horizon. Instead, a paper trade must serve as an operational and cost audit before committing capital. First, it must confirm that daily target weights and signal flips match the backtest on live Coinbase feeds without look-ahead. Second, it must measure realised Coinbase fees and quoted bid-ask spreads against the Abdi–Ranaldo estimate (#1175) to test whether live cost drag stays below Carver's one-third limit. Third, it should track the registered rule beside `control-qtr`, `bh`, and `no-drift`. That parallel log will show live whether adding a grammar no-trade band (#1429, #1640) cuts enough daily drift drag to justify live deployment.

## Discussion

Our results place `crypto-range-breakout-channel` in an instructive middle ground among earlier cryptocurrency papers in this repository. Unlike `crypto-vol-managed-trend` (where 36% of random gates matched the rule) and `crypto-mayer-multiple` (where the signal triggered twice and lost money), the smoothed 60-day Donchian channel captures a genuine trend effect. It separates positive daily returns from near-zero returns on both bitcoin and ether, beats roughly 99% of spell-preserving random gates and 98% of circular time-shifts both net and gross, and beats the inverted rule by 1.17 Sharpe. It also sits on a broad parameter plateau from 40 to 120 days and kept a positive pre-cost ON minus OFF spread after Carver's April 2023 publication date.

Yet a real timing signal does not automatically create a superior tradable strategy. Two frictions—one structural, one fiscal—nearly eliminate the registered rule's net advantage. Structurally, daily rebalancing of small relative weight drifts between bitcoin and ether drives 28% of all turnover at a 90 bp taker fee plus close-high-low spreads, costing 0.09 Sharpe a year and half of ending wealth. That loss matches the linear-cost theory of Gârleanu and Pedersen (2013) and the anomaly-cost evidence of Novy-Marx and Velikov (2016), both of which favour a no-trade band over constant rebalancing. Fiscally, UK capital gains tax falls heavily on an active rule with 116 signal flips (about 58 exits) while sparing a buy-and-hold benchmark that defers tax on unrealised gains (Chaudhuri et al., 2020). Together, these frictions leave the registered rule with a negligible +0.012 after-tax Sharpe margin over buy and hold, barely clearing protocol version 11's excess gate. They also leave it behind a trivial quarterly-rebalanced 52% passive book on both pre-tax and after-tax Sharpe ratio.

Two broader cautions apply even to the drift-free variant (`no-drift`, Sharpe 1.18 pre-tax, 1.08 after tax). First, leave-one-year-out analysis shows that the entire full-sample Sharpe lead over buy and hold rests on avoiding the 2018 bear market. Without 2018, the registered rule trails buy and hold (−0.022). Second, the deflated Sharpe ratio counts only the two trials in `family: crypto-range-breakout`. It excludes the dozens of other trend, moving-average, and breakout rules tried across crypto markets in the wider literature and in this registry, as Aronson (2006) and Harvey and Liu (2015) warn. Finally, the post-Carver slowdown (Sharpe 0.21 over bills across 3.65 years) echoes Huang et al.'s (2020) and Falck et al.'s (2022) warnings that trend rules lose strength once volatility moderates and post-publication returns arrive.

## Limitations

- **Survivorship in the two-coin universe.** We test bitcoin and ether in 2026 after they became the largest surviving coins. Ammann et al. (2022) show that roughly one-third of coins delist, and a breakout rule might perform worse on failing assets.
- **Range-estimated spreads and retail fees.** The harness estimates spreads from daily close, high, and low prices (Abdi & Ranaldo, 2017) rather than historical quoted order-book spreads (#1175). Abdi and Ranaldo tested that estimator only on US equities, and Coinbase Advanced US Intro fees (90 bp) reflect a small retail tier whose 2015–2017 schedule is uncertain.
- **Fat tails and serial correlation.** The harness warns that the lower tail exponent is 2.05 $\pm$ 0.14 (more than two standard errors below 4), and daily returns show strong Ljung–Box autocorrelation ($p = 2.3 \times 10^{-8}$). Lo's (2002) standard error and kurtosis-based DSR adjustments may therefore understate uncertainty.
- **Percentile rather than studentised bootstrap.** Paired Sharpe intervals use circular-block percentile resampling rather than Ledoit and Wolf's (2008) studentised bootstrap, so coverage may be narrow.
- **Single-episode dependence.** Omitting 2018 flips the registered rule's Sharpe lead over buy and hold negative, so the risk-adjusted edge depends heavily on one bear market.
- **Two counted trials versus wider search.** DSR adjusts for the two trials of `family: crypto-range-breakout`, not for all trend rules tested elsewhere in the registry or literature.
- **UK tax assumptions.** After-tax numbers assume a UK individual taxpayer with open positions unsold at sample end. Other jurisdictions or tax-sheltered accounts would produce different after-tax rankings.
- **Grammar limitation on drift.** The registered rule's daily drift rebalancing stems from the stateless strategy grammar (#1429, #1640) rather than Carver's (2023) design, which uses position-change buffering.

## Conclusion

`crypto-range-breakout-channel` earned its protocol version 11 "paper trade" verdict by cutting its parent's turnover by 59%, turning a slightly weaker gross signal into a better net strategy. The smoothed 60-day Donchian channel itself is a real timing signal that beats 98.8% of spell-preserving random gates and holds across a broad plateau of windows. Yet at the rule's 51.8% mean exposure, Coinbase's 90 bp Intro taker fee, unnecessary daily drift rebalancing, and UK capital gains tax erase almost all of its net risk-adjusted edge. It beats buy and hold by only +0.012 Sharpe after tax (requiring 545 years pre-tax and over 42,000 years after tax to confirm in paper trading), and it relies on 2018 for its full-sample lead. It also trails a passive 52% quarterly-rebalanced portfolio on Sharpe ratio both before and after Carver's 2023 publication date. Paper trading should therefore measure live Coinbase execution costs and motivate adding a drift no-trade band—which lifted backtested net Sharpe from 1.09 to 1.18 and doubled ending wealth—before committing capital.

## References

- Abdi, F., & Ranaldo, A. (2017). *A simple estimation of bid-ask spreads from daily close, high, and low prices*. The Review of Financial Studies, 30(12), 4437–4480. [doi.org/10.1093/rfs/hhx084](https://doi.org/10.1093/rfs/hhx084).
- Ammann, M., Burdorf, T., Liebi, L. J., & Stöckl, S. (2022). *Survivorship and delisting bias in cryptocurrency markets*. Working paper, University of St. Gallen. [alexandria.unisg.ch](https://www.alexandria.unisg.ch/handle/20.500.14171/108037).
- Aronson, D. R. (2006). *Evidence-based technical analysis: Applying the scientific method and statistical inference to trading signals*. John Wiley & Sons. [wiley.com](https://www.wiley.com/en-us/Evidence+Based+Technical+Analysis%3A+Applying+the+Scientific+Method+and+Statistical+Inference+to+Trading+Signals-p-9780470008744).
- Bailey, D. H., & López de Prado, M. (2014). *The deflated Sharpe ratio: Correcting for selection bias, backtest overfitting, and non-normality*. Journal of Portfolio Management, 40(5), 94–107. [doi.org/10.3905/jpm.2014.40.5.094](https://doi.org/10.3905/jpm.2014.40.5.094).
- Carver, R. (2015). *Systematic trading*. Harriman House. [qoppac.blogspot.com](https://qoppac.blogspot.com/p/systematic-trading-start-here.html).
- Carver, R. (2023). *Advanced futures trading strategies: 30 fully tested strategies for multiple trading styles and time frames*. Harriman House. [harriman-house.com](https://harriman-house.com/advancedfuturestradingstrategies).
- Chaudhuri, S. E., Burnham, T. C., & Lo, A. W. (2020). *An empirical evaluation of tax-loss-harvesting alpha*. Financial Analysts Journal, 76(3), 99–108. [doi.org/10.1080/0015198X.2020.1760064](https://doi.org/10.1080/0015198X.2020.1760064).
- Cong, L. W., Li, X., Tang, K., & Yang, Y. (2023). *Crypto wash trading*. Management Science, 69(11), 6427–6454. [doi.org/10.1287/mnsc.2021.02709](https://doi.org/10.1287/mnsc.2021.02709).
- DeMiguel, V., Garlappi, L., & Uppal, R. (2009). *Optimal versus naive diversification: How inefficient is the 1/N portfolio strategy?* Review of Financial Studies, 22(5), 1915–1953. [doi.org/10.1093/rfs/hhm075](https://doi.org/10.1093/rfs/hhm075).
- Falck, A., Rej, A., & Thesmar, D. (2022). *When do systematic strategies decay?* Quantitative Finance, 22(11), 1955–1969. [doi.org/10.1080/14697688.2022.2098810](https://doi.org/10.1080/14697688.2022.2098810).
- Gârleanu, N., & Pedersen, L. H. (2013). *Dynamic trading with predictable returns and transaction costs*. The Journal of Finance, 68(6), 2309–2340. [nber.org/papers/w15205](https://www.nber.org/papers/w15205).
- Harvey, C. R., & Liu, Y. (2015). *Backtesting*. Journal of Portfolio Management, 42(1), 13–28. [doi.org/10.3905/jpm.2015.42.1.013](https://doi.org/10.3905/jpm.2015.42.1.013).
- Huang, D., Li, J., Wang, L., & Zhou, G. (2020). *Time series momentum: Is it there?* Journal of Financial Economics, 135(3), 774–794. [doi.org/10.1016/j.jfineco.2019.08.004](https://doi.org/10.1016/j.jfineco.2019.08.004).
- Hurst, B., Ooi, Y. H., & Pedersen, L. H. (2017). *A century of evidence on trend-following investing*. Journal of Portfolio Management, 44(1), 15–29. [doi.org/10.3905/jpm.2017.44.1.015](https://doi.org/10.3905/jpm.2017.44.1.015).
- Ledoit, O., & Wolf, M. (2008). *Robust performance hypothesis testing with the Sharpe ratio*. Journal of Empirical Finance, 15(5), 850–859. [doi.org/10.1016/j.jempfin.2008.03.002](https://doi.org/10.1016/j.jempfin.2008.03.002).
- Liu, Y., Tsyvinski, A., & Wu, X. (2022). *Common risk factors in cryptocurrency*. Journal of Finance, 77(2), 1133–1177. [doi.org/10.1111/jofi.13119](https://doi.org/10.1111/jofi.13119).
- Lo, A. W. (2002). *The statistics of Sharpe ratios*. Financial Analysts Journal, 58(4), 36–52. [doi.org/10.2469/faj.v58.n4.2453](https://doi.org/10.2469/faj.v58.n4.2453).
- McLean, R. D., & Pontiff, J. (2016). *Does academic research destroy stock return predictability?* The Journal of Finance, 71(1), 5–32. [doi.org/10.1111/jofi.12365](https://doi.org/10.1111/jofi.12365).
- Moskowitz, T. J., Ooi, Y. H., & Pedersen, L. H. (2012). *Time series momentum*. Journal of Financial Economics, 104(2), 228–250. [doi.org/10.1016/j.jfineco.2011.11.003](https://doi.org/10.1016/j.jfineco.2011.11.003).
- Newey, W. K., & West, K. D. (1987). *A simple, positive semi-definite, heteroskedasticity and autocorrelation consistent covariance matrix*. Econometrica, 55(3), 703–708. [doi.org/10.2307/1913610](https://doi.org/10.2307/1913610).
- Novy-Marx, R., & Velikov, M. (2016). *A taxonomy of anomalies and their trading costs*. The Review of Financial Studies, 29(1), 104–147. [doi.org/10.1093/rfs/hhv063](https://doi.org/10.1093/rfs/hhv063).
- Politis, D. N., & Romano, J. P. (1992). *A circular block-resampling procedure for stationary data*. In R. LePage & L. Billard (Eds.), Exploring the limits of bootstrap (pp. 263–270). John Wiley & Sons. [stat.purdue.edu](https://www.stat.purdue.edu/research/technical-reports/1991).
- Romano, J. P., & Wolf, M. (2005). *Stepwise multiple testing as formalized data snooping*. Econometrica, 73(4), 1237–1282. [doi.org/10.1111/j.1468-0262.2005.00615.x](https://doi.org/10.1111/j.1468-0262.2005.00615.x).

## Appendices

### Reproduce

Coinbase Exchange daily bars (`BTC-USD`, `ETH-USD`) and FRED three-month Treasury bills (`DTB3`) reside on the project's Modal Volume. `scripts/backtest.py` caches them locally.

```bash
uv run python scripts/backtest.py crypto-range-breakout-channel --family
uv run python scripts/range_breakout_channel_study.py
uv run python scripts/paper_figures.py
```

The study script aborts if its simulated net daily returns differ from `backtests/crypto-range-breakout-channel.json` by more than $10^{-6}$ on any of the 4,089 days. It also aborts if the pure channel signal differs from the grammar policy on any bar, or if any run spans different dates. The paired circular-block bootstrap uses 30-day blocks, 5,000 replicates, and seed 0. The spell-preserving random-gate test uses 1,000 draws with seed 1 (seed 1 for bitcoin, seed 2 for ether), and the circular-shift test evaluates 100 evenly spaced shifts. No study run writes to the trial ledger.

### Calendar-year performance

**Table A1.** Calendar-year return, Sharpe ratio over bills, maximum drawdown, and mean exposure for the registered rule beside the 52% quarterly control, buy and hold, and the parent, net of costs, before tax. The final two columns show the full-sample Sharpe gap (`rule − bh` and `rule − control-qtr`) after omitting that calendar year.

| Year (days) | Rule return (Sharpe, DD, exp.) | 52% quarterly return (Sharpe) | Buy and hold return (Sharpe, DD) | Parent return | Omit-year `rule − bh` | Omit-year `rule − qtr` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2015 (90) | +30.5% (+3.41, 12%, 43%) | +40.9% (+3.56) | +78.5% (+3.86, 24%) | +12.7% | +0.131 | −0.033 |
| 2016 (366) | +33.7% (+1.27, 16%, 44%) | +21.8% (+0.77) | +45.7% (+0.95, 45%) | +49.5% | +0.106 | −0.079 |
| 2017 (365) | +1,508.6% (+3.61, 48%, 84%) | +1,249.6% (+4.05) | +3,185.6% (+3.81, 56%) | +1,616.0% | +0.072 | +0.002 |
| 2018 (365) | −34.1% (−0.84, 53%, 19%) | −47.9% (−1.24) | −79.4% (−1.17, 91%) | −26.0% | −0.022 | −0.158 |
| 2019 (365) | +52.6% (+1.00, 43%, 45%) | +32.4% (+0.85) | +39.6% (+0.79, 56%) | +89.5% | +0.098 | −0.073 |
| 2020 (366) | +112.1% (+1.54, 47%, 68%) | +158.8% (+2.17) | +373.1% (+2.30, 57%) | +93.2% | +0.199 | +0.013 |
| 2021 (365) | +146.3% (+1.59, 33%, 71%) | +96.1% (+1.54) | +225.0% (+1.73, 55%) | +26.8% | +0.134 | −0.071 |
| 2022 (365) | −42.2% (−1.42, 52%, 19%) | −33.9% (−1.04) | −66.7% (−1.02, 71%) | −23.6% | +0.073 | −0.063 |
| 2023 (365) | +47.1% (+1.08, 27%, 68%) | +61.3% (+1.89) | +108.4% (+1.76, 24%) | +31.2% | +0.146 | −0.019 |
| 2024 (366) | +12.5% (+0.37, 44%, 63%) | +45.7% (+1.23) | +70.7% (+1.12, 39%) | +15.5% | +0.175 | +0.008 |
| 2025 (365) | +19.3% (+0.57, 22%, 48%) | +4.9% (+0.17) | −8.9% (+0.04, 45%) | −26.7% | +0.075 | −0.086 |
| 2026 (346) | −10.8% (−0.43, 29%, 43%) | −21.4% (−0.98) | −48.5% (−1.07, 58%) | −11.3% | +0.053 | −0.096 |

### The models used

Gemini 4 Neon (High) ran the replication and empirical study, wrote this paper, and produced its figures from the strategy proposed and backtested in an earlier agent session. A separate fresh research subagent reviewed all citations and literature coverage before publication.

## Addenda

### 2026-12-16

**The verdict is now candidate, for its drawdown (#3118).** From protocol version 13 (#3118), a paper trade's maximum drawdown must be at most 50%, or at most 50% once vol-targeted to its benchmark's volatility. On the rerun of 16 December 2026, the rule's maximum drawdown is 60.6%. The rule is already less volatile than its benchmark, so vol-targeting does not scale it down, and the exemption does not apply. So its verdict is now *candidate*. Every other part of the verdict still passes.

### 2026-12-24

**The studentised test agrees with each interval (#4022).** The paper gives percentile intervals for its differences of Sharpe ratios, not the studentised bootstrap of Ledoit and Wolf (2008, [review](../../docs/literature/sharpe-ratio-difference-test.md)). We ran that test on the paper's own returns, with 4,999 draws in the same blocks. The study's rerun gives each published interval again. The two-sided p-value of the rule's pre-tax lead over buy and hold is 0.60, and after UK tax it is 0.95. Against `control-qtr` it is 0.75 before tax. Only the two comparisons that the paper names reject equal ratios: the inverted rule (0.005) and the no-drift twin (0.008). No conclusion changes. The p-values are in `rerun.jsonl`, and `scripts/studentised_gap.py` is the test.
