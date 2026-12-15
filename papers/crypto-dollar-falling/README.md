# Bitcoin and Ether Only After the Broad Dollar Falls: Does the Binary Gate Earn Its Protocol 11 Verdict?

Earlier macroeconomic work links a stronger U.S. dollar to tighter global bank leverage and weaker risk appetite. We evaluate a quarterly binary rule that holds bitcoin and ether in equal shares after the Federal Reserve's broad dollar index fell over 63 daily values, and holds Treasury bills otherwise. From October 2015 to December 2026, net of fees and estimated spreads, the rule grew 1 to 1,428 (91.2% a year). Its IID Sharpe ratio over bills is 1.48 (1.54 under Lo's autocorrelation adjustment), its maximum drawdown is 67.5%, and its mean gross exposure is 46.4%. Under protocol version 11, its after-tax Sharpe ratio beats the quarterly-reset benchmark by 0.0128 a day, earning the verdict "paper trade" despite negative mean daily excess (−0.000266). Because low-exposure rules can beat a full-size benchmark without timing skill, we compare the gate with an exposure-matched constant control (46.4% each quarter) and a volatility-matched constant control (68.9% each quarter). The exposure control grew 1 to 84 (Sharpe 1.17, drawdown 56.7%), and the volatility control grew 1 to 259 (Sharpe 1.15, drawdown 73.3%). Holding the coins only after the dollar rose lost 78% of capital (ending at 0.22, Sharpe −0.02, drawdown 98.4%). Across 45 quarters, full-size returns averaged +57.9% after a dollar fall versus +6.6% after a rise (Welch $t = 2.46$, circular-shift $p = 0.022$). Only 0.2% of 2,000 random binary gates and none of 44 shifted gates reach the rule's Sharpe ratio. Three caveats qualify this result. First, the circular-block bootstrap 95% interval for the +0.31 Sharpe gain over the exposure control spans −0.14 to +0.77 (8.4% at or below zero). Second, a one-day difference in modeled pre-2019 FRED publication lags flipped the borderline fourth quarter of 2018 (−40.9%) from open to closed, lifting ending wealth from 822 to 1,428 and cutting drawdown from 75.7% to 67.5%. Third, UK capital gains tax falls heavily on full exits, leaving the binary rule behind its half-size child in after-tax wealth (469 against 721) at an identical after-tax Sharpe ratio (1.30). Confirming the gate's gain over the exposure control in a paper trade requires roughly 63 years, so live trading can monitor execution and out-of-sample quarterly gaps rather than confirm the edge.

**Status:** Preprint. Work left: #1604 (a review of Avdjiev et al., 2019).

## Introduction

Bitcoin and ether generate no cash flows, carry high volatility, and attract leveraged risk-seeking investors. If global dollar credit conditions govern the marginal demand for speculative assets, then broad U.S. dollar moves may carry information about subsequent quarterly crypto returns. Research on the risk-taking channel of the exchange rate argues that a stronger dollar weakens foreign borrowers' balance sheets and restricts cross-border dollar lending by global banks (Avdjiev et al., 2019). That literature studies banking flows, covered interest parity deviations, and bank equity prices rather than digital assets. Whether a quarterly dollar filter separates strong crypto quarters from weak ones by enough to justify a trading rule remains an empirical question.

This paper evaluates [`crypto-dollar-falling`](https://open-familyoffice.com/strategies/crypto-dollar-falling.html), the parent strategy of a four-trial family in this repository's registry. At the start of each calendar quarter, the rule holds bitcoin (`BTC-USD`) and ether (`ETH-USD`) in equal shares if the Federal Reserve's nominal broad dollar index (`DTWEXBGS`) fell over its last 63 daily values, and holds three-month Treasury bills otherwise. Under earlier evaluation protocols, the rule received the verdict "candidate" because holding bills for over half of the sample produced a negative mean daily return relative to a fully invested benchmark. Protocol version 11 changed the evaluator's excess-return gate to compare Sharpe ratios over bills after costs and tax rather than arithmetic means. That change moved `crypto-dollar-falling` to the verdict "paper trade", which permits forward evaluation on live data with no capital at risk. By the repository's rule, every unit with that verdict receives a paper stating its claim, mechanism, evidence, failure modes, and paper-trading criteria.

Comparing a binary all-or-bills rule against a fully invested benchmark raises two confounds. First, because the rule carries a mean gross exposure of only 46.4%, any drawdown reduction or risk-adjusted lead must be separated from passive exposure scaling and quarterly rebalancing. Second, a binary rule switching between 0% and 100% exposure carries roughly $\sqrt{2}$ times the realised volatility of a constant 46.4% allocation, and triggers full capital-gains realizations on every exit under UK tax rules. Our central question is whether the binary dollar gate adds value at matched exposure and matched volatility, and how sensitive its verdict is to pre-vintage dating, UK taxation, and family multiple testing.

Our contributions are:

- An exact replication of the recorded backtest across all 4,090 daily periods (October 2015 to December 2026) and its quarterly-reset benchmark, matching the stored record within $10^{-6}$ on every day.
- Matched-exposure (46.4% flat) and matched-volatility (68.9% flat) controls built from the rule's own quarterly book, paired with circular-block bootstrap intervals, wealth attribution, and an inverted-gate test.
- Quarter-by-quarter return splits, permutation tests, circular-shift tests, leave-one-quarter-out jackknife bounds, and a vintage-dating audit of how one borderline quarter (`2018Q4`) flipped under the weekday-lag FRED model.
- A placebo distribution of 2,000 random binary gates with 24 bill quarters and all 44 circular-shifted gates, evaluated under both current and pre-revision dating.
- A full-family comparison across all four trials, an off-state sizing diagnostic from 0% to 100%, UK after-tax accounting, factor regressions, and paper-trading duration bounds.

This paper bears on research question 13 in [`docs/research-questions.md`](../../docs/research-questions.md), which examines what strategies earning the verdict "paper trade" show and how far each result holds up.

## Related work

The economic mechanism builds on Avdjiev et al. (2019), who propose that the U.S. dollar acts as a global barometer of bank leverage and risk-taking capacity. When the dollar appreciates, non-U.S. borrowers holding dollar-denominated debt face weaker balance sheets, cross-border dollar bank lending slows, and covered interest parity deviations widen. Their empirical evidence covers international banking flows, the cross-currency basis, and global bank equity returns from 2002 to 2015. Our summary follows their July 2017 working paper while a full review of the published article remains open as `#1604`. Extending that banking-channel hypothesis to a quarterly binary rule on bitcoin and ether is this repository's own step, not a claim tested by Avdjiev et al. (2019). Gârleanu and Pedersen (2011, [review](../../docs/literature/margin-based-asset-pricing.md)) develop a margin-based model in which tighter funding constraints raise required returns on high-margin assets. Leveraged cryptoasset holders face similar funding pressures, although we do not measure crypto margin borrowing or bank balance sheets directly.

Using the dollar's trailing 63-value change to set next-quarter exposure presupposes persistence in exchange-rate moves over multi-month horizons. Moskowitz et al. (2012, [review](../../docs/literature/time-series-momentum.md)) report time-series momentum across 58 futures markets, including major currencies, where past 12-month returns forecast subsequent monthly returns. Huang et al. (2020, [review](../../docs/literature/time-series-momentum-is-it-there.md)) challenge that evidence, finding weak asset-by-asset predictability and showing that a static historical-mean rule matches time-series momentum. That critique directly parallels our constant-exposure control test, which separates genuine timing from a passive positive drift. Menkhoff et al. (2012, [review](../../docs/literature/currency-momentum.md)) study cross-sectional currency momentum by ranking currencies against one another, which speaks to dollar-neutral spreads rather than the broad dollar index alone. Our circular-shift tests preserve the empirical run lengths of dollar rises and falls, so our timing inference does not assume quarter-to-quarter independence.

Cryptoasset pricing involves native risk factors that equity models do not span. Liu et al. (2022, [review](../../docs/literature/crypto-risk-factors.md)) show that three crypto factors—market, size, and momentum—price the cross-section of weekly cryptocurrency returns. Because the harness records equity regressions rather than crypto factors, we report Fama–French and Carhart loadings only to measure stock-market co-movement. Selecting bitcoin and ether in 2026 also introduces ex-post winner selection. Ammann et al. (2022, [review](../../docs/literature/crypto-survivorship-bias.md)) report that roughly one-third of cryptocurrencies traded from 2014 to 2021 delisted, mostly at a total loss, inflating equal-weighted survivor returns by 62% a year. Bitcoin and ether were already the largest coins by market value through most of our span, so the bias here is hindsight selection of the two winners rather than missing delistings.

Within this repository, this paper complements [Half Size in Bitcoin and Ether After the Dollar Rises](../crypto-dollar-rising-half/README.md), which studies `crypto-dollar-rising-half`, the third trial of the same family. That study examined the 4,086-day record before the weekday-lag FRED dating fix (`#2321`), the listing-date benchmark (`#1422`), Lo's autocorrelation-adjusted annualisation (protocol 9), and the Sharpe-difference excess test (protocol 11). Here we study the parent binary rule under protocol 11, quantify the exact effect of the `#2321` vintage flip on `2018Q4`, and add a volatility-matched control and explicit UK after-tax comparison. Two earlier crypto studies shaped our controls. [A Trend Condition That Random Gates Match](../crypto-vol-managed-trend/README.md) showed that random gates matched a 90-day trend filter 36% of the time. [A Bubble Cap on Bitcoin and Ether That Closed Twice and Cost Money](../crypto-mayer-multiple/README.md) showed that a "paper trade" verdict can stem from quarterly rebalancing against daily $1/N$ rather than from a signal. DeMiguel et al. (2009, [review](../../docs/literature/optimal-versus-naive-diversification.md)) motivate reporting naive $1/N$ alongside equal-weighted rules.

Our statistical inference follows the repository's standard econometric references. Multiple-testing protection uses the deflated Sharpe ratio of Bailey and López de Prado (2014, [review](../../docs/literature/deflated-sharpe-ratio.md)), the AR(1)-adjusted probabilistic and deflated Sharpe ratio framework of López de Prado et al. (2026, [review](../../docs/literature/how-to-use-the-sharpe-ratio.md)), and the StepM test of Romano and Wolf (2005, [review](../../docs/literature/stepwise-multiple-testing.md)). Harvey and Liu (2015, [review](../../docs/literature/backtesting-haircut-sharpe.md)) show that the effective trial count $N$ is a judgement and that no historical backtest is truly out of sample because researchers know past market episodes. Applying that insight here means the family's four trials do not capture uncounted informal screening across other macroeconomic indicators. Sharpe standard errors and autocorrelation-adjusted annualisation follow Lo (2002, [review](../../docs/literature/statistics-of-sharpe-ratios.md)), and probabilistic Sharpe ratios originate in Bailey and López de Prado (2012, [review](../../docs/literature/sharpe-ratio-efficient-frontier.md)). Paired Sharpe difference intervals use the circular block bootstrap of Politis and Romano (1992, [review](../../docs/literature/circular-block-bootstrap.md)). Ledoit and Wolf (2008, [review](../../docs/literature/sharpe-ratio-difference-test.md)) recommend studentized circular-block bootstrap intervals under fat tails and serial dependence, so our non-studentized percentile intervals should be read as an approximation that may be narrower. Spread estimation uses the Close-High-Low (CHL) estimator of Abdi and Ranaldo (2017, [review](../../docs/literature/abdi-ranaldo-chl-spread.md)), after-tax sensitivity connects to [Does Tax Change Which Strategy Is Best?](../after-tax-ranking/README.md), and paper-trading horizons follow [How Long Must a Paper Trade Run?](../paper-trading-length/README.md).

## Method

**Terms and estimators.** A period's *excess return* is the strategy's net daily return $r_t$ minus the daily return on three-month U.S. Treasury bills $r_{f,t}$ from FRED series `DTB3`. Because crypto markets trade every calendar day, $q = 365$ daily periods form one year. The per-period *Sharpe ratio over bills* is $\widehat{\mathrm{SR}} = \bar{e} / \hat{\sigma}_e$, where $e_t = r_t - r_{f,t}$. Its IID annualised value is $\widehat{\mathrm{SR}}_{\text{IID}} = \sqrt{365}\,\widehat{\mathrm{SR}}$, with Lo's (2002) normal-IID standard error $\sqrt{365\,(1 + \widehat{\mathrm{SR}}^2/2)/T}$. Under protocol version 9, the harness reports Lo's (2002) autocorrelation-adjusted annualised Sharpe ratio using the AR(1) time-aggregation factor:

$$
\widehat{\mathrm{SR}}_{\text{Lo}} = \eta(q, \hat{\rho}_1)\,\widehat{\mathrm{SR}}, \qquad \eta(q, \rho) = \frac{q}{\sqrt{q + \frac{2\rho}{1 - \rho}\left(q - \frac{1 - \rho^q}{1 - \rho}\right)}},
$$

where $\hat{\rho}_1$ is the sample lag-1 autocorrelation of daily excess returns. Negative serial correlation ($\hat{\rho}_1 < 0$) lifts $\eta(q, \hat{\rho}_1)$ above $\sqrt{q}$. Because `crypto-dollar-falling` shows mild negative lag-1 autocorrelation ($\hat{\rho}_1 = -0.0368$), we report both $\widehat{\mathrm{SR}}_{\text{IID}}$ (matching `crypto-dollar-rising-half` and bootstrap differences) and $\widehat{\mathrm{SR}}_{\text{Lo}}$ (matching the recorded backtest). The *Sortino ratio* divides mean daily excess return by downside deviation below zero, scaled by $\sqrt{365}$. The *maximum drawdown* is the largest peak-to-trough percentage fall in compounded wealth, and *CVaR* (5%) is the mean of the worst 5% of daily returns. *Gross exposure* is the daily sum of absolute risky asset weights, and *time in market* is the share of days with positive risky weight. *Turnover* is the mean daily sum of absolute weight changes, and *capital efficiency* is mean excess profit over mean locked capital.

Under protocol version 11, the repository's evaluator assigns one of three verdicts: *rejected*, *candidate*, or *paper trade*. A *paper trade* runs forward on live data with no money at risk. Earning *paper trade* requires four gating tests. First, the harness must catch a planted *look-ahead oracle* (testing for *look-ahead bias*, the use of data not yet public at decision time). Second, the *deflated Sharpe ratio* (DSR) must reach at least 0.95. The *probabilistic Sharpe ratio* (PSR) gives the probability that the true Sharpe ratio exceeds a benchmark threshold (Bailey & López de Prado, 2012). The DSR evaluates PSR against the expected maximum of $N$ null trials to guard against *data snooping* (Bailey & López de Prado, 2014), using the AR(1) non-normal variance of López de Prado et al. (2026). Third, StepM must reject zero alpha at a 10% family-wise error rate (Romano & Wolf, 2005). Fourth, the rule's per-period Sharpe ratio over bills must exceed the benchmark's after costs and UK tax. *Survivorship bias* arises when delisted assets drop from historical data. *In-sample* data precede the end of a source's empirical sample, whereas *out-of-sample* data arrive later.

**Market, venue, horizon, and datasets.** The strategy trades daily closes of `BTC-USD` and `ETH-USD` on Coinbase Exchange, a regulated venue holding New York's BitLicense. Cong et al. (2023, [review](../../docs/literature/crypto-wash-trading.md)) find no evidence of wash trading on regulated crypto exchanges in 2019. The macro signal comes from FRED's nominal broad U.S. dollar index (`DTWEXBGS`), published on U.S. business days. Idle cash earns FRED's `DTB3` three-month Treasury bill rate. The recorded backtest (`backtests/crypto-dollar-falling.json`, run 13 December 2026) spans 2 October 2015 to 12 December 2026: 4,090 daily periods covering 45 calendar quarters (`2015Q4` through `2026Q4` in progress). Because `ETH-USD` closes on Coinbase start in May 2016, the rule holds `BTC-USD` alone in its first three quarters (`2015Q4`–`2016Q2`) and both coins equally from `2016Q3` onward.

**The exact trading rule.** At the first daily bar $t_k$ of each calendar quarter $k \in \{1, \dots, 45\}$, the rule computes the trailing 63-value return of `DTWEXBGS` using only values visible at $t_k$:

$$
\Delta_{63}(t_k) = \frac{D_{t_k}}{D_{t_k - 63}} - 1, \qquad w_{i,t_k} = \frac{\mathbf{1}\{\Delta_{63}(t_k) < 0\}}{|L(t_k)|},
$$

where $D_{t_k}$ is the latest visible dollar index observation, $D_{t_k - 63}$ is the observation 63 business-day values earlier, and $L(t_k)$ is the set of listed coins (`BTC-USD`, plus `ETH-USD` once listed). When the gate closes ($\Delta_{63}(t_k) \ge 0$), the entire book sits in three-month bills. Between quarterly decisions, weights drift with market prices. The thesis fixed the 63-value window (one quarter of business days) and zero threshold before the initial backtest without a parameter sweep.

**Family, trials, and source split.** The `crypto-dollar-falling` family holds four registered trials: `crypto-dollar-falling` (this binary rule), `crypto-dollar-falling-or-trend` (adds a 90-day per-coin trend override), `crypto-dollar-rising-half` (cuts to 50% rather than 0% after a dollar rise), and `crypto-dollar-rising-year` (exits to bills only when the dollar rose over both 63 and 252 values). The recorded DSR therefore deflates against $N = 4$ trials. Because no published source tests this rule on cryptoassets, the strategy specification names no `source`, and the harness applies no out-of-sample split. All 45 quarters are in-sample for the family. Although Avdjiev et al. (2019) ends in 2015—before our sample—the author proposing the strategy in December 2026 knew the historical dollar rallies of 2018 and 2022. We split the record descriptively at 1 January 2020 into 17 early quarters (`2015–2019`) and 28 later quarters (`2020–2026`).

**Costs, benchmark, and UK tax.** Every fill pays Coinbase Advanced taker fees plus half of a monthly proportional bid-ask spread estimated via the Close-High-Low (CHL) estimator of Abdi and Ranaldo (2017), subject to volume participation caps. Abdi and Ranaldo (2017) test CHL on daily U.S. stocks and note that quoted spreads remain preferable when available. Under protocol 11, the harness's primary benchmark is `reset (quarterly)`: an equal-weight quarterly-reset book of `BTC-USD` and `ETH-USD` that buys `ETH-USD` at its first listing close in May 2016 with an equal share of the book. The harness also reports daily-reset `1/N` and `BTC-USD` buy and hold. For its excess test, the harness applies the United Kingdom individual tax regime (`uk`), taxing realised capital gains on exits while leaving unrealised open positions untaxed at the sample end.

**Replication, controls, and statistical tests.** The script `scripts/dollar_falling_study.py` loads the shared local store as of the recorded run timestamp (`2026-12-13T14:02:22Z`) and runs the harness's own simulation, benchmark generator, and UK tax engine. Both the simulated rule and simulated benchmark match `backtests/crypto-dollar-falling.json` within $10^{-6}$ on all 4,090 days. At each quarter start, we record the full-size equal-weight book of listed coins and simulate alternative quarterly sizing policies on the identical book and cost model, without recording any run as a new family trial:

- *Exposure-matched control*: constant 46.4% target size each quarter (matching the rule's mean gross exposure, with realised exposure drifting to 48.8% as coins rise intra-quarter).
- *Volatility-matched control*: constant 68.9% target size each quarter (calibrated to the ratio of rule to full-size daily standard deviations, giving 53.4% realised volatility against the rule's 51.1% and 70.6% mean exposure).
- *Full-size quarterly book*: 100% each quarter (identical to the rule's open quarters, adding `ETH-USD` at `2016Q3` rather than mid-quarter in May 2016).
- *Sibling half-size gate*: 50% after a dollar rise and 100% after a fall (`crypto-dollar-rising-half`).
- *Inverted binary gate*: 100% after a dollar rise and 0% after a fall.
- *Pre-`#2321` gate*: identical to the rule except flipping `2018Q4` back from closed to open, isolating the weekday-lag pre-vintage FRED dating change.

Paired Sharpe ratio differences use a circular block bootstrap (Politis & Romano, 1992) with 30-day blocks, 5,000 replicates, and seed 0, resampling identical days across both series. Quarterly return gaps are tested by Welch's $t$, 2,000 random permutations of the 24 rose labels (seed 0), all 44 circular shifts (preserving consecutive dollar regimes), and leave-one-quarter-out jackknife bounds. Full-harness placebo runs evaluate 2,000 random binary gates (seed 1) and all 44 circular-shifted binary gates with exactly 24 bill quarters.

**Figures.** Figure 1 is animated: it reveals the 45 quarterly returns year by year before drawing both state means and marking `2018Q4`, because the argument tracks how the separation between dollar-fall and dollar-rise quarters accumulates across cycles. Figures 2 through 4 are static.

## Did the coins earn more after the dollar fell?

Cryptoasset returns were substantially higher in quarters following a falling broad dollar than in quarters following a rising broad dollar. Figure 1 shows the net return of the full-size bitcoin-and-ether book across all 45 calendar quarters. In the 21 quarters after the dollar fell (when `crypto-dollar-falling` held 100% coins), the full-size book returned a mean of +57.9% and a median of +46.5%. In the 24 quarters after the dollar rose (when the rule held bills), the book returned a mean of +6.6% and a median of −8.7%. The gap between state means is 51.2 percentage points a quarter, with a Welch $t$-statistic of 2.46.

![Figure 1. Quarterly full-size returns of bitcoin and ether after the dollar fell (+58% mean, +47% median) versus after it rose (+7% mean, −9% median).](media/quarters.svg)

**Figure 1.** Each quarter's net return on the full-size bitcoin-and-ether book, plotted on a log scale of growth from `2015Q4` to `2026Q4`. Filled dots mark the 21 quarters after a dollar fall (held at 100%), and open rings mark the 24 quarters after a dollar rise (held in bills). Horizontal lines show group means, and the callout marks `2018Q4`, which flipped under `#2321`. The animation builds year by year and rests on the complete frame.

Non-parametric tests indicate that this quarterly separation is unlikely under random alignment, even after preserving serial persistence in dollar moves. Across 2,000 random permutations of the 24 dollar-rose labels, only 1.1% ($p = 0.011$) produce a mean gap as large as 51.2 percentage points. Because dollar regimes cluster in multi-quarter streaks—most notably five consecutive rises from `2021Q4` through `2022Q4`—random permutations break autocorrelation. Shifting the entire binary sequence circularly by 1 to 44 quarters keeps every streak intact. None of the 44 non-trivial shifts matches the observed gap, giving an exact circular-shift $p$-value of 0.022 (1 of 45 alignments including the observed order). Leaving out each quarter in turn keeps the gap between 40.9 percentage points (without `2017Q2`, +264.8% after a fall) and 62.3 percentage points (without `2017Q1`, +261.3% after a rise, the single largest miss against the gate).

Inspecting pre-2019 macro vintages reveals a key sensitivity. Before February 2019, ALFRED holds no real-time vintages for `DTWEXBGS`, so the harness estimates historical publication dates from post-2019 lags. Before `#2321` (which switched from a single median lag to per-weekday lags), `2018Q4` registered as a dollar fall, as documented in [Half Size in Bitcoin and Ether After the Dollar Rises](../crypto-dollar-rising-half/README.md). Under `#2321`, on Monday 1 October 2018 the latest visible observation is Friday 21 September 2018 (level 111.999, estimated known 25 September), compared with 26 June 2018 (111.7475). That yields a 63-value return of +0.23% and closes the gate into bills. The next observation—Monday 24 September 2018 (112.0224, estimated known 2 October under `#2321`, one day after the decision)—compared with 27 June 2018 (112.3315) gives −0.28%, which opens the gate. Because crypto fell −40.9% during `2018Q4`, that one-day modeled lag decides whether the binary rule absorbed or sidestepped a severe crash. Flipping `2018Q4` back to open reduces the quarterly mean gap from 51.2 to 44.7 percentage points (22 fell at +53.4% vs 23 rose at +8.7%, Welch $t = 2.12$, permutation $p = 0.023$, shift $p = 0.044$). The separation stays positive and below the 5% shift threshold either way, yet 6.6 percentage points of the headline gap rest on an estimated pre-ALFRED publication lag.

## Does the binary gate add value at the same exposure and at the same risk?

Yes: the binary dollar gate outperforms both passive exposure matching and passive volatility matching in compounded wealth and Sharpe ratio, although paired bootstrap intervals remain wide. Table 1 compares `crypto-dollar-falling` against its exposure-matched control, volatility-matched control, full-size book, recorded benchmark, half-size child, inverted binary gate, pre-`#2321` variant, daily `1/N`, and bitcoin buy and hold.

**Table 1.** Full-span performance net of costs and before tax (2 October 2015 to 12 December 2026, 4,090 days). Both IID ($\sqrt{365}$) and Lo ($\eta(365, \hat{\rho}_1)$) annualised Sharpe ratios over bills appear beside the 0.30 IID standard error shared by every row.

| Run | Growth of 1 | A year | Volatility | Sharpe (IID) | Sharpe (Lo) | Sortino | Max drawdown | Mean exposure |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| The rule (`crypto-dollar-falling`) | 1,428 | 91.2% | 51.1% | 1.48 | 1.54 | 2.40 | 67.5% | 46.4% |
| Exposure control (46.4% flat) | 84 | 48.6% | 38.1% | 1.17 | 1.21 | 1.86 | 56.7% | 48.8% |
| Volatility control (68.9% flat) | 259 | 64.2% | 53.4% | 1.15 | 1.20 | 1.79 | 73.3% | 70.6% |
| Full-size quarterly book (100%) | 561 | 75.9% | 74.1% | 1.11 | 1.16 | 1.69 | 88.0% | 99.9% |
| Recorded benchmark (`reset`, listing) | 445 | 72.3% | 74.3% | 1.08 | 1.14 | 1.64 | 88.0% | 99.9% |
| Child (`crypto-dollar-rising-half`) | 1,659 | 93.8% | 58.1% | 1.39 | 1.45 | 2.21 | 66.6% | 73.1% |
| Pre-`#2321` gate (`2018Q4` open) | 822 | 82.0% | 53.0% | 1.36 | 1.41 | 2.16 | 75.7% | 48.6% |
| Inverted binary gate (100% after rise) | 0.2 | −12.6% | 53.8% | −0.02 | −0.02 | 0.03 | 98.4% | 53.6% |
| Daily `1/N` benchmark | 186 | 59.4% | 72.9% | 0.98 | 1.04 | 1.48 | 88.7% | 99.9% |
| Bitcoin bought and held | 197 | 60.3% | 66.9% | 1.01 | 1.05 | 1.55 | 83.8% | 100.0% |

Comparing the two constant controls resolves a subtlety about binary timing. At the rule's own 46.4% mean exposure, the exposure control has a Sharpe ratio of 1.17 (Lo 1.21) and grows 1 to only 84—one-seventeenth of the rule's 1,428. However, its realised volatility is only 38.1% (against the rule's 51.1%) and its maximum drawdown is 56.7%, which is 10.8 percentage points *shallower* than the rule's 67.5%. A binary rule alternating between 0% and 100% exposure carries roughly $\sqrt{0.464} \approx 0.68$ of full-size volatility rather than $0.464$, and absorbs full-size losses whenever crypto drops during an open quarter. Once we match realised volatility with a flat 68.9% quarterly allocation (53.4% realised volatility), the volatility control grows 1 to 259 (Sharpe 1.15, Lo 1.20) and suffers a 73.3% maximum drawdown. At matched risk, the binary gate delivers 5.5 times the ending wealth, a +0.33 higher IID Sharpe ratio, and a 5.8-point smaller drawdown.

Figure 2 traces cumulative wealth for the rule, both controls, the recorded benchmark, and the inverted gate. The contrast with the inverted gate is stark. Holding bitcoin and ether solely in the 24 quarters after the dollar rose—53.6% mean exposure across an 11-year secular boom in which the benchmark grew 445-fold—loses 78% of initial capital (ending at 0.22, −12.6% a year) with a 98.4% drawdown. Meanwhile, `crypto-dollar-falling` pulls ahead during the 2018 bear market, preserves capital across all four quarters of 2022 while the benchmark collapses, and advances during the easing-dollar rallies of 2020–2021 and 2023–2025.

![Figure 2. Weekly log-scale growth of 1 from October 2015 to December 2026: the rule ends at 1,428×, benchmark at 445×, volatility control at 259×, exposure control at 84×, and inverted gate at 0.2×.](media/growth.svg)

**Figure 2.** Weekly compounded growth of 1, net of costs and before tax, on a log scale from October 2015 to December 2026. The exposure control holds 46.4% every quarter (solid), the volatility control holds 68.9% every quarter (dashed), and the inverted gate holds 100% only after dollar rises (grey dashed).

Formal paired inference tempers the point estimates. Table 2 reports 30-day circular-block bootstrap intervals (5,000 replicates, seed 0) for the IID Sharpe difference between `crypto-dollar-falling` and each comparator. Against the exposure control, the +0.31 Sharpe gain has a 95% interval from −0.14 to +0.77, with 8.4% of replicates at or below zero. Against the volatility control (+0.33, interval −0.13 to +0.81) and recorded benchmark (+0.41, interval −0.08 to +0.92), 8.4% and 5.7% of replicates fall at or below zero. These intervals are wider than those of `crypto-dollar-rising-half` against its control (3.2% at or below zero) because sitting in bills 53% of the time lowers daily correlation with an always-invested control (benchmark beta 0.47). Against the inverted gate, the gap is +1.51 (95% interval +0.58 to +2.45, 0.04% at or below zero). Against `crypto-dollar-rising-half` (+0.09, interval −0.20 to +0.40, 28.0% at or below zero) and the pre-`#2321` gate (+0.13, interval −0.03 to +0.41, 10.6% at or below zero), the sample cannot separate the variants statistically.

**Table 2.** Paired circular-block bootstrap (30-day blocks, 5,000 draws, seed 0) for the rule's IID Sharpe ratio over bills minus each comparator's, and the ratio of ending pre-tax wealth.

| Against | Sharpe difference | 2.5% | 97.5% | Replicates $\le 0$ | Ratio of ending wealth |
| --- | ---: | ---: | ---: | ---: | ---: |
| Exposure control (46.4% flat) | +0.31 | −0.14 | +0.77 | 8.4% | 16.91 |
| Volatility control (68.9% flat) | +0.33 | −0.13 | +0.81 | 8.4% | 5.52 |
| Full-size quarterly book | +0.38 | −0.10 | +0.89 | 7.1% | 2.55 |
| Recorded benchmark (`reset`) | +0.41 | −0.08 | +0.92 | 5.7% | 3.21 |
| Child (`crypto-dollar-rising-half`) | +0.09 | −0.20 | +0.40 | 28.0% | 0.86 |
| Pre-`#2321` gate (`2018Q4` open) | +0.13 | −0.03 | +0.41 | 10.6% | 1.74 |
| Inverted binary gate | +1.51 | +0.58 | +2.45 | 0.04% | 6,478 |
| Daily `1/N` benchmark | +0.51 | +0.02 | +1.02 | 2.1% | 7.68 |
| Bitcoin bought and held | +0.48 | −0.04 | +1.01 | 3.5% | 7.23 |

Decomposing ending wealth clarifies how much of the headline multiple comes from timing rather than book construction (Table 3). Against the recorded quarterly-reset benchmark, the rule's 3.21 wealth ratio splits into three multiplicative steps. The dollar gate contributes 16.91 (rule over exposure control). Holding 46.4% exposure instead of 100% in a high-drift asset contributes 0.15 (exposure control over full-size book). Entering `ETH-USD` at the start of `2016Q3` rather than at its May 2016 listing peak contributes 1.26 (full-size book over recorded benchmark). Against bitcoin alone (7.23 total), adding ether and resetting quarterly contributes 2.84. Unlike `crypto-mayer-multiple`, where book design supplied the entire advantage, here the dollar gate is by far the dominant positive contributor.

**Table 3.** Multiplicative attribution of ending pre-tax wealth over the recorded benchmark and over bitcoin bought and held. Steps multiply to the total ratio.

| Decomposition | Step | First run | Second run | Log wealth gap | Wealth ratio |
| --- | --- | --- | --- | ---: | ---: |
| Versus benchmark | The gate | Rule | Exposure control | +2.83 | 16.91 |
| Versus benchmark | The exposure | Exposure control | Full-size book | −1.89 | 0.15 |
| Versus benchmark | Listing date | Full-size book | Recorded benchmark | +0.23 | 1.26 |
| Versus benchmark | Total | Rule | Recorded benchmark | +1.17 | 3.21 |
| Versus bitcoin | The book | Full-size book | Bitcoin | +1.04 | 2.84 |
| Versus bitcoin | Total | Rule | Bitcoin | +1.98 | 7.23 |

## Could a random binary gate have matched it?

Random binary timing almost never matches `crypto-dollar-falling`. Figure 3 plots the IID Sharpe ratios of 2,000 random binary gates (seed 1) holding bills in exactly 24 randomly chosen quarters and 100% coins in 21 quarters, alongside all 44 circular-shifted versions of the rule's own regime sequence. Random binary gates have a median Sharpe ratio of 0.70—far below the exposure-matched constant control's 1.17—and a 95th percentile of 1.17. Switching randomly between 0% and 100% injects timing volatility without improving expected return, penalising compounding relative to a steady 46.4% position.

![Figure 3. Of 2,000 random binary gates with 24 bill quarters, 0.2% reach the rule's 1.48 Sharpe ratio and 0.7% reach the pre-#2321 gate's 1.36, while 0 of 44 circular-shifted gates reach either.](media/placebo.svg)

**Figure 3.** Histogram of IID Sharpe ratios over bills for 2,000 random binary gates with 24 bill quarters and 21 coin quarters (seed 1). Grey ticks below the axis mark all 44 circular shifts of the observed dollar sequence. The solid blue line marks the rule (1.48) and the dashed green line marks the pre-`#2321` variant (1.36).

Only 4 of 2,000 random gates (0.2%) reach the rule's 1.48 IID Sharpe ratio, and only 2 of 2,000 (0.1%) match its 16.9× wealth ratio over the exposure control. None of the 44 circular-shifted gates reaches it, with the highest shifted gate at 1.21. Crucially, this conclusion survives the `2018Q4` vintage sensitivity. Under the pre-`#2321` gate (Sharpe 1.36), only 0.7% of random gates (14 of 2,000) and 0 of 44 circular-shifted gates match its Sharpe ratio. The harness's shared-pool candidate test agrees. During its 1,912 active in-market days, the rule earns +0.451% a day (in-market daily Sharpe 0.1159, in-market PSR 1.000), sitting at the 99.5th percentile of the exposure-matched null ($p = 0.006$). Random-gate tests condition on the fixed count of closed quarters and do not penalise choosing the dollar index among other macro series, a limitation addressed by the DSR and discussed below.

## How do off-state sizing, family trials, and sub-periods behave?

Evaluating the binary choice alongside alternative off-state sizes, both halves of the sample, and the rest of its four-trial family clarifies where `crypto-dollar-falling` sits on the risk-return frontier. Figure 4 reports a diagnostic sweep of the off-state size from 0.0 (this rule) through 0.25, 0.50 (`crypto-dollar-rising-half`), 0.75, and 1.00 (no gate), paired with flat books at each gated run's mean exposure. These five settings are a diagnostic rather than registered trials. On the left panel, the gated IID Sharpe ratio sits at 1.48 at size 0.0 and 1.49 at size 0.25. It then declines to 1.39 at size 0.50 and 1.26 at size 0.75, meeting the flat book at 1.11 at size 1.00. On the right panel, maximum drawdown behaves non-monotonically relative to the flat control. At size 0.0, the binary rule's 67.5% drawdown exceeds its flat 46.4% control's 56.7%, whereas from sizes 0.25 to 0.75 the gated rule achieves *smaller* drawdowns than its flat control (66.6% against 75.8% at size 0.50). Moving from 0.50 down to 0.0 gains +0.09 in pre-tax IID Sharpe ratio and cuts volatility from 58.1% to 51.1%. At the same time, it gives up 2.6 percentage points of annual compounding (91.2% against 93.8%) and leaves maximum drawdown nearly unchanged (67.5% against 66.6%).

![Figure 4. Diagnostic sweep of off-state size (0 to 1) against exposure-matched flat books: IID Sharpe ratio (left) and maximum drawdown (right).](media/sizes.svg)

**Figure 4.** Diagnostic sweep across off-state sizes after a dollar rise, from 0.0 (`crypto-dollar-falling`, larger dot) to 1.0 (no gate), paired with flat constant-size runs at each gated run's mean exposure. Left: IID Sharpe ratio over bills. Right: maximum drawdown (%).

Splitting the sample at 1 January 2020 shows that the gate's advantage appears in both eras rather than resting on 2017 alone (Table 4). During `2015–2019` (7 fell, 10 rose), full-size quarterly returns averaged +100.1% after a fall against +18.0% after a rise (gap 82.0 points, Welch $t = 1.76$, permutation $p = 0.059$). The rule achieved a 1.99 IID Sharpe ratio and 50.8% drawdown, versus 1.61 (56.7% drawdown) for the exposure control, 1.59 (73.3% drawdown) for the volatility control, and 1.47 (88.0% drawdown) for the benchmark. Even with `2018Q4` open (`pre-2321`), the early-half Sharpe ratio (1.66) edged out both controls. During `2020–2026` (14 fell, 14 rose), full-size quarterly returns averaged +36.8% after a fall against −1.5% after a rise (gap 38.3 points, Welch $t = 2.27$, permutation $p = 0.016$). The rule delivered a 1.14 IID Sharpe ratio (Lo 1.23) against 0.84 for the exposure control, 0.83 for the volatility control, and 0.79 for the benchmark. In the second half, however, the rule's drawdown (67.5%) exceeded the volatility control's (58.6%) because the 2025–2026 crypto drawdown fell inside active quarters.

**Table 4.** Sub-period performance net of costs and before tax across `2015–2019` (17 quarters) and `2020–2026` (28 quarters).

| Span | Run | A year | Volatility | Sharpe (IID) | Sharpe (Lo) | Max drawdown |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 2015–2019 | The rule | 160.0% | 54.8% | 1.99 | 1.96 | 50.8% |
| 2015–2019 | Exposure control | 87.8% | 44.6% | 1.61 | 1.59 | 56.7% |
| 2015–2019 | Volatility control | 122.6% | 61.1% | 1.59 | 1.60 | 73.3% |
| 2015–2019 | Recorded benchmark | 143.6% | 83.4% | 1.47 | 1.51 | 88.0% |
| 2015–2019 | Pre-`#2321` gate | 128.6% | 59.5% | 1.66 | 1.67 | 75.7% |
| 2020–2026 | The rule | 58.5% | 48.7% | 1.14 | 1.23 | 67.5% |
| 2020–2026 | Exposure control | 28.7% | 33.5% | 0.84 | 0.90 | 42.6% |
| 2020–2026 | Volatility control | 36.3% | 48.1% | 0.83 | 0.89 | 58.6% |
| 2020–2026 | Recorded benchmark | 39.4% | 68.1% | 0.79 | 0.86 | 76.5% |
| 2020–2026 | Child (`rising-half`) | 54.1% | 54.1% | 1.02 | 1.11 | 66.6% |

Table 5 sets `crypto-dollar-falling` beside the other three recorded trials in its family. Under protocol 11, three of the four trials hold the verdict "paper trade" with DSRs of 1.000 over 4 trials. `crypto-dollar-falling-or-trend` remains a "candidate" because its 90-day trend override re-entered coins right after peaks, pulling its Sharpe ratio down to 1.04 and failing StepM, the excess test, and the pool test ($p = 0.491$). Among the three promoted members, `crypto-dollar-rising-year` fails the shared-pool null test ($p = 0.087$ against 0.05). Only `crypto-dollar-falling` (Sharpe 1.54 Lo, pool $p = 0.006$) and `crypto-dollar-rising-half` (Sharpe 1.45 Lo, pool $p = 0.011$) clear both protocol 11 and the pool screen. Because all four members read the same 45 quarters of `DTWEXBGS`, the three promoted variants reflect alternative risk-sizing choices on one empirical signal rather than three independent discoveries.

**Table 5.** All four recorded trials in the `crypto-dollar-falling` family as of 13 December 2026 (protocol version 11, DSR over 4 trials). Sharpe ratios match the recorded backtests (Lo $\eta$ annualisation).

| Strategy | Verdict | A year | Volatility | Sharpe (Lo) | Max drawdown | Exposure | DSR | Pool null $p$ |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `crypto-dollar-falling` | paper trade | 91.3% | 51.1% | 1.54 | 67.5% | 46.4% | 1.000 | 0.006 |
| `crypto-dollar-rising-half` | paper trade | 93.9% | 58.1% | 1.45 | 66.6% | 73.1% | 1.000 | 0.011 |
| `crypto-dollar-rising-year` | paper trade | 77.8% | 58.7% | 1.30 | 79.8% | 59.8% | 1.000 | 0.087 |
| `crypto-dollar-falling-or-trend` | candidate | 58.6% | 67.8% | 1.04 | 85.2% | 79.4% | 0.996 | 0.491 |

## What do costs, UK tax, drawdowns, and stock factors show?

Trading costs are modest on Coinbase Exchange spreads, whereas UK capital gains tax takes a large bite out of the binary rule's compounding. Because `crypto-dollar-falling` liquidates its entire crypto position whenever the dollar rises, its daily turnover is 0.69% (nearly five times the exposure control's 0.14% and four times the full-size book's 0.18%). Fees and CHL-estimated spreads cost 4.40% of capital a year against 0.96% for the exposure control and 1.12% for the full-size book. Even so, costs absorb only 5.4% of the rule's pre-cost Sharpe ratio, well inside the harness's one-third trading-speed limit (unlike the 96% figure noted in the original Yahoo Finance spec before Coinbase migration in `#1701`). Because CHL spreads can carry upward bias when true spreads are small relative to volatility (Abdi & Ranaldo, 2017), the strategy specification lists quoted Coinbase order-book spreads under `wanted`.

UK taxation exposes a sharp trade-off between binary exits and partial resizing (Table 6), echoing [Does Tax Change Which Strategy Is Best?](../after-tax-ranking/README.md). Under the UK regime, the benchmark rarely sells appreciated holdings (cumulative tax drag 0.409), retaining 293 of its 445 pre-tax growth (66.0% a year, after-tax IID Sharpe 1.03, Lo 1.08). By contrast, `crypto-dollar-falling` realizes gains every time the gate closes across ten tax-payment dates (cumulative tax drag 1.025), cutting ending wealth by two-thirds from 1,428 to 469 (73.1% a year, after-tax IID Sharpe 1.27, Lo 1.30). Despite that heavier drag, the rule's after-tax per-day Sharpe ratio still beats the benchmark by +0.012761 a day (+0.244 a year IID), passing protocol 11's excess test despite a mean daily excess of −0.000266. Crucially, the constant-exposure control ends after UK tax at an IID Sharpe of 1.04—essentially tied with the benchmark (+0.000637 a day). That confirms that the gate, not the low exposure, cleared protocol 11 after tax. The pre-`#2321` variant also clears the after-tax Sharpe test (+0.007628 a day, IID Sharpe 1.17). Comparing siblings after UK tax shifts the balance toward partial resizing. `crypto-dollar-rising-half` incurs a smaller tax drag (0.794), matches `crypto-dollar-falling` in after-tax Sharpe ratio (1.26 IID and 1.30 Lo against 1.27 IID and 1.30 Lo), and compounds to 721 after tax against 469. Leaving unrealised gains untaxed at the sample end favors both the benchmark and `crypto-dollar-rising-half` over full exits, and rankings can shift across tax regimes.

**Table 6.** UK after-tax performance over 4,090 days (open positions left untaxed at end), matching the harness's protocol 11 excess-after-tax test.

| Run | After-tax growth | A year | Sharpe (IID) | Sharpe (Lo) | Max drawdown | Tax drag sum | Daily $\Delta\mathrm{SR}$ vs bench | Mean daily excess vs bench |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| The rule | 469 | 73.1% | 1.27 | 1.30 | 69.5% | 1.025 | +0.012761 | −0.000266 |
| Exposure control | 50 | 41.7% | 1.04 | 1.07 | 62.1% | 0.512 | +0.000637 | −0.000996 |
| Volatility control | 157 | 57.0% | 1.07 | 1.11 | 76.1% | 0.485 | +0.002179 | −0.000521 |
| Full-size book | 367 | 69.4% | 1.05 | 1.11 | 88.7% | 0.414 | +0.001449 | +0.000052 |
| Recorded benchmark | 293 | 66.0% | 1.03 | 1.08 | 88.7% | 0.409 | 0.000000 | 0.000000 |
| Child (`rising-half`) | 721 | 79.9% | 1.26 | 1.30 | 69.2% | 0.794 | +0.012182 | −0.000068 |
| Pre-`#2321` gate | 298 | 66.3% | 1.17 | 1.21 | 75.7% | 0.932 | +0.007628 | −0.000351 |

The binary gate reduces peak drawdowns relative to the benchmark (67.5% against 88.0%) and the volatility control (73.3%), yet still inflicts severe losses. Because the rule sidestepped `2018Q1`, `2018Q3`, and (under `#2321`) `2018Q4`, its 2018 drawdown stopped at 50.8%. Its worst drawdown instead occurred between August 2025 and December 2026, when `2026Q1` (−29.6%) and `2026Q4` (−45.6%) both followed falling-dollar readings and the rule absorbed the full decline. Furthermore, the recorded backtest flags a lower tail exponent of 1.99 $\pm$ 0.14—more than two standard errors below 4 and right at the boundary of finite variance. It also logs 76 daily moves exceeding four standard deviations (`bad tick` warnings reflecting crypto volatility rather than data errors). As López de Prado et al. (2026) show, severe non-normality degrades analytical Sharpe inference, so kurtosis-based errors including DSR may understate true uncertainty.

Equity risk factors explain little of the strategy's daily variation. Across the 2,786 overlapping trading days with Kenneth French factors, the Fama–French five-factor plus momentum regression yields an $R^2$ of 4.0%. It estimates a market loading of 0.49 $\pm$ 0.19, a size (`SMB`) loading of 0.26 $\pm$ 0.12, a momentum loading of 0.14 $\pm$ 0.06, and an annualised alpha of 74.8% $\pm$ 16.7%. Carhart's four-factor model gives nearly identical estimates ($R^2 = 3.9\%$, market loading 0.51 $\pm$ 0.18, alpha 74.4% $\pm$ 16.7%). As in `crypto-dollar-rising-half`, this large equity-factor alpha reflects the coins' own asset-class premium rather than evidence of timing skill. The rule's equity market beta is asymmetric—0.54 on down-market days versus 0.44 on up-market days—showing that crypto retains downside co-movement with equities during open quarters.

## What could make it fail, and what must a paper trade show?

Four risks could break the rule in live trading:

- **Capacity.** Capacity is unlikely to constrain a private family-office book, because the strategy trades at most four times a year in the two deepest crypto spot markets (`BTC-USD` and `ETH-USD`).
- **Crowding.** A single-series quarterly dollar filter is simple to compute and widely discussed by market participants. If large systematic or discretionary pools de-risk after quarterly dollar rallies, prices may gap before quarter-end closes and erode post-signal returns.
- **Structural market change.** Spot bitcoin and ether exchange-traded funds, institutional treasury adoption, and new collateral practices change who holds cryptoassets. If demand shifts from dollar-credit-sensitive offshore leverage toward unlevered long-only allocations, the bank-leverage channel of Avdjiev et al. (2019) may weaken or disappear.
- **Regime confounding and vintage noise.** Much of the gate's defensive edge arrived during the Federal Reserve tightening cycles of 2018 and 2022, when rising policy rates drove both dollar strength and speculative sell-offs. Moreover, the `2018Q4` flip shows that a hard zero threshold ($\Delta_{63} < 0$) leaves borderline quarters sensitive to minor revisions or publication boundaries. Four quarters (`2016Q4` at −0.04%, `2018Q4` at +0.23%, `2022Q2` at +0.17%, and `2026Q3` at +0.00%) sat within 25 basis points of zero.

The clean empirical criterion that would refute the gate out of sample is a non-positive quarterly return gap between dollar-fall and dollar-rise quarters on the full-size book after December 2026. If the full-size coins earn no more in future quarters following a falling broad dollar than following a rising broad dollar, the historical lead is an in-sample artefact of the 2018 and 2022 tightening cycles.

Paper-trading length calculations from [How Long Must a Paper Trade Run?](../paper-trading-length/README.md) show why a forward test cannot confirm the gate within a practical horizon. A one-sided 5% test with 80% power requires approximately:

$$
T^* \approx \frac{(z_{0.95} + z_{0.80})^2}{S^2} \approx \frac{6.18}{S^2} \text{ years},
$$

where $S$ is the true annual Sharpe ratio under test. At the rule's 1.48 IID Sharpe ratio over bills, $T^* = 2.8$ years, which confirms only that bitcoin and ether beat Treasury bills rather than that the gate adds value. Testing the gate's incremental Sharpe ratio over the exposure control ($S = 0.31$) requires 63.2 years (57.1 years over the volatility control, 37.4 years over the benchmark, 180.1 years under the pre-`#2321` gate, and 766 years to separate `crypto-dollar-falling` from `crypto-dollar-rising-half`).

Live paper trading should therefore test what is measurable in real time rather than wait for statistical proof of the Sharpe difference. First, each quarterly rebalance must confirm that the live `DTWEXBGS` value known on the first calendar day matches the harness's vintage feed and produces identical Coinbase orders, recording live quoted spreads beside CHL estimates. Second, the paper-trading ledger should log the exposure-matched control (46.4% flat), the volatility-matched control (68.9% flat), and the full-size book beside `crypto-dollar-falling` each quarter so that every quarter adds one clean out-of-sample observation to the state-gap test. Third, because UK capital gains tax erodes binary exits far more than partial resizing, any eventual live allocation should weigh `crypto-dollar-rising-half` (or a tax-sheltered wrapper) before deploying taxable capital. The rule should not go live on the strength of the gate unless the out-of-sample quarterly gap remains positive across at least one full monetary-policy cycle.

## Discussion

`crypto-dollar-falling` earns its protocol 11 verdict "paper trade" from a genuine in-sample timing signal rather than from a low-exposure artefact. Under protocol 11, an exposure-matched constant book holding 46.4% in bitcoin and ether fails to separate itself from the quarterly-reset benchmark after UK tax (after-tax IID Sharpe 1.04 against 1.03). The binary dollar gate raises the after-tax IID Sharpe ratio to 1.27 (+0.0128 a day) and beats 99.8% of random binary gates and every circular-shifted gate. Unlike earlier crypto rules in this repository whose apparent edge came from rebalancing mechanics or random noise, here the dollar signal drives a 51.2-percentage-point quarterly spread appearing in both halves of the 11-year record and collapsing when inverted.

Yet three findings argue for caution rather than conviction. First, the precision of the Sharpe gain is modest. Because crypto daily returns are volatile and heavy-tailed (lower tail exponent 1.99), paired 30-day circular-block bootstrap intervals against both the exposure control and the volatility control cross zero (8.4% of draws at or below zero). Second, the `#2321` vintage audit shows how fragile a binary zero threshold is in a 45-quarter sample. Shifting one pre-ALFRED publication date by a single day moved `2018Q4` from −0.28% to +0.23%, accounting for 0.13 of the rule's Sharpe ratio, 8.2 points of drawdown reduction, and a 1.74× jump in ending wealth. Third, the DSR of 1.000 adjusts only for the four registered trials in the `crypto-dollar-falling` family. As Harvey and Liu (2015) argue for backtesting generally, the true number of searched ideas is a judgement and no historical test is truly out of sample. Extending that argument here, the family's four trials do not penalise the broader set of macroeconomic filters that a researcher observing 2018 and 2022 could have screened informally.

Alternative explanations remain indistinguishable from the bank-leverage channel of Avdjiev et al. (2019). Both 2018 and 2022 were Federal Reserve rate-hiking cycles during which real yields, policy rates, and the broad dollar rose together while speculative assets fell. A dollar gate may therefore proxy for U.S. monetary tightening or global risk-off sentiment—consistent with the rule's elevated downside equity beta (0.54 vs 0.44)—rather than cross-border bank balance-sheet capacity specifically. Finally, under UK taxation, the binary parent does not dominate its half-size child. Once UK capital gains tax falls on full exits, `crypto-dollar-falling` and `crypto-dollar-rising-half` tie on after-tax Sharpe ratio (1.30 Lo). Meanwhile, the half-size rule delivers 54% more after-tax wealth (721 against 469) and avoids sitting out sharp recoveries like `2017Q1` (+261%) or `2026Q3` (+55%).

## Limitations

- **Entirely in-sample record.** No published source tests this rule on cryptoassets, so all 45 quarters are in-sample for the family. The 2020 split is descriptive rather than out-of-sample.
- **Small decision count and threshold sensitivity.** Forty-five quarterly decisions leave wide bootstrap intervals, and four quarters sit within 25 basis points of the zero threshold. That includes `2018Q4`, whose pre-2019 vintage date comes from a lag model rather than ALFRED.
- **Uncounted macro search.** The recorded DSR deflates over the four family trials, not over all macro indicators that a researcher could have screened informally after observing 2018 and 2022.
- **Ex-post coin selection.** The strategy picks bitcoin and ether in 2026 as the two surviving leaders. The gate has no test across the broader set of historical coins that later delisted.
- **Estimated spreads and volume caps.** Coinbase spreads come from the daily CHL estimator (Abdi & Ranaldo, 2017) rather than historical order-book quotes, and early 2016–2017 fills depend on the harness's starting capital and participation caps.
- **Heavy tails and non-studentized bootstraps.** The lower tail exponent of 1.99 $\pm$ 0.14 warns that finite-kurtosis errors (including DSR) may be optimistic. Ledoit and Wolf (2008) recommend studentized circular-block bootstrap intervals under fat tails and serial dependence, so our non-studentized percentile intervals may be narrower.
- **Unreviewed primary source and untested mechanism.** A full review of the published text of Avdjiev et al. (2019) remains open (`#1604`), and we do not directly measure bank leverage, cross-border dollar lending, or interest-rate surprises.

## Conclusion

The binary dollar gate in `crypto-dollar-falling` adds substantial in-sample value at both matched exposure and matched volatility, and the gate—not its 46.4% exposure—earned its protocol 11 verdict of "paper trade". At matched exposure, the rule grew 1 to 1,428 against 84 for a flat 46.4% book (IID Sharpe 1.48 vs 1.17, Lo 1.54 vs 1.21). At matched volatility, it beat a flat 68.9% book in wealth (1,428 vs 259), Sharpe ratio (1.48 vs 1.15), and drawdown (67.5% vs 73.3%), while beating 99.8% of random binary gates and every circular-shifted gate. Even so, the evidence remains in-sample over 45 quarters, bootstrap intervals on the Sharpe gain cross zero, and a one-day modeled pre-ALFRED lag on `2018Q4` accounts for 0.13 of the Sharpe ratio. Under UK capital gains tax, full exits erode compounding enough that `crypto-dollar-rising-half` matches the binary rule's after-tax Sharpe ratio with higher ending wealth. Because confirming the gate's Sharpe gain requires roughly 63 years of forward data, paper trading should monitor quarterly execution, record quoted spreads, and track whether the full-size quarterly return gap stays positive across a new monetary-policy cycle.

## References

- Abdi, F., & Ranaldo, A. (2017). *A simple estimation of bid-ask spreads from daily close, high, and low prices*. Review of Financial Studies, 30(12), 4437–4480. [doi.org/10.1093/rfs/hhx084](https://doi.org/10.1093/rfs/hhx084).
- Ammann, M., Burdorf, T., Liebi, L. J., & Stöckl, S. (2022). *Survivorship and delisting bias in cryptocurrency markets*. Working paper, University of St. Gallen. [alexandria.unisg.ch](https://www.alexandria.unisg.ch/handle/20.500.14171/108037).
- Avdjiev, S., Du, W., Koch, C., & Shin, H. S. (2019). *The dollar, bank leverage, and deviations from covered interest parity*. American Economic Review: Insights, 1(2), 193–208. [doi.org/10.1257/aeri.20180322](https://doi.org/10.1257/aeri.20180322).
- Bailey, D. H., & López de Prado, M. (2012). *The Sharpe ratio efficient frontier*. Journal of Risk, 15(2), 3–44. [SSRN 1821643](https://ssrn.com/abstract=1821643).
- Bailey, D. H., & López de Prado, M. (2014). *The deflated Sharpe ratio: Correcting for selection bias, backtest overfitting, and non-normality*. Journal of Portfolio Management, 40(5), 94–107. [doi.org/10.3905/jpm.2014.40.5.094](https://doi.org/10.3905/jpm.2014.40.5.094).
- Cong, L. W., Li, X., Tang, K., & Yang, Y. (2023). *Crypto wash trading*. Management Science, 69(11), 6427–6454. [doi.org/10.1287/mnsc.2021.02709](https://doi.org/10.1287/mnsc.2021.02709).
- DeMiguel, V., Garlappi, L., & Uppal, R. (2009). *Optimal versus naive diversification: How inefficient is the 1/N portfolio strategy?* Review of Financial Studies, 22(5), 1915–1953. [doi.org/10.1093/rfs/hhm075](https://doi.org/10.1093/rfs/hhm075).
- Gârleanu, N., & Pedersen, L. H. (2011). *Margin-based asset pricing and deviations from the law of one price*. Review of Financial Studies, 24(6), 1980–2022. [doi.org/10.1093/rfs/hhr027](https://doi.org/10.1093/rfs/hhr027).
- Harvey, C. R., & Liu, Y. (2015). *Backtesting*. Journal of Portfolio Management, 42(1), 13–28. [doi.org/10.3905/jpm.2015.42.1.013](https://doi.org/10.3905/jpm.2015.42.1.013).
- Huang, D., Li, J., Wang, L., & Zhou, G. (2020). *Time series momentum: Is it there?* Journal of Financial Economics, 135(3), 774–794. [doi.org/10.1016/j.jfineco.2019.08.004](https://doi.org/10.1016/j.jfineco.2019.08.004).
- Ledoit, O., & Wolf, M. (2008). *Robust performance hypothesis testing with the Sharpe ratio*. Journal of Empirical Finance, 15(5), 850–859. [doi.org/10.1016/j.jempfin.2008.03.002](https://doi.org/10.1016/j.jempfin.2008.03.002).
- Liu, Y., Tsyvinski, A., & Wu, X. (2022). *Common risk factors in cryptocurrency*. Journal of Finance, 77(2), 1133–1177. [doi.org/10.1111/jofi.13119](https://doi.org/10.1111/jofi.13119).
- Lo, A. W. (2002). *The statistics of Sharpe ratios*. Financial Analysts Journal, 58(4), 36–52. [doi.org/10.2469/faj.v58.n4.2453](https://doi.org/10.2469/faj.v58.n4.2453).
- López de Prado, M., Lipton, A., & Zoonekynd, V. (2026). *How to use the Sharpe ratio*. ADIA Lab Research Paper Series, No. 19. [SSRN 5520741](https://ssrn.com/abstract=5520741).
- Menkhoff, L., Sarno, L., Schmeling, M., & Schrimpf, A. (2012). *Currency momentum strategies*. Journal of Financial Economics, 106(3), 660–684. [doi.org/10.1016/j.jfineco.2012.06.009](https://doi.org/10.1016/j.jfineco.2012.06.009).
- Moskowitz, T. J., Ooi, Y. H., & Pedersen, L. H. (2012). *Time series momentum*. Journal of Financial Economics, 104(2), 228–250. [doi.org/10.1016/j.jfineco.2011.11.003](https://doi.org/10.1016/j.jfineco.2011.11.003).
- Politis, D. N., & Romano, J. P. (1992). *A circular block-resampling procedure for stationary data*. In R. LePage & L. Billard (Eds.), Exploring the Limits of Bootstrap (pp. 263–270). Wiley. [Purdue Statistics, 1991 technical reports](https://www.stat.purdue.edu/research/technical-reports/1991).
- Romano, J. P., & Wolf, M. (2005). *Stepwise multiple testing as formalized data snooping*. Econometrica, 73(4), 1237–1282. [doi.org/10.1111/j.1468-0262.2005.00615.x](https://doi.org/10.1111/j.1468-0262.2005.00615.x).

## Appendices

### Reproduce

The daily Coinbase closes (`BTC-USD`, `ETH-USD`), FRED broad dollar index (`DTWEXBGS`), and three-month Treasury bill series (`DTB3`) reside on the project's Modal Volume, and `scripts/backtest.py` caches them locally. To reproduce all results and figures from the shared local store:

```bash
uv run python scripts/backtest.py crypto-dollar-falling    # recorded backtest
uv run python scripts/dollar_falling_study.py              # papers/crypto-dollar-falling/results.jsonl
uv run python scripts/paper_figures.py                     # media/*.svg
uv run pytest tests/test_dollar_falling.py tests/test_papers.py tests/test_unit_papers.py tests/test_paper_figures.py
```

The study halts if either the simulated rule or the simulated benchmark deviates from `backtests/crypto-dollar-falling.json` by more than $10^{-6}$ on any day, or if the reconstructed binary book deviates from the rule. The block bootstrap uses 30-day circular blocks, 5,000 replicates, and seed 0. The quarterly permutation test uses 2,000 shuffles with seed 0, and the random binary-gate placebo uses 2,000 draws with seed 1. None of the diagnostic runs enters the ledger.

### Each quarter

**Table A1.** Every quarterly decision from `2015Q4` to `2026Q4` (ending 12 December 2026): visible 63-value `DTWEXBGS` return at quarter start, gate state, and net pre-tax quarterly returns for the full-size book, the rule, the exposure-matched control (46.4%), and the volatility-matched control (68.9%). `BTC-USD` traded alone through `2016Q2`, and `ETH-USD` joined in equal share from `2016Q3`.

| Quarter | Start | 63-value dollar return | State | Full-size book | Rule | Exposure control | Volatility control |
| --- | --- | ---: | --- | ---: | ---: | ---: | ---: |
| 2015Q4 | 2015-10-01 | +4.56% | rose | +80.6% | +0.0% | +37.7% | +55.8% |
| 2016Q1 | 2016-01-01 | +1.37% | rose | −4.1% | +0.1% | −2.1% | −3.0% |
| 2016Q2 | 2016-04-01 | −1.23% | fell | +62.4% | +60.5% | +28.9% | +43.0% |
| 2016Q3 | 2016-07-01 | +0.68% | rose | +2.6% | −1.5% | −1.3% | +0.1% |
| 2016Q4 | 2016-10-01 | −0.04% | fell | +11.4% | +10.3% | +5.4% | +7.9% |
| 2017Q1 | 2017-01-01 | +5.54% | rose | +261.3% | −1.2% | +122.3% | +181.4% |
| 2017Q2 | 2017-04-01 | −3.64% | fell | +264.8% | +262.4% | +122.9% | +182.5% |
| 2017Q3 | 2017-07-01 | −1.35% | fell | +46.5% | +46.5% | +21.0% | +31.7% |
| 2017Q4 | 2017-10-01 | −3.35% | fell | +177.2% | +177.2% | +82.5% | +122.3% |
| 2018Q1 | 2018-01-01 | +1.20% | rose | −49.9% | −1.7% | −23.3% | −34.4% |
| 2018Q2 | 2018-04-01 | −2.88% | fell | +6.2% | +4.5% | +2.9% | +4.2% |
| 2018Q3 | 2018-07-01 | +5.55% | rose | −22.9% | −1.3% | −10.4% | −15.6% |
| 2018Q4 | 2018-10-01 | +0.23% | rose | −40.9% | +0.6% | −18.7% | −28.1% |
| 2019Q1 | 2019-01-01 | +1.59% | rose | +4.5% | +0.6% | +2.1% | +3.0% |
| 2019Q2 | 2019-04-01 | −1.37% | fell | +131.9% | +125.3% | +61.5% | +91.1% |
| 2019Q3 | 2019-07-01 | +0.40% | rose | −30.8% | −1.4% | −14.3% | −21.2% |
| 2019Q4 | 2019-10-01 | +2.80% | rose | −20.1% | +0.4% | −9.2% | −13.7% |
| 2020Q1 | 2020-01-01 | −2.06% | fell | −1.4% | −3.0% | −0.5% | −0.9% |
| 2020Q2 | 2020-04-01 | +6.08% | rose | +53.9% | −1.6% | +25.0% | +37.2% |
| 2020Q3 | 2020-07-01 | −2.17% | fell | +33.6% | +32.0% | +15.5% | +23.2% |
| 2020Q4 | 2020-10-01 | −2.20% | fell | +141.4% | +141.4% | +65.6% | +97.5% |
| 2021Q1 | 2021-01-01 | −3.81% | fell | +133.9% | +133.9% | +61.8% | +92.2% |
| 2021Q2 | 2021-04-01 | +1.66% | rose | −18.1% | −1.7% | −8.6% | −12.6% |
| 2021Q3 | 2021-07-01 | −1.74% | fell | +49.6% | +47.9% | +23.1% | +34.3% |
| 2021Q4 | 2021-10-01 | +1.64% | rose | +6.3% | −1.8% | +2.8% | +4.3% |
| 2022Q1 | 2022-01-01 | +1.78% | rose | −5.7% | +0.1% | −2.6% | −3.9% |
| 2022Q2 | 2022-04-01 | +0.17% | rose | −63.9% | +0.3% | −29.5% | −44.0% |
| 2022Q3 | 2022-07-01 | +3.99% | rose | +11.9% | +0.7% | +5.5% | +8.1% |
| 2022Q4 | 2022-10-01 | +5.67% | rose | −11.4% | +1.0% | −4.8% | −7.6% |
| 2023Q1 | 2023-01-01 | −3.35% | fell | +61.5% | +58.9% | +29.1% | +42.8% |
| 2023Q2 | 2023-04-01 | −1.44% | fell | +6.4% | +6.4% | +3.6% | +4.8% |
| 2023Q3 | 2023-07-01 | −0.74% | fell | −9.2% | −9.2% | −3.6% | −5.9% |
| 2023Q4 | 2023-10-01 | +2.01% | rose | +46.8% | −1.7% | +22.4% | +32.7% |
| 2024Q1 | 2024-01-01 | −2.03% | fell | +53.1% | +50.8% | +25.3% | +37.0% |
| 2024Q2 | 2024-04-01 | +1.40% | rose | −5.9% | −2.1% | −2.2% | −3.8% |
| 2024Q3 | 2024-07-01 | +2.35% | rose | −16.1% | +1.3% | −6.8% | −10.7% |
| 2024Q4 | 2024-10-01 | −2.54% | fell | +45.8% | +45.4% | +21.9% | +32.0% |
| 2025Q1 | 2025-01-01 | +5.76% | rose | −26.5% | +1.6% | −11.8% | −18.0% |
| 2025Q2 | 2025-04-01 | −1.48% | fell | +24.7% | +26.1% | +12.1% | +17.4% |
| 2025Q3 | 2025-07-01 | −5.20% | fell | +46.5% | +46.5% | +22.1% | +32.3% |
| 2025Q4 | 2025-10-01 | +0.65% | rose | −28.3% | +1.2% | −12.7% | −19.3% |
| 2026Q1 | 2026-01-01 | −0.62% | fell | −26.0% | −29.6% | −11.7% | −17.7% |
| 2026Q2 | 2026-04-01 | +1.21% | rose | −18.5% | −2.0% | −8.1% | −12.5% |
| 2026Q3 | 2026-07-01 | +0.00% | rose | +54.7% | +1.0% | +25.9% | +38.0% |
| 2026Q4 | 2026-10-01 | −0.46% | fell | −45.1% | −45.6% | −20.5% | −30.8% |

### The models used

Gemini 4 Neon ran the experiments, wrote this paper, and drew its figures from the strategy proposed and tested in an earlier session. A separate read-only subagent independently audited all citations, literature claims, and numbers against `docs/literature/` and `results.jsonl`.
