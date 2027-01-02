# Base Metals Unless Danish Money-Market Rates Have Risen: Genuine Timing Value Tempered by Cross-Strategy Selection and UK Tax Drag

A monthly rule holds the Invesco DB Base Metals Fund (DBB) unless Denmark's three-month interbank rate rose over the prior three monthly observations, holding three-month Treasury bills otherwise. Because Denmark pegs the krone to the euro, its interbank rate tracks European Central Bank tightening cycles that slow industrial demand for aluminium, zinc, and copper. From February 2007 to December 2026 (4,997 daily bars), the rule compounds 1 to 3.83 (+7.01% a year, Lo-adjusted Sharpe +0.44, maximum drawdown −31.5%). Over the same span, DBB reaches 1.22 (+1.00% a year, Sharpe +0.09, drawdown −60.6%), and the rule earned the repository's "paper trade" verdict under protocol version 11. Because its mean gross exposure is only 55.4% overall and 43.2% in the 2020–2026 out-of-sample window, we test whether the gate adds value at matched exposure. It does. A constant 55.4% DBB control earns +1.91% a year (naive excess Sharpe +0.09 vs +0.41, Newey–West HAC $t = +2.23$). After 2020, a constant 43.2% control earns +5.55% against the rule's +12.14% (naive Sharpe +0.33 vs +0.75). Across 239 months, DBB earned +0.89% a month over bills when held versus −0.80% when out (Welch $t = +2.11$). Only 0.95% of 2,000 random monthly gates and 5 of 238 circular shifts match its monthly Sharpe ($p = 0.025$). Five caveats temper the verdict. Only one of five sibling rate-easing strategies passes, cutting post-2020 DSR from 0.981 ($N = 1$) to 0.871 ($N = 5$). UK tax flips post-2020 mean excess from +0.011% to −0.0009% a day. The post-2020 edge rests on four trades, and DBB has a heavy lower tail (exponent $2.33 \pm 0.15$). Confirming the Sharpe lead in paper trading at 80% power requires 26.5 years before tax and 278.4 years after UK tax.

**Status:** Published 2026-12-15. Changes since are in the addenda at the end.

## Introduction

Industrial metals sit at the front of the global manufacturing cycle. When central banks tighten monetary policy, borrowing and inventory financing become costlier, industrial production slows, and demand for copper, aluminium, and zinc weakens. If base-metal futures incorporate monetary tightening gradually rather than instantaneously, a simple macro gate that steps into Treasury bills when short-term European money-market rates rise may improve risk-adjusted returns without complex optimization.

This paper evaluates [`dbb-danish-rate-easing`](https://open-familyoffice.com/strategies/dbb-danish-rate-easing.html) ("Base metals unless Danish money-market rates have risen"), a registered prelive strategy whose recorded backtest carries the verdict "paper trade". Under the repository's rules, every unit with that verdict receives a paper stating its mechanism, sources, statistical tests, failure modes, and paper-trading requirements. The verdict arrived with protocol version 11, which changed the after-tax excess test from mean excess return to the Sharpe ratio difference over bills. Under protocol version 9, the strategy was a "candidate" because its post-2020 mean excess over DBB after costs and UK tax was slightly negative (−0.0009% a day), even though its after-tax Sharpe ratio beat DBB by +0.0081 a day.

Because the rule is invested in DBB on only 55.5% of full-sample days (mean gross exposure 55.4%) and 43.4% of post-2020 days (mean gross exposure 43.2%), a central question is whether the gate adds value at the same exposure. A constant-exposure portfolio that holds DBB at the rule's mean size and parks the rest in bills reduces volatility and drawdown mechanically, without timing skill. Following the repository's earlier study of [`crypto-dollar-rising-half`](../crypto-dollar-rising-half/README.md), we compare the rule directly against constant-exposure controls, a volatility-matched control, an inverted gate, random permutations, and circular time shifts.

The contributions of this paper are:

- A matched-exposure and matched-volatility evaluation of `dbb-danish-rate-easing` across the full record (2007–2026), the pre-source span (2007–2019), and the post-source edge window (2020–2026).
- Monthly regime, permutation (2,000 draws), and circular-shift placebo tests that preserve the exact count and persistence of out-of-market months, plus a trade-by-trade and crisis-window breakdown of all 19 in-market spells.
- A stability audit of the protocol version 11 verdict covering StepM seeds, block/lag grids, leave-one-year-out tests, raw-versus-excess out-of-sample Sharpe reporting, Lo (2002) autocorrelation scaling, and lower-tail heaviness.
- A cross-strategy multiple-testing audit across all five `*-rate-easing` units in the repository, quantifying how the post-2020 deflated Sharpe ratio falls as trial counts rise from 1 to 50.
- Forward paper-trading horizons at 80% power before and after UK tax, together with concrete operational and refutation criteria.

This paper contributes to research question 13 in [`docs/research-questions.md`](../../docs/research-questions.md), which asks what the strategies with the verdict "paper trade" have found. The study code, figures, and prose were produced and audited by Antigravity (Gemini) under the maintainer's protocol, with every empirical figure verified against committed backtest records.

## Related work

Broad commodity futures have historically delivered equity-like risk premia with positive inflation sensitivity and low long-horizon stock correlation. Gorton and Rouwenhorst (2006, [review](../../docs/literature/commodity-futures-facts.md)) document a 5.23% annual risk premium and 0.43 Sharpe ratio for an equal-weighted, fully collateralised commodity futures index from 1959 to 2004, though their follow-up found a weaker 0.24 Sharpe ratio from 2005 to 2014. DBB narrows that universe to three industrial metals (aluminium, zinc, and copper) and delivered only +1.00% a year (+0.09 Sharpe) from 2007 to 2026. The rule tested here does not rely on a broad commodity carry or momentum premium. Instead, it uses a single European money-market rate as a macro timing filter.

The signal originates from the repository's automated dependency graph built as of 2020-01-01 (`all-2020-01-01`). That build found a negative three-month Granger-predictive edge from Denmark's three-month interbank rate (`IR3TIB01DKM156N`) to DBB, with a Benjamini and Hochberg (1995, [review](../../docs/literature/false-discovery-rate.md)) false-discovery-rate $q$-value of $2.1 \times 10^{-10}$. No published academic paper is the source of this exact rule. The step from that statistical edge to a monthly binary gate is this repository's own construction.

Our evaluation builds on the econometrics of backtest inference and multiple testing. Lo (2002, [review](../../docs/literature/statistics-of-sharpe-ratios.md)) shows that serial correlation changes the scaling of multi-period Sharpe ratios through the factor $\eta(q)$. Bailey and López de Prado (2014, [review](../../docs/literature/deflated-sharpe-ratio.md)) introduce the deflated Sharpe ratio (DSR) to adjust for non-normality and selection across $N$ trials, whereas Harvey and Liu (2015, [review](../../docs/literature/backtesting-haircut-sharpe.md)) propose haircuts to backtested Sharpe ratios when multiple strategies are searched. Romano and Wolf (2005, [review](../../docs/literature/stepwise-multiple-testing.md)) develop the StepM procedure to control the family-wise error rate (FWER) under dependence. For paired Sharpe ratio comparisons, Ledoit and Wolf (2008, [review](../../docs/literature/sharpe-ratio-difference-test.md)) recommend circular block resampling (Politis & Romano, 1992, [review](../../docs/literature/circular-block-bootstrap.md)), and Newey and West (1987, [review](../../docs/literature/newey-west-hac.md)) provide heteroskedasticity and autocorrelation consistent (HAC) standard errors for mean differences. Carver (2015, [review](../../docs/literature/systematic-trading-carver.md)) argues that trading costs should be measured in Sharpe ratio units and capped at 0.13 a year, while Falck et al. (2022, [review](../../docs/literature/strategy-decay.md)) document how systematic strategies decay after discovery.

Within this repository, the paper follows two direct methodological precedents. The study of [`crypto-dollar-rising-half`](../crypto-dollar-rising-half/README.md) isolates timing skill from average exposure using constant-exposure controls, random permutations, and circular time shifts. The study of [`futures-risk-parity-commodities`](../futures-risk-parity-commodities/README.md) examines how protocol version 11 promoted a lower-volatility commodity rule to "paper trade" and audits StepM, DSR, and UK tax effects. Finally, [How long must a paper trade run?](../paper-trading-length/README.md) provides the power calculations that bound what forward observation can confirm.

## Method

**Terms and notation.** Let $r_{s,t}$, $r_{b,t}$, and $r_{f,t}$ denote the net daily returns on day $t$ of the strategy, DBB buy and hold, and three-month US Treasury bills (FRED `DTB3`). Daily excess returns over bills are $e_{s,t} = r_{s,t} - r_{f,t}$ and $e_{b,t} = r_{b,t} - r_{f,t}$. The naive annualised excess Sharpe ratio over $T$ daily bars is:

$$
S_{\text{naive}} = \frac{\bar{e}}{s_e}\sqrt{252}
$$

where $\bar{e}$ and $s_e$ are the sample mean and sample standard deviation of daily excess returns. Under protocol version 9 and later, the harness annualises daily Sharpe ratios with Lo's (2002) autocorrelation factor $\eta(252, \rho_1)$, where $\rho_1$ is the lag-1 sample autocorrelation:

$$
S_{\text{Lo}} = \frac{\bar{e}}{s_e}\eta(252, \rho_1)
$$

When $\rho_1 < 0$, multi-period variance grows more slowly than linearly in $q$, so $\eta(252, \rho_1) > \sqrt{252}$ and $S_{\text{Lo}}$ exceeds $S_{\text{naive}}$. *Maximum drawdown* is the largest peak-to-trough percentage decline in cumulative wealth. *Mean gross exposure* is the time average of absolute portfolio weight in DBB.

A *paper trade* runs a strategy forward on live market data with zero capital at risk. Protocol version 11 assigns the verdict "paper trade" when a unit passes all mandatory tests on its out-of-sample window. Those tests require catching the planted look-ahead oracle, $\mathrm{DSR} \ge 0.95$, StepM rejecting zero alpha at 10% FWER, mean gross exposure of at least 1%, and an after-tax excess Sharpe ratio above the benchmark's.

**Market, data, and rule.** The strategy trades DBB (Invesco DB Base Metals Fund, tracking equal-weighted aluminium, zinc, and copper futures) on NYSE Arca with distributions reinvested. Daily bars come from Yahoo Finance from 2 February 2007 to 11 December 2026 (4,997 daily bars, 239 calendar months). Idle cash earns FRED's `DTB3` bill rate. The macro series is Denmark's three-month interbank rate (`IR3TIB01DKM156N`, OECD via FRED), read strictly as published with its roughly one-month publication lag. At each month-end rebalance, the rule holds 100% DBB unless the latest published Danish rate strictly exceeds its value three monthly observations earlier, in which case it holds 100% Treasury bills. No parameter was tuned. Three months matches the dependency graph's lag of three months.

**Costs, tax, and the 2020-01-01 split.** The backtest charges broker commissions and half-spreads, with fills capped by bar volume. Transaction costs consume 7% of pre-cost Sharpe (roughly 0.03 Sharpe a year, total cost drag 18.5% over 19.9 years, daily turnover 0.76%), well below Carver's (2015) ceiling of 0.13 a year. For the verdict's excess test, the harness applies UK individual tax rules (capital gains tax on realised exits and income tax on bill interest, with open positions unsold at the end). Because the dependency graph build `all-2020-01-01` observed all data up to 2020-01-01, the harness evaluates DSR, StepM, position size, and after-tax excess strictly on the 1,746 post-source daily bars from 2 January 2020 to 11 December 2026. The 3,251 bars from 2007 to 2019 are in-sample for the edge.

**Matched-exposure controls and statistical tests.** To isolate timing skill from average exposure, we construct daily constant-exposure controls that rebalance daily to fixed weight $w$ in DBB and $1 - w$ in bills:

$$
r_{\text{ctrl},t}(w) = w r_{b,t} + (1 - w) r_{f,t}
$$

We evaluate $w = 0.5537$ (the rule's full-sample mean gross exposure), $w = 0.4321$ (the rule's post-2020 mean gross exposure), and $w = 0.7012$ (matching the rule's full-sample annualised volatility of 15.83%). We also construct an *inverted gate* that holds DBB when the rule holds bills and holds bills when the rule holds DBB. Because scaling excess returns by a positive constant leaves the daily Sharpe ratio over bills invariant, any constant-exposure control has the exact same excess Sharpe ratio as DBB buy and hold.

We quantify uncertainty using paired circular block bootstraps (Politis & Romano, 1992) with 5,000 draws (seed 0) at 63-day and 30-day daily blocks and 6-month monthly blocks, alongside Newey–West HAC $t$-statistics (5 lags). We test monthly timing skill against 2,000 random permutations (seed 1) and all $K - 1$ circular shifts of the monthly in-market sequence, which preserve the exact count and clustering of out-of-market spells. To evaluate multiple testing across related units, we inspect all five `*-rate-easing` strategies in the repository and compute DSR using their empirical post-2020 cross-sectional Sharpe variance.

**Figures.** Figure 1 is animated across three macro eras (2007–2011, 2012–2019, and 2020–2026) on a 10-second loop so the reader can follow how stepping out during the 2008 and 2022–2023 tightening cycles drives both cumulative wealth and drawdown separation. Figures 2 and 3 are static.

## Does the gate add value at matched exposure?

The Danish rate gate adds substantial return and risk-adjusted value at matched exposure across both the pre-source and out-of-sample windows. Figure 1 traces cumulative wealth and drawdown from February 2007 to December 2026. Over the full 19.9-year record, the rule compounds 1 to 3.83 (+7.01% a year) with a maximum drawdown of −31.5%. Over the same span, DBB buy and hold reaches only 1.22 (+1.00% a year, −60.6% drawdown). Crucially, the constant 55.4% exposure control reaches only 1.46 (+1.91% a year, −38.2% drawdown), and the volatility-matched 70.1% control reaches 1.40 (+1.73% a year, −46.3% drawdown). By contrast, the inverted gate falls to 0.40 (−4.55% a year, −76.1% drawdown).

![Figure 1. Danish rate gate compounds 1 to 3.83x versus DBB's 1.22x and the 55.4% control's 1.46x while halving drawdown.](media/wealth.svg)

**Figure 1.** Animated monthly growth of 1 on a $\log_{10}$ scale (top) and drawdown from peak in percent (bottom), net of costs before tax, from February 2007 to December 2026. Curves reveal across three macro eras (2007–2011, 2012–2019, and 2020–2026). The vertical line marks the 2020-01 dependency-graph split.

Table 1 reports full performance metrics across the whole record, the pre-source span, and the post-source edge window. In 2007–2019, the rule earned +4.35% a year (naive excess Sharpe +0.28, Lo-adjusted +0.30) while DBB lost −2.49% a year (naive Sharpe −0.02) and the 55.4% control lost −0.29% a year. In the 2020–2026 out-of-sample window (1,746 bars), the rule earned +12.14% a year (naive excess Sharpe +0.75, Lo-adjusted +0.79, drawdown −17.2%) against DBB's +7.83% (naive Sharpe +0.33, drawdown −35.0%) and the 43.2% post-2020 control's +5.55% (naive Sharpe +0.33, drawdown −16.2%). The rule's daily return advantage over the matched-exposure control has a Newey–West HAC $t$-statistic of +2.23 over the full record (+1.70 pre-2020, +1.76 post-2020).

**Table 1.** Performance net of costs, before tax, across 2007–2026 (4,997 daily bars), 2007–2019 (3,251 bars), and 2020–2026 (1,746 bars). Constant-exposure controls hold fixed weights in DBB and the remainder in Treasury bills.

| Window | Run | Ending wealth | CAGR | Volatility | Sharpe (naive) | Sharpe (Lo) | Max drawdown |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2007–2026 (whole record) | Rule (net) | 3.83x | +7.01% | 15.83% | +0.41 | +0.44 | −31.5% |
| 2007–2026 (whole record) | Control 55.4% | 1.46x | +1.91% | 12.50% | +0.09 | +0.09 | −38.2% |
| 2007–2026 (whole record) | Vol-match 70.1% | 1.40x | +1.73% | 15.83% | +0.09 | +0.09 | −46.3% |
| 2007–2026 (whole record) | DBB buy & hold | 1.22x | +1.00% | 22.58% | +0.09 | +0.09 | −60.6% |
| 2007–2026 (whole record) | Inverted gate | 0.40x | −4.55% | 16.05% | −0.31 | −0.34 | −76.1% |
| 2007–2026 (whole record) | Treasury bills | 1.37x | +1.61% | 0.15% | 0.00 | 0.00 | 0.0% |
| 2007–2019 (pre-source) | Rule (net) | 1.73x | +4.35% | 17.39% | +0.28 | +0.30 | −31.5% |
| 2007–2019 (pre-source) | Control 55.4% | 0.96x | −0.29% | 13.26% | −0.02 | −0.02 | −38.2% |
| 2007–2019 (pre-source) | DBB buy & hold | 0.72x | −2.49% | 23.95% | −0.02 | −0.02 | −60.6% |
| 2007–2019 (pre-source) | Inverted gate | 0.43x | −6.34% | 16.41% | −0.37 | −0.42 | −71.5% |
| 2020–2026 (post-source) | Rule (net) | 2.21x | +12.14% | 12.43% | +0.75 | +0.79 | −17.2% |
| 2020–2026 (post-source) | Control 43.2% | 1.45x | +5.55% | 8.55% | +0.33 | +0.34 | −16.2% |
| 2020–2026 (post-source) | DBB buy & hold | 1.69x | +7.83% | 19.79% | +0.33 | +0.34 | −35.0% |
| 2020–2026 (post-source) | Inverted gate | 0.93x | −1.12% | 15.38% | −0.19 | −0.19 | −36.2% |

Paired circular block bootstraps confirm a positive point estimate in every window, while showing that statistical precision remains modest over a single seven-year out-of-sample window. Across 2007–2026 with 63-day blocks (5,000 draws), the naive daily Sharpe lead over DBB (and any constant-exposure control) is +0.320, with a 95% percentile interval of [−0.037, +0.699] and 3.9% of draws at or below zero. On monthly 6-month blocks, the lead is +0.371 ([−0.040, +0.818], 4.1% at or below zero). In 2020–2026, the daily lead is larger at +0.416, but the 95% interval widens to [−0.281, +1.139] with 12.2% of draws at or below zero. Because percentile intervals can be narrower than studentised intervals (Ledoit & Wolf, 2008), these intervals represent a lower bound on sampling uncertainty.

## Could random timing or exposure explain the edge?

Random timing cannot easily reproduce the rule's separation of base-metal returns. Figure 2 plots the distribution of 2,000 random monthly gates with the exact same count of in-market months (132 of 239) alongside all 238 circular time shifts (left) and the matched-exposure Sharpe comparison across eras (right). The random gates cluster around a median monthly excess Sharpe of +0.06, whereas the rule achieves +0.43. Only 0.95% of random permutations ($p = 0.0095$) and 5 of 238 circular shifts ($p = 0.0251$) reach the rule's monthly Sharpe ratio.

![Figure 2. The gate beats 99% of random timing and matched-exposure controls in both pre-source and out-of-sample windows.](media/placebo_and_controls.svg)

**Figure 2.** Left: histogram of monthly excess Sharpe ratios from 2,000 random permutations of the 132 in-market months (2007–2026), with ticks below the axis showing the 238 circular time shifts and the vertical line marking the rule (+0.43). Right: naive annualised daily excess Sharpe ratio for the rule, constant-exposure control, DBB buy and hold, and inverted gate before and after 2020.

Table 2 details the monthly return split. Across all 239 months, DBB earned an average excess return of +0.89% a month (median +0.75%) during the 132 in-market months versus −0.80% (median −1.05%) during the 107 out-of-market months. That spread is +1.68 percentage points a month (Welch $t = +2.11$). The separation holds in both halves of the sample. In 2007–2019, the spread is +1.69 points a month ($t = +1.55$, permutation $p = 0.039$). In 2020–2026 (84 months: 36 in, 48 out), DBB earned +1.76% a month in-market versus −0.38% out-of-market (+2.14 points, $t = +1.82$). Only 2.10% of 2,000 random permutations and 3 of 83 circular shifts ($p = 0.0476$) match the rule's post-2020 monthly Sharpe of +0.84.

**Table 2.** Monthly DBB excess returns over Treasury bills in in-market versus out-of-market months, with permutation (2,000 draws, seed 1) and circular-shift placebo $p$-values.

| Window | In / Out months | Mean in (median) | Mean out (median) | Spread | Welch $t$ | Monthly SR | Perm $p$ | Shift $p$ |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2007–2026 | 132 / 107 | +0.89% (+0.75%) | −0.80% (−1.05%) | +1.68% | +2.11 | +0.43 | 0.0095 | 0.0251 (5/238) |
| 2007–2019 | 96 / 59 | +0.56% (+0.66%) | −1.13% (−1.82%) | +1.69% | +1.55 | +0.28 | 0.0385 | 0.0903 (13/154) |
| 2020–2026 | 36 / 48 | +1.76% (+2.10%) | −0.38% (−0.49%) | +2.14% | +1.82 | +0.84 | 0.0210 | 0.0476 (3/83) |

Although the monthly gate separates returns consistently, episode-level inspection reveals high concentration in two major monetary tightening cycles. Table 3 summarises five stress windows. During the 2008 global financial crisis (June 2008 to March 2009), the rule stayed out on 80% of days and gained +12.4% while DBB fell −43.8% and the 55.4% control fell −25.6%. During the 2011 ECB rate hikes, it lost −4.2% against DBB's −23.6%. During the 2022–2023 ECB tightening cycle (April 2022 to February 2024, 461 trading days), the rule stayed in Treasury bills on 460 of 461 days (99.8%), exiting DBB on 1 April 2022. Over that span it earned +8.1% (bills +7.8%) while DBB fell −27.5% and the 55.4% control fell −12.6%.

**Table 3.** Cumulative returns across five macro stress windows, net of costs before tax.

| Episode | Dates | Days (in %) | Rule (net) | DBB B&H | Control 55.4% | Bills |
| --- | --- | --- | --- | --- | --- | --- |
| 2008 GFC | 2008-06-01 to 2009-03-31 | 210 (20%) | +12.4% | −43.8% | −25.6% | +0.7% |
| 2011 ECB Hikes | 2011-04-01 to 2011-12-31 | 190 (22%) | −4.2% | −23.6% | −13.2% | +0.0% |
| 2015 Commodity Slump | 2015-05-01 to 2016-01-31 | 189 (43%) | −13.6% | −28.6% | −16.7% | +0.1% |
| 2020 Covid Krone Defence | 2020-01-02 to 2020-09-01 | 169 (1%) | +1.2% | +4.9% | +3.1% | +0.4% |
| 2022–2023 ECB Tightening | 2022-04-01 to 2024-02-01 | 461 (0%) | +8.1% | −27.5% | −12.6% | +7.8% |

The 2020 Covid exit clarifies a nuance noted in the strategy's own write-up. The rule stepped into bills on 3 January 2020 after a 5-basis-point drift in the Danish interbank rate from −0.45% to −0.40% in late 2019. Danmarks Nationalbank then hiked rates in March 2020 to defend the krone peg, keeping the rule out until September 2020. That exit spared the book from the March 2020 crash, but because DBB rebounded above its January level by September, the rule actually trailed DBB over the full January–September span (+1.2% vs +4.9%). The post-2020 return advantage therefore comes from four winning in-market trades alongside sitting in bills through 2022–2023. Those four trades earned +7.5% (September 2020 to February 2021), +12.3% (April to June 2021), +25.2% (August 2021 to April 2022), and +30.1% (February 2024 to November 2025).

## How fragile are the verdict, multiple testing, and UK tax?

The protocol version 11 verdict is internally stable on the single-strategy post-2020 window, yet fragile under cross-strategy multiple testing, heavy tails, and UK taxation.

**StepM stability and raw-versus-excess reporting.** On the 1,746 post-2020 daily excess returns, StepM passes 10 of 10 bootstrap seeds at both 10% and 5% FWER. It also passes all 6 tested block/lag pairs from $(5, 5)$ to $(63, 21)$ at both levels, and passes all 7 leave-one-year-out tests across 2020–2026. Even dropping 2022 leaves naive Sharpe at +0.67 and single-trial PSR at 0.954. One reporting discrepancy merits correction: the backtest's `out of sample` summary and the strategy's specification quote a post-2020 Sharpe of +1.04 against DBB's +0.49. Those figures are computed on *raw* returns without subtracting Treasury bills. Subtracting bills reduces the post-2020 Sharpe to +0.79 Lo-adjusted (+0.75 naive) against DBB's +0.34 (+0.33 naive). The harness's DSR (0.981) and StepM test correctly read excess returns over bills.

**Autocorrelation and heavy lower tail.** Daily excess returns exhibit statistically significant negative lag-1 autocorrelation ($\rho_1 = -0.0711$ full sample, Ljung–Box $p = 0.00058$, and $\rho_1 = -0.0511$ post-2020), mirroring DBB's own short-term mean reversion ($\rho_1 = -0.0821$ full sample). Under Lo's (2002) formula, negative autocorrelation raises the annualisation factor $\eta(252, \rho_1)/\sqrt{252}$ to 1.074 full sample and 1.052 post-2020, modestly lifting reported Sharpe ratios above naive $\sqrt{252}$ scaling. More concerning is the harness's failed tail-exponent warning: the strategy's lower tail exponent is $2.33 \pm 0.15$, more than two standard errors below 4. Because Bailey and López de Prado's (2014) DSR variance formula assumes a finite fourth moment, a lower tail exponent below 4 implies that sample kurtosis understates tail risk and that DSR = 0.981 may overstate statistical confidence.

**Cross-strategy multiple testing across the five rate-easing units.** The harness computes DSR = 0.981 over $N = 1$ trial because `dbb-danish-rate-easing` is the sole member of its named family. However, the same dependency-graph research programme tested five strategies of the exact same rate-easing template across different assets and money-market rates. Figure 3 and Table 4 show all five units. Four of the five were rejected (`hyg-uk-rate-easing`, `efa-euro-rate-easing`, `chf-us-rate-easing`, and `hyg-euro-rate-easing`), with post-2020 naive excess Sharpes between +0.07 and +0.16. Only `dbb-danish-rate-easing` passed (+0.75).

![Figure 3. Only one of five rate-easing strategies passes, and post-2020 DSR falls below 0.95 once three or more trials are counted.](media/siblings_and_dsr.svg)

**Figure 3.** Left: post-2020 naive daily excess Sharpe ratios and verdicts for all five `*-rate-easing` strategies in the repository. Right: post-2020 deflated Sharpe ratio for `dbb-danish-rate-easing` as a function of trial count $N$ (log scale), computed with the empirical cross-sectional Sharpe variance of the five sibling units (annualised standard deviation 0.282). The dashed line marks the 0.95 threshold.

**Table 4.** All five `*-rate-easing` strategies in the repository, ordered by post-2020 naive daily excess Sharpe ratio.

| Strategy | Verdict | Full-sample Lo SR | Benchmark Lo SR | Post-2020 excess SR (naive) | Recorded DSR |
| --- | --- | --- | --- | --- | --- |
| `dbb-danish-rate-easing` | paper trade | +0.44 | +0.09 | +0.75 | 0.981 |
| `hyg-uk-rate-easing` | rejected | +0.33 | +0.26 | +0.16 | 0.634 |
| `efa-euro-rate-easing` | rejected | +0.40 | +0.33 | +0.15 | 0.678 |
| `chf-us-rate-easing` | rejected | +0.06 | +0.04 | +0.11 | 0.621 |
| `hyg-euro-rate-easing` | rejected | +0.32 | +0.26 | +0.07 | 0.533 |

We compute the empirical cross-sectional variance of those five units' post-2020 excess Sharpe ratios (daily variance $3.15 \times 10^{-4}$, annualised standard deviation 0.282). Under that variance, the post-2020 DSR drops from 0.981 at $N = 1$ to 0.951 at $N = 2$, 0.919 at $N = 3$, and **0.871 at $N = 5$**. At larger trial counts, DSR falls further to 0.797 ($N = 10$), 0.718 ($N = 20$), and 0.613 ($N = 50$). Treating the five sibling rate-easing units as one research family would therefore fail the 0.95 DSR gate and revert the verdict to "rejected".

**UK tax drag and competitor test.** Before tax, the rule beat DBB by +0.011% a day (+4.31 percentage points of CAGR) in 2020–2026. Under the harness's UK tax regime, realised capital gains on exits and income tax on Treasury bill interest are taxed immediately. Buy-and-hold DBB defers all capital gains tax because its position stays open at the end of the backtest. That asymmetry flips post-2020 mean excess from +0.011% a day before tax to −0.0009% a day after tax. Protocol version 11 promoted the unit only because its after-tax excess Sharpe ratio still beat DBB by +0.008087 a day (+0.128 annualised). In addition, the strategy fails the repository's gold competitor test (mean excess over GLD is −0.0197% a day), and its five-factor plus momentum alpha (+4.69% $\pm$ 3.24% a year) is not statistically distinct from zero at two standard errors.

## What must paper trading show, and for how long?

We apply the power framework of [How long must a paper trade run?](../paper-trading-length/README.md) at 80% statistical power and a one-sided 5% significance level. Table 5 reports the forward years needed to confirm the rule's Sharpe ratio against zero and against DBB (or a constant-exposure control). The paired calculations account for the empirical daily excess-return correlation ($\rho = 0.702$ full sample, $\rho = 0.629$ post-2020).

**Table 5.** Forward paper-trading horizon required at 80% power (one-sided $\alpha = 0.05$) to confirm positive excess Sharpe or a paired Sharpe lead over DBB / constant-exposure control.

| Hypothesis tested | Assumed annualised SR or lead | Paired $\rho$ | Years required |
| --- | --- | --- | --- |
| Positive Sharpe vs 0 (post-2020 rate) | +0.748 | — | 11.1 |
| Positive Sharpe vs 0 (full-sample rate) | +0.406 | — | 37.5 |
| Paired lead vs DBB, pre-tax (post-2020) | +0.416 | 0.629 | 26.5 |
| Paired lead vs DBB, pre-tax (full-sample) | +0.320 | 0.702 | 36.1 |
| Paired lead vs DBB, after UK tax (post-2020) | +0.128 | 0.629 | 278.4 |

Even at the optimistic post-2020 pre-tax Sharpe lead (+0.416), confirming that the gate beats DBB or a constant-exposure control in live paper trading requires **26.5 years**. At the full-sample rate (+0.320), it requires **36.1 years**, and after UK tax (+0.128), **278.4 years**. The rule averages fewer than one trade a year (19 trades in 19.9 years, and only 4 in-market trades in 2020–2026). A one-to-two-year paper trade will observe at most one or two transitions and cannot statistically confirm the edge.

Paper trading must therefore serve an operational and refutation role rather than a statistical proof:

- **Execution and data integrity:** Confirm over at least 12 monthly rebalances that FRED `IR3TIB01DKM156N` release dates, publication lags, and revisions match the backtest assumptions. Confirm also that realised DBB fill spreads stay below Carver's (2015) cost ceiling of 0.13 Sharpe a year.
- **Regime monitoring:** Record whether exits coincide with genuine European monetary tightening rather than low-rate noise (such as the 5-basis-point drift in late 2019).
- **Refutation criteria:** Retire or demote the strategy if realised trading costs exceed 0.13 Sharpe a year, or if post-2020 cumulative Sharpe falls below the constant-exposure control across a full rate cycle. Retire it also if a daily Danmarks Nationalbank series (`nationalbanken-rates`) shows that the OECD publication lag drove spurious timing.

## Discussion

The empirical verdict on `dbb-danish-rate-easing` stands in sharp contrast to [`futures-risk-parity-commodities`](../futures-risk-parity-commodities/README.md). In that earlier protocol version 11 paper, the rule's Sharpe lead vanished after 2010 and was beaten by volatility-matched buy and hold. Here, the macro gate genuinely outperforms constant-exposure and volatility-matched controls in both 2007–2019 and 2020–2026, beats 99% of random monthly gates, and passes every StepM robustness test. The economic mechanism—stepping out of industrial metals during European monetary tightening—operated cleanly in 2008, 2011, and 2022–2023.

Yet genuine historical timing value does not make the strategy an unambiguous live candidate. Three structural risks remain. First, cross-strategy selection across the five `*-rate-easing` units reduces post-2020 DSR to 0.871, consistent with Harvey and Liu's (2015) warning that single-family trial counts understate search across templates. Second, near zero or negative interest rates, a 5-basis-point money-market drift triggers an exit without any central bank tightening. That flaw occurred in January 2020 and in the rejected `efa-euro-rate-easing` unit from 2014 to 2018. Third, for a taxable UK individual, capital gains realisation and bill-interest taxation erase the entire post-2020 mean return advantage over buy and hold, leaving only lower volatility.

Capacity and crowding are modest concerns for a small family office. DBB is a liquid NYSE Arca ETF tracking major LME industrial metal futures, and the strategy trades fewer than once a year on average, so market impact is negligible at modest capital. However, DBB carries a 0.75% expense ratio, futures-roll drag, and severe single-day tail risk. For example, DBB fell −8.37% (7.6$\sigma$) on 9 March 2022 during the London Metal Exchange nickel crisis, before a monthly lagged rate filter could react.

## Limitations

- **Cross-strategy selection:** The harness treats `dbb-danish-rate-easing` as a single-trial family ($N = 1$), ignoring the four rejected `*-rate-easing` strategies built from the same dependency-graph template.
- **Small count of tightening cycles and post-2020 trades:** DBB starts in 2007, covering only three major ECB tightening cycles (2007–2008, 2011, and 2022–2023) and only four post-2020 in-market trades.
- **OECD monthly publication lag and zero threshold:** Reading monthly-average OECD rates a month late delays exits at cycle turns, while a zero-threshold difference reacts to minor money-market noise when rates are near zero.
- **Heavy lower tail and percentile bootstrap intervals:** DBB's lower tail exponent ($2.33 \pm 0.15$) violates the finite-fourth-moment assumption behind DSR, and percentile block bootstrap intervals may be narrower than studentised intervals.
- **Tax-regime specificity:** After-tax results apply UK individual rules with unsold terminal benchmark gains. A tax-advantaged account or a different jurisdiction would preserve the pre-tax +4.31% annual CAGR lead after 2020.

## Conclusion

The Danish money-market rate gate on DBB adds genuine timing value at matched exposure across both 2007–2019 and 2020–2026, compounding 1 to 3.83 versus 1.46 for a constant 55.4% exposure control and beating 99% of random monthly gates. However, the protocol version 11 "paper trade" verdict counts only one trial while four sibling rate-easing units were rejected, dropping post-2020 DSR to 0.871 at $N = 5$. The post-2020 record also relies on four trades, faces a heavy lower tail, and loses its mean excess return to UK tax drag. Because confirming the Sharpe lead in live paper trading requires 26.5 years before tax and 278.4 years after UK tax, paper trading can confirm execution and data lag discipline but cannot statistically establish the edge before live capital allocation.

## References

- Bailey, D. H., & López de Prado, M. (2014). *The deflated Sharpe ratio: Correcting for selection bias, backtest overfitting and non-normality*. Journal of Portfolio Management, 40(5), 94–107. [https://doi.org/10.3905/jpm.2014.40.5.094](https://doi.org/10.3905/jpm.2014.40.5.094)
- Benjamini, Y., & Hochberg, Y. (1995). *Controlling the false discovery rate: A practical and powerful approach to multiple testing*. Journal of the Royal Statistical Society: Series B (Methodological), 57(1), 289–300. [https://doi.org/10.1111/j.2517-6161.1995.tb02031.x](https://doi.org/10.1111/j.2517-6161.1995.tb02031.x)
- Carver, R. (2015). *Systematic trading*. Harriman House. [https://qoppac.blogspot.com/p/systematic-trading-start-here.html](https://qoppac.blogspot.com/p/systematic-trading-start-here.html)
- Falck, A., Rej, A., & Thesmar, D. (2022). *When do systematic strategies decay?* Quantitative Finance, 22(11), 1955–1969. [https://doi.org/10.1080/14697688.2022.2098810](https://doi.org/10.1080/14697688.2022.2098810)
- Gorton, G., & Rouwenhorst, K. G. (2006). *Facts and fantasies about commodity futures*. Financial Analysts Journal, 62(2), 47–68. [https://doi.org/10.2469/faj.v62.n2.4083](https://doi.org/10.2469/faj.v62.n2.4083)
- Harvey, C. R., & Liu, Y. (2015). *Backtesting*. The Journal of Portfolio Management, 42(1), 13–28. [https://doi.org/10.3905/jpm.2015.42.1.013](https://doi.org/10.3905/jpm.2015.42.1.013)
- Ledoit, O., & Wolf, M. (2008). *Robust performance hypothesis testing with the Sharpe ratio*. Journal of Empirical Finance, 15(5), 850–859. [https://doi.org/10.1016/j.jempfin.2008.03.002](https://doi.org/10.1016/j.jempfin.2008.03.002)
- Lo, A. W. (2002). *The statistics of Sharpe ratios*. Financial Analysts Journal, 58(4), 36–52. [https://doi.org/10.2469/faj.v58.n4.2453](https://doi.org/10.2469/faj.v58.n4.2453)
- Newey, W. K., & West, K. D. (1987). *A simple, positive semi-definite, heteroskedasticity and autocorrelation consistent covariance matrix*. Econometrica, 55(3), 703–708. [https://doi.org/10.2307/1913610](https://doi.org/10.2307/1913610)
- Politis, D. N., & Romano, J. P. (1992). *A circular block-resampling procedure for stationary data*. In R. LePage & L. Billard (Eds.), Exploring the Limits of Bootstrap (pp. 263–270). Wiley. [https://www.stat.purdue.edu/research/technical-reports/1991](https://www.stat.purdue.edu/research/technical-reports/1991)
- Romano, J. P., & Wolf, M. (2005). *Stepwise multiple testing as formalized data snooping*. Econometrica, 73(4), 1237–1282. [https://doi.org/10.1111/j.1468-0262.2005.00615.x](https://doi.org/10.1111/j.1468-0262.2005.00615.x)

## Appendices

### Appendix A: Reproducing the study

All calculations read committed backtest files under `backtests/` with fixed seeds (seed 0 for circular block bootstraps and StepM grid runs, seed 1 for monthly permutations, seeds 0–9 for StepM seed stability). Reproduce `results.jsonl` and all three figures with:

```bash
uv run python scripts/dbb_danish_rate_easing_study.py
uv run python scripts/paper_figures.py
```

The study reads `backtests/dbb-danish-rate-easing.json` plus the four rejected sibling rate-easing records (`efa-euro-rate-easing.json`, `hyg-uk-rate-easing.json`, `hyg-euro-rate-easing.json`, and `chf-us-rate-easing.json`). Market data originate from Yahoo Finance (`DBB`, unlicensed public feed) and FRED (`IR3TIB01DKM156N` from OECD, `DTB3` from the Federal Reserve, subject to FRED terms of use).

### Appendix B: All 19 in-market trades

| Trade | Era | Start | End | Days | Rule return | DBB return | Bills return |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Pre | 2008-03-04 | 2008-06-02 | 63 | −14.39% | −13.87% | +0.36% |
| 2 | Pre | 2009-02-03 | 2010-12-01 | 462 | +90.59% | +97.08% | +0.27% |
| 3 | Pre | 2011-11-02 | 2013-04-01 | 352 | −10.94% | −10.43% | +0.11% |
| 4 | Pre | 2013-05-02 | 2013-09-04 | 87 | +1.16% | +0.49% | +0.02% |
| 5 | Pre | 2014-03-04 | 2014-11-04 | 172 | +7.01% | +5.81% | +0.02% |
| 6 | Pre | 2014-12-02 | 2015-03-02 | 61 | −9.82% | −9.68% | +0.01% |
| 7 | Pre | 2015-04-02 | 2015-07-01 | 63 | −4.16% | −3.81% | +0.00% |
| 8 | Pre | 2015-08-04 | 2015-09-01 | 21 | −3.43% | −3.20% | +0.01% |
| 9 | Pre | 2016-01-05 | 2016-03-01 | 39 | +6.50% | +6.99% | +0.04% |
| 10 | Pre | 2016-05-03 | 2017-01-03 | 170 | +13.28% | +12.47% | +0.23% |
| 11 | Pre | 2017-02-02 | 2017-08-01 | 125 | +2.22% | +2.58% | +0.42% |
| 12 | Pre | 2017-10-03 | 2018-02-01 | 84 | +7.69% | +8.05% | +0.43% |
| 13 | Pre | 2018-05-02 | 2018-06-04 | 23 | +1.01% | +2.54% | +0.18% |
| 14 | Pre | 2018-08-02 | 2019-02-01 | 126 | +0.78% | +1.02% | +1.15% |
| 15 | Span | 2019-05-02 | 2020-01-03 | 171 | −5.63% | −5.36% | +1.32% |
| 16 | Post | 2020-09-02 | 2021-02-01 | 104 | +7.54% | +7.47% | +0.04% |
| 17 | Post | 2021-04-05 | 2021-06-01 | 41 | +12.34% | +12.85% | +0.00% |
| 18 | Post | 2021-08-03 | 2022-04-01 | 169 | +25.20% | +25.61% | +0.09% |
| 19 | Post | 2024-02-02 | 2025-11-04 | 441 | +30.06% | +28.74% | +8.48% |

### Appendix C: Calendar-year returns

| Year | In-market | Rule (net) | DBB B&H | Control 55.4% | Bills |
| --- | --- | --- | --- | --- | --- |
| 2007 | 0% | +4.09% | +0.87% | +3.14% | +4.09% |
| 2008 | 25% | −13.73% | −44.49% | −25.91% | +1.46% |
| 2009 | 92% | +92.57% | +88.92% | +44.81% | +0.15% |
| 2010 | 92% | −1.37% | +8.58% | +5.85% | +0.14% |
| 2011 | 16% | −4.21% | −23.66% | −13.12% | +0.06% |
| 2012 | 100% | +3.38% | +3.38% | +2.34% | +0.09% |
| 2013 | 59% | −9.14% | −12.55% | −6.83% | +0.06% |
| 2014 | 77% | +1.55% | −5.69% | −2.94% | +0.03% |
| 2015 | 49% | −12.44% | −25.28% | −14.50% | +0.05% |
| 2016 | 83% | +21.26% | +25.59% | +14.04% | +0.32% |
| 2017 | 75% | +7.17% | +30.09% | +16.53% | +0.94% |
| 2018 | 59% | −1.90% | −19.65% | −10.32% | +1.98% |
| 2019 | 76% | −0.42% | −1.42% | +0.35% | +2.12% |
| 2020 | 34% | +11.51% | +15.53% | +8.93% | +0.38% |
| 2021 | 66% | +16.60% | +28.97% | +15.78% | +0.05% |
| 2022 | 25% | +18.68% | −11.92% | −5.13% | +2.02% |
| 2023 | 0% | +5.24% | +0.07% | +2.74% | +5.24% |
| 2024 | 91% | +13.06% | +7.15% | +6.71% | +5.22% |
| 2025 | 84% | +16.20% | +24.50% | +15.33% | +4.21% |
| 2026 | 0% | +3.66% | −3.79% | −0.05% | +3.66% |

## Addenda

### 2026-12-20

**The verdict is now candidate, for its monthly Sharpe gap (#3583).** From protocol version 14 (#3583), the gate "excess after costs and tax" tests the gap of the Sharpe ratios on returns compounded by calendar month. It passes only when a one-sided test finds the gap above 0 at the 10% level. Before, any gap per period above 0 passed. On the rerun at the record's time, the rule's monthly Sharpe ratio over the bills, after costs and tax, beats its benchmark's by 0.054, with a one-sided p-value of 0.32 over 84 months. So its verdict is now *candidate*. Its other gates still pass.

### 2026-12-24

**The studentised test does not separate the rule from DBB at the 5% level (#4022).** The paper gives percentile intervals for its differences of Sharpe ratios, not the studentised bootstrap of Ledoit and Wolf (2008, [review](../../docs/literature/sharpe-ratio-difference-test.md)). We ran that test on the paper's own returns, with 4,999 draws in the same blocks. The study's rerun gives each published interval again. Over 2007 to 2026 the two-sided p-value of the rule's lead is 0.07 on days, in blocks of 63 days, and 0.10 on months. From 2020 it is 0.24 on both. Each published interval also includes zero, so no conclusion changes. The p-values are in `rerun.jsonl`, and `scripts/studentised_gap.py` is the test.

### 2026-12-27

**DBB now pays its quoted spread from 2024 (#4485).** The backtest charged DBB a spread estimated from its daily ranges, which is mostly volatility. From 2024-01-01 it now pays 5 basis points, Invesco's 30-day median on 2026-12-24. Before 2024 the estimate stays. In the backtest's rerun as of the same time, the net Sharpe ratio is 0.419, not 0.417, the total cost is 25.5% of capital, not 26.6%, and the verdict is still "candidate". The run behind this paper is older than the harness's price impact (#3492), so the rerun also holds that and other later changes. The other figures in this paper keep the runs that they came from.

### 2027-01-01

**The Danish rate no longer has holes in 2014 and 2026 (#2764).** ALFRED kept no vintage of the rate for January to August 2014, nor for February to June 2026. So the rule read a rate that was months old. The store now dates each of these values by the series' usual lag, which is an estimate. The rule then holds bills, not DBB, from March to November 2014 (trade 5 in the appendix), and holds DBB in April 2026. In the backtest's rerun as of the same time, the net Sharpe ratio is 0.409, not 0.419, the return a year is +6.57%, not +6.73%, and the largest loss is 36.7%, not 32.4%. From 2020-01-01, the Sharpe ratio is 1.06, not 1.02. The verdict is still "candidate". The other figures in this paper keep the runs that they came from.
