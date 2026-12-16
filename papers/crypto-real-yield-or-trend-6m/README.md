# Bitcoin and Ether Under Real-Yield and Six-Month Trend Gating: Bear-Market Value, Post-2021 Collapse

We evaluate [`crypto-real-yield-or-trend-6m`](https://open-familyoffice.com/strategies/crypto-real-yield-or-trend-6m.html), a monthly long-only Bitcoin and Ether strategy. The rule exits each coin to three-month Treasury bills only when the 10-year TIPS real yield rises over 126 business days and the coin closes below its 182-day moving average. On Coinbase Exchange daily data from 2016-02-02 to 2026-12-12 (3,967 bars), the rule earns a "paper trade" verdict under protocol version 11. Its Lo-adjusted net Sharpe ratio reaches +1.28 (+1.21 naive) against +1.09 (+1.02 naive) for monthly-reset 1/N buy and hold, cutting maximum drawdown from −87.62% to −64.68% at 69.30% mean gross exposure. Against a constant 69.30% matched-exposure control, the gate multiplies wealth by 6.02x (546.33x against 90.80x, Newey–West $t = +2.32$, $p = 0.020$) and beats 97.15% of 2,000 random monthly gates ($p = 0.029$). Five caveats qualify that verdict. First, the paired daily Sharpe lead of +0.190 sits inside a 30-day block bootstrap 95% confidence interval of −0.153 to +0.554 ($P(\Delta\mathrm{SR} \le 0) = 15.1\%$), and 16 of 130 circular shifts match its monthly Sharpe ($p = 0.130$). Second, on the common sample from 2017-04-01 that removes an early Ether warm-up gap, the six-month rule beats its ten-month sibling by only +0.045 Sharpe ($P(\Delta\mathrm{SR} \le 0) = 26.2\%$, needing 151.3 years at 80% power). Third, leave-one-year-out checks show the 2018 and 2022 bear exits carry half the full-sample lead, whereas the 2023 recovery whipsaw costs 56.64 percentage points. Fourth, after the publication of Karau (2021) on 2021-11-19, the rule trails its matched-exposure control in wealth (0.65x against 0.85x), Sharpe (−0.088 against +0.021), and drawdown (−64.68% against −58.44%). It passes StepM on 0 of 10 seeds and falls to a Deflated Sharpe Ratio of 0.421 at $N = 1$. Fifth, proving the paired Sharpe lead at 80% power takes 46.5 years before tax and 82.3 years after UK tax.

**Status:** Published 2026-12-15. Changes since are in the addenda at the end.

## Introduction

Macroeconomic filters for cryptocurrency portfolios face a basic attribution problem. Holding Bitcoin and Ether in Treasury bills during tightening episodes lowers average market exposure. Lower exposure mechanically shrinks drawdowns and shifts compound growth even when the timing signal has no predictive skill. When an evaluation protocol promotes a low-exposure rule on Sharpe ratios over Treasury bills rather than raw mean excess returns, a strategy can pass every backtest gate without adding value over a static portfolio at the *same* exposure.

The strategy `crypto-real-yield-or-trend-6m` illustrates that problem directly. Under protocol version 11, which compares after-tax Sharpe ratios over Treasury bills rather than mean excess returns, the strategy moved from "candidate" to "paper trade". It earned that promotion despite a negative mean excess return of −0.000088 a day against monthly-reset 1/N buy and hold. Its committed thesis also proposed a specific mechanism: shortening the trend window from ten months (`crypto-real-yield-or-trend`) to six months should bring the rule back into crypto sooner during the 2023 recovery. Yet the two rules begin holding Ether four months apart because their warm-up windows differ. That gap leaves open whether the shorter window added timing skill or merely captured Ether's early 2017 rally.

This paper audits the strategy against the project's research agenda on macro-gated crypto timing ([Research questions, Question 13](../../docs/research-questions.md)). Our contributions are:

- We test `crypto-real-yield-or-trend-6m` against constant matched-exposure (69.30%), matched-volatility (83.87%), and inverted-gate controls across the full sample, the common 2017-04-01 sample, the 2020 regime split, and the post-Karau (2021) window.
- We isolate the warm-up confound against the ten-month sibling `crypto-real-yield-or-trend` on their 3,543 shared daily bars from 2017-04-01 to 2026-12-12.
- We quantify timing skill and fragility using 2,000 random monthly permutations, 130 circular shifts, leave-one-year-out checks across all 11 calendar years, and six crisis windows.
- We measure statistical survival under Romano–Wolf StepM across 10 seeds and 6 block-lag pairs, Deflated Sharpe Ratio sensitivity across both the four-trial family and 22 crypto-macro peers, and 80%-power paper-trading horizons before and after UK tax.

## Related work

Two strands of outside literature motivate this rule and set the standard for testing it. First, Karau (2021) estimates a weekly proxy structural vector autoregression from June 2013 to June 2021. He finds that European Central Bank tightening lowers Bitcoin valuations whereas Federal Reserve tightening raises them, attributing the U.S. sign to emerging-market demand for global digital cash. That result warns against a naive real-yield gate that sells Bitcoin whenever U.S. real rates rise. Indeed, the family's first trial, `crypto-real-yield-falling`, exited whenever the 10-year TIPS yield rose over 21 days and failed backtesting with a net Sharpe ratio of +0.55. Adding a price-trend gate follows Faber (2007), who shows on five traditional asset classes that stepping into cash only when price falls below its long-run moving average cuts drawdowns while preserving equity-like compounding. Here, we combine Karau's (2021) observation with a six-month variant of Faber's (2007) trend filter, a combination neither source tests directly.

Second, our evaluation follows asset-pricing and multiple-testing standards for noisy, fat-tailed return series. Liu and Tsyvinski (2021) and Liu et al. (2022) document that cryptocurrency returns respond primarily to crypto-specific momentum and network factors rather than standard equity risk premia, with extreme volatility and skewness. DeMiguel et al. (2009) establish equal-weighted 1/N allocation as the benchmark that active rules must beat net of estimation error. Because this rule is the fourth trial in its family and one of 22 crypto-macro rules in the repository, we apply Lo (2002) autocorrelation adjustments and Ledoit and Wolf (2008) paired Sharpe tests with Politis and Romano (1992) circular-block bootstraps. We also compute Newey and West (1987) heteroskedasticity- and autocorrelation-consistent standard errors, Romano and Wolf (2005) stepwise multiple testing (StepM), and the Bailey and López de Prado (2014) Deflated Sharpe Ratio (DSR). We frame trading-cost drag against Carver (2015) and survivorship risk against Ammann et al. (2022).

## Method

### Strategy rule and economic mechanism

The strategy trades two spot cryptocurrencies on Coinbase Exchange, `BTC-USD` and `ETH-USD`, on a monthly rebalance schedule ([`strategies/crypto-real-yield-or-trend-6m.html`](https://open-familyoffice.com/strategies/crypto-real-yield-or-trend-6m.html)). Each coin has its own independent gate capped at half the portfolio ($w_i \in \{0, 0.5\}$), and any gated-off half sits in three-month U.S. Treasury bills (FRED `DTB3`). At the opening of each month $m$, the strategy holds coin $i$ at weight 0.5 if and only if:

$$
y(t) - y(t - 126) \le 0 \quad \lor \quad P(i,t) > \frac{1}{182}\sum_{k=0}^{181} P(i,t-k)
$$

Here $y(t)$ denotes FRED's 10-year Treasury Inflation-Indexed Security constant-maturity yield (`DFII10`) as known at bar $t$ (vintage-safe). The 126 daily values approximate six calendar months of U.S. business days, and $P(i,t)$ is coin $i$'s daily close over 182 calendar days (half of 365 days). Thus the portfolio takes three gross exposure states: 100% (both coins active), 50% (one coin active, one in bills), or 0% (both in bills).

The economic claim treats non-cash-flowing digital assets as long-duration speculative claims that suffer when real discount rates climb. Under the rule, that headwind triggers an exit only when falling prices show that sellers are winning rather than buyers absorbing the tightening as in Karau (2021). Leveraged or passive holders who stay invested through macro-driven bear markets (such as 2018 and 2022) lose to the rule. Conversely, the strategy loses during fast recoveries when rising real yields coincide with brief price dips below the six-month mean.

### Data, costs, tax regime, and controls

All calculations read the committed backtest `backtests/crypto-real-yield-or-trend-6m.json` (`2016-02-02` to `2026-12-12`, $T = 3,967$ daily bars, 10.87 years) alongside its three family siblings and 18 broader crypto-macro peers. Returns in the committed series are net of range-estimated Coinbase transaction costs before tax. Those costs consume 4% of pre-cost Sharpe, well inside the one-third limit of Carver (2015). The harness applies UK capital-gains tax inside its verdict check. Under UK tax, the strategy's Sharpe ratio over bills beats the monthly-reset 1/N benchmark by +0.007493 a day, whereas its mean after-tax excess return is −0.000088 a day. Because Coinbase's `ETH-USD` history begins on `2016-05-18`, the 182-bar mean warms up on `2016-11-15` (holding only `BTC-USD` at 50% cap from February to November 2016). By contrast, the ten-month sibling's 304-bar mean warms up on `2017-03-17`.

To separate timing skill from static de-risking, we construct three controls from the benchmark return $r_{b,t}$ and daily bill return $r_{f,t}$:

$$
r_{\mathrm{exp}}(t) = \bar{w}\,r_b(t) + (1 - \bar{w})\,r_f(t), \qquad
r_{\mathrm{vol}}(t) = w_{\sigma}\,r_b(t) + (1 - w_{\sigma})\,r_f(t), \qquad
r_{\mathrm{inv}}(t) = I(t)\,r_b(t) + (1 - I(t))\,r_f(t)
$$

Here $\bar{w} = 0.6930$ is the strategy's recorded full-sample mean gross exposure, and $w_{\sigma} = \hat{\sigma}(r_s - r_f) / \hat{\sigma}(r_b - r_f) = 0.8387$ matches full-sample excess volatility. The indicator $I(t)$ equals 1 on the 922 days (23.24% of the sample) when both coins sit in bills, and 0 otherwise. Because no outside paper tests this combined rule, the strategy specification carries no formal `source` date. We therefore test three pre-registered splits: the common sibling sample from `2017-04-01` (3,543 bars), the `2020-01-01` post-Covid split (1,429 before, 2,538 after), and the `2021-11-19` publication date of Karau (2021) (2,118 before, 1,849 after).

### Statistical tests and paper-trading length

For every window and control, we compute annualized naive Sharpe $\widehat{\mathrm{SR}} = (\bar{e}/\hat{\sigma}_e)\sqrt{365}$ and Lo (2002) autocorrelation-adjusted Sharpe $\widehat{\mathrm{SR}}_{\mathrm{Lo}}$. We pair those metrics with 30-day circular-block bootstraps of $\Delta\mathrm{SR}$ using 5,000 draws and seed 0 (Politis & Romano, 1992, Ledoit & Wolf, 2008). We also compute 10-lag Newey–West HAC $t$-statistics on daily return differences (Newey & West, 1987). Across the 131 calendar months (100 active, 31 all-bills), we run 2,000 random monthly permutations (seed 1) and all 130 circular shifts. We test Romano–Wolf StepM (Romano & Wolf, 2005) across 10 seeds and 6 `(block, lags)` pairs at 10% and 5% family-wise error rates. We also compute the Bailey and López de Prado (2014) Deflated Sharpe Ratio across $N \in [1, 50]$ trials using both the four-trial family Sharpe standard deviation (0.316) and the 22-peer crypto-macro standard deviation (0.346). Finally, following the project's `paper-trading-length` methodology, the horizon in years needed for 80% power at a one-sided 5% level ($z_{0.95} + z_{0.80} = 2.4865$) to establish a paired Sharpe difference $\Delta\mathrm{SR}$ between two correlated series ($\rho$) is:

$$
T_{80\%} = 2(1 - \rho)\left(\frac{z_{0.95} + z_{0.80}}{\Delta\mathrm{SR}}\right)^2
$$

AI agents generated and audited the study scripts, figures, and prose under maintainer review, with no model listed as an author.

## Does the gate add value at matched exposure?

On the full 2016–2026 sample, the gate adds substantial compound wealth and reduces drawdown relative to both buy and hold and static matched-exposure controls. However, daily paired Sharpe uncertainty remains wide. Table 1 reports performance across the full sample and the five subwindows, and Figure 1 traces weekly wealth and drawdown across three macro eras.

| Window | Run | Days | Wealth | CAGR | Naive Sharpe | Lo Sharpe | Max DD | Exposure |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2016–2026 (full) | Strategy, net | 3,967 | 546.33x | +78.60% | +1.214 | +1.284 | −64.68% | 69.3% |
| 2016–2026 (full) | 1/N benchmark | 3,967 | 237.65x | +65.43% | +1.024 | +1.086 | −87.62% | 100.0% |
| 2016–2026 (full) | Matched exposure | 3,967 | 90.80x | +51.41% | +1.024 | +1.086 | −74.40% | 69.3% |
| 2016–2026 (full) | Matched volatility | 3,967 | 154.07x | +58.96% | +1.024 | +1.086 | −81.70% | 83.9% |
| 2016–2026 (full) | Inverted gate | 3,967 | 0.48x | −6.48% | −0.104 | −0.110 | −89.88% | 23.2% |
| 2017-04–2026 (common) | Strategy, net | 3,543 | 122.90x | +64.16% | +1.067 | +1.132 | −64.68% | 74.0% |
| 2017-04–2026 (common) | Matched exposure | 3,543 | 28.93x | +41.43% | +0.884 | +0.938 | −74.40% | 69.3% |
| 2016–2019 (pre-2020) | Strategy, net | 1,429 | 48.58x | +169.62% | +1.766 | +1.779 | −63.93% | 76.5% |
| 2016–2019 (pre-2020) | Matched exposure | 1,429 | 12.12x | +89.11% | +1.371 | +1.421 | −74.40% | 69.3% |
| 2020–2026 (post-2020) | Strategy, net | 2,538 | 11.25x | +41.63% | +0.851 | +0.937 | −64.68% | 76.9% |
| 2020–2026 (post-2020) | Matched exposure | 2,538 | 7.49x | +33.60% | +0.793 | +0.858 | −61.08% | 69.3% |
| 2016–2021 (pre-Karau) | Strategy, net | 2,118 | 839.39x | +219.08% | +1.921 | +2.063 | −64.17% | 84.1% |
| 2016–2021 (pre-Karau) | Matched exposure | 2,118 | 107.13x | +123.78% | +1.651 | +1.782 | −74.40% | 69.3% |
| 2021–2026 (post-Karau) | Strategy, net | 1,849 | 0.65x | −8.13% | −0.088 | −0.090 | −64.68% | 68.3% |
| 2021–2026 (post-Karau) | Matched exposure | 1,849 | 0.85x | −3.21% | +0.021 | +0.022 | −58.44% | 69.3% |

**Table 1.** Strategy, benchmark, matched-exposure (69.30%), matched-volatility (83.87%), and inverted-gate performance across six time windows on Coinbase daily bars, net of estimated costs before tax. Subwindow strategy exposure reports active-day fraction. Full-sample strategy exposure is the recorded mean gross exposure (69.30%).

At the strategy's exact 69.30% mean gross exposure, a static portfolio of 69.30% monthly-reset 1/N and 30.70% bills compounds 1 to 90.80x (+51.41% a year, maximum drawdown −74.40%). The gate instead compounds 1 to 546.33x (+78.60% a year, maximum drawdown −64.68%). That 6.02x wealth ratio carries a Newey–West HAC $t$-statistic of +2.32 ($p = 0.020$) on daily excess returns over the control. Against the 83.87% volatility-matched control (154.07x, +58.96% a year, drawdown −81.70%), the gate finishes 3.55x ahead (HAC $t = +1.17$, $p = 0.242$). Crucially, the inverted gate holds the two coins only during the 922 days when the strategy sits completely in bills. That inverted portfolio loses more than half its capital (0.48x, −6.48% a year, naive Sharpe −0.104, drawdown −89.88%), giving a paired Sharpe advantage of +1.318 ($95\%$ CI $[+0.320, +2.299]$, $P(\Delta\mathrm{SR} \le 0) = 0.4\%$, HAC $t = +3.55$).

![Cumulative wealth on a log scale and drawdown from peak for crypto-real-yield-or-trend-6m, its 69.3% matched-exposure control, and monthly-reset 1/N buy and hold from 2016 to 2026](media/wealth.svg)

**Figure 1.** Animated cumulative growth of 1 (top, $\log_{10}$ scale) and drawdown from peak (bottom) from 2016-02-02 to 2026-12-12, net of Coinbase costs before tax. Vertical lines mark the 2017-04-01 common sibling opening and the 2021-11-19 publication of Karau (2021).

Yet two findings temper the full-sample wealth ratio. First, the paired daily Sharpe lead of +0.190 over both the benchmark and the constant-exposure controls has a 30-day block bootstrap 95% interval of −0.153 to +0.554, with 15.1% of draws at or below zero. That uncertainty matches the harness's exposure-null check, which returns $p = 0.058$ (94.3rd percentile) and disqualifies the rule from the project's shared pool. Second, the strategy's full-sample maximum drawdown of −64.68% did not occur in 2018 or 2022. It occurred at the end of the sample, from `2025-08-13` (1,538.91x) to `2026-11-20` (543.49x), when the rule stayed mostly invested during a steep crypto decline. Factor regressions show substantial equity-beta and momentum exposure. Under Fama–French five-factor plus momentum regressions ($N = 2,703$ equity trading days, $R^2 = 0.061$), annualized alpha is +68.91% ($\mathrm{SE} = 19.29\%$), with significant loadings on `Mkt-RF` (+0.71, $\mathrm{SE} = 0.17$), `SMB` (+0.34, $\mathrm{SE} = 0.14$), and `Mom` (+0.18, $\mathrm{SE} = 0.06$).

## Does the shorter moving average beat the ten-month sibling?

Removing the four-month Ether warm-up gap eliminates most of the headline advantage of the six-month moving average over the ten-month sibling `crypto-real-yield-or-trend`. Table 2 lists all four trials in the `crypto-real-yield-falling` family from each unit's committed backtest JSON.

| Strategy (trial) | Verdict | Lo Sharpe | CAGR | Max DD | Exposure | DSR | Exposure null $p$ |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `crypto-real-yield-falling` (1) | Rejected | +0.552 | +15.50% | −79.57% | 43.9% | 0.741 | 0.749 |
| `crypto-real-yield-shock` (2) | Candidate | +1.093 | +62.54% | −87.62% | 85.0% | 0.994 | 0.684 |
| `crypto-real-yield-or-trend` (3, 10m) | Candidate | +1.098 | +60.39% | −73.72% | 72.4% | 0.991 | 0.265 |
| `crypto-real-yield-or-trend-6m` (4, 6m) | Paper trade | +1.285 | +78.69% | −64.68% | 69.3% | 0.999 | 0.058 |

**Table 2.** Full-sample backtest metrics across the four sequential trials in the `crypto-real-yield-falling` family, from each unit's committed backtest JSON.

On their full respective backtest windows, the six-month rule leads the ten-month sibling by +0.187 in Lo Sharpe (+1.285 against +1.098) and +18.30 percentage points in annualized return (+78.69% against +60.39%). However, Coinbase's `ETH-USD` history begins on `2016-05-18`. The 182-bar moving average lets the six-month rule buy Ether in December 2016 near USD 8, whereas the 304-bar mean locks the ten-month rule out of Ether until April 2017 near USD 51. That warm-up offset accounts for most of the 2017 return gap (+3,828.19% against +1,440.98%).

When we align both rules on their 3,543 common daily bars from `2017-04-01` onward, the six-month rule compounds 1 to 122.90x (+64.16% a year, naive Sharpe +1.067, drawdown −64.68%). Over the same dates, the ten-month rule compounds 1 to 99.05x (+60.55% a year, naive Sharpe +1.022, drawdown −73.72%). The common-sample wealth ratio is only 1.24x, and the paired Sharpe difference shrinks to +0.045 ($95\%$ block-bootstrap CI $[−0.085, +0.185]$, $P(\Delta\mathrm{SR} \le 0) = 26.2\%$, HAC $t = +0.32$, $p = 0.747$). Daily excess returns of the two siblings correlate at $\rho = 0.976$.

The mechanism behind that modest common-sample edge also contradicts the thesis's stated motivation. The thesis shortened the trend window to re-enter earlier during the 2023 recovery. Yet in 2023 the six-month rule returned only +23.28% against +46.26% for the ten-month rule and +121.67% for buy and hold. It missed January's rally and whipsawed back to bills in September and October 2023. Instead, the six-month rule earned its common-sample lead by exiting faster in 2018 (−45.81% against −60.75%) and 2022 (−28.64% against −35.88%), and by avoiding Ether during part of 2024 (+102.13% against +80.24%).

## Does timing survive random gates, shifts, and regime splits?

Monthly timing tests and regime splits reveal a sharp divide between pre-2021 bear-market protection and post-2021 deterioration. Across all 131 calendar months (100 active, 31 all-bills), benchmark excess returns average +9.31% a month when the gate is active against −1.18% when both coins sit in bills. That +10.50 percentage-point monthly gap gives a Welch $t$-statistic of +2.24 and a permutation $p$-value of 0.019. In 2,000 random monthly permutations holding 100 of 131 months, the observed monthly Sharpe of 1.046 beats 97.15% of random gates ($p = 0.029$), and the monthly wealth ratio of 5.53x beats 97.40% ($p = 0.026$).

![Monthly placebo histogram with circular shifts and subwindow naive Sharpe ratios for crypto-real-yield-or-trend-6m versus its 69.3% control](media/placebo_and_regimes.svg)

**Figure 2.** Left: distribution of monthly Sharpe ratios across 2,000 random 100-of-131 monthly gates (teal bars) and 130 circular shifts (orange ticks) against the observed gate (1.05, blue line). Right: naive annualized Sharpe ratio of the strategy (blue) versus its 69.3% matched-exposure control (teal) across six time windows.

Circular shifts and chronological splits tell a far more cautious story (Figure 2). The strategy's all-bills months cluster into long multi-month spells: 10 consecutive months across `2018-04` to `2019-01`, 9 consecutive months across `2022-02` to `2022-10` (plus `2022-12` and `2023-01`), and 5 consecutive months across `2026-04` to `2026-08` (plus `2026-12`). Preserving that spell structure under circular shifts produces 16 of 130 shifted gates that match or beat the observed monthly Sharpe ($p = 0.130$, maximum shifted Sharpe 1.40, monthly gap shift $p = 0.145$). More critically, the timing gap fades after 2020 and reverses after the publication of Karau (2021) on `2021-11-19`:

- **Pre-2020 versus 2020–2026:** Before 2020 (36 active, 11 idle months), the monthly active-minus-idle gap is +21.90 percentage points (Welch $t = +2.40$, permutation $p = 0.014$). Over that span, the daily paired Sharpe lead over matched exposure is +0.396 (HAC $t = +2.20$, $p = 0.028$). From 2020 to 2026 (64 active, 20 idle months), the monthly gap shrinks to +4.14 percentage points (Welch $t = +0.80$, permutation $p = 0.226$). Over that window, the daily paired Sharpe lead falls to +0.058 ($95\%$ CI $[−0.345, +0.475]$, $P(\Delta\mathrm{SR} \le 0) = 39.2\%$, HAC $t = +1.09$).
- **Pre-Karau versus post-Karau (2021-11-19):** Before Karau (2021) (59 active, 11 idle months), the strategy compounds 1 to 839.39x against 107.13x for the matched-exposure control (7.84x ratio, $\Delta\mathrm{SR} = +0.270$, HAC $t = +3.27$, $p = 0.001$). Its pre-Karau monthly gap reaches +21.80 percentage points (Welch $t = +2.68$, permutation $p = 0.005$). Over the five years after Karau (2021) (1,849 daily bars, 41 active and 20 idle months), the strategy loses money and trails every control. It ends at 0.65x (−8.13% a year, naive Sharpe −0.088, max drawdown −64.68%) against 0.85x (−3.21% a year, naive Sharpe +0.021, max drawdown −58.44%) for the 69.3% control ($\Delta\mathrm{SR} = −0.109$, $P(\Delta\mathrm{SR} \le 0) = 62.9\%$, HAC $t = −0.35$). Even the inverted gate outperforms it post-Karau (1.12x, +2.18% a year, Sharpe +0.127), and the monthly gap turns negative at −1.71 percentage points (Welch $t = −0.33$, permutation $p = 0.650$).

Leave-one-year-out checks (Figure 3, left) show that no single year is solely responsible for the full-sample Sharpe lead. Dropping any one of the 11 calendar years leaves $\Delta\mathrm{SR}$ positive between +0.096 and +0.281. However, two bear-market years carry roughly half the entire edge: dropping 2018 cuts $\Delta\mathrm{SR}$ from +0.190 to +0.098, and dropping 2022 cuts it to +0.096. Conversely, dropping the 2023 whipsaw raises $\Delta\mathrm{SR}$ to +0.281 and lifts the wealth ratio to 8.78x. Crisis windows (Appendix Table A2) reinforce this pattern. The gate protects capital during the 2018 crypto winter (−50.77% against −61.94% control) and the 2022 tightening crash (−28.64% against −48.90% control). It stays fully invested through the 2020 Covid crash (−21.69% against −10.90% control) and the 2020–2021 rally (+1,247.63% against +599.24% control). It then lags badly in the 2023 recovery (+23.28% against +79.91% control) and suffers a −63.38% drop (−64.68% drawdown) during the 2025–2026 downturn against −48.21% for the control.

## Does the verdict survive StepM, family deflation, and paper-trading power?

The strategy's full-sample multiple-testing credentials are strong, but they vanish post-Karau and require decades of live paper trading to prove against matched exposure. Table 3 reports StepM stability, DSR sensitivity, and 80%-power paper-trading horizons.

| Check | Full 2016–2026 | Common 2017-04+ | Post-Karau 2021-11+ |
| --- | ---: | ---: | ---: |
| StepM passes (10 seeds, $\alpha = 0.10$ / $0.05$) | 10/10 and 10/10 | 10/10 and 10/10 | 0/10 and 0/10 |
| StepM passes (6 block-lag pairs, $\alpha = 0.10$ / $0.05$) | 6/6 and 6/6 | 6/6 and 6/6 | 0/6 and 0/6 |
| DSR at $N = 1$ | 1.000 | 0.999 | 0.421 |
| DSR at $N = 4$ (family $\sigma = 0.316$ / 22-peer $\sigma = 0.346$) | 0.998 / 0.997 | 0.988 / 0.985 | 0.172 / 0.155 |
| DSR at $N = 22$ (22-peer $\sigma = 0.346$) | 0.961 | 0.888 | 0.044 |
| DSR at $N = 50$ (22-peer $\sigma = 0.346$) | 0.918 | 0.805 | 0.024 |

**Table 3.** Romano–Wolf StepM stability (against zero excess return) and Bailey–López de Prado Deflated Sharpe Ratio across trial counts $N$ and time windows.

On the full sample and the 2017-04+ common sample, StepM rejects zero excess return on 10 of 10 random seeds and 6 of 6 `(block, lags)` pairs at both 10% and 5% family-wise error rates. Under the 22-peer empirical Sharpe standard deviation ($\sigma = 0.346$), full-sample DSR stays above the 0.95 bar through $N = 22$ trials (0.961) before dipping to 0.947 at $N = 30$ and 0.918 at $N = 50$ (Figure 3, right). On the common 2017-04+ sample, however, DSR drops below 0.95 by $N = 12$ (0.934) and falls to 0.888 at $N = 22$. Post-Karau, StepM fails every seed (0/10) and every block-lag specification (0/6). Under the 22-peer pool, post-Karau DSR collapses to 0.421 at $N = 1$, 0.155 at $N = 4$, and 0.044 at $N = 22$ (0.172 at $N = 4$ under the four-trial family pool).

![Leave-one-year-out paired Sharpe lead and Deflated Sharpe Ratio sensitivity across trial counts for crypto-real-yield-or-trend-6m](media/loyo_and_dsr.svg)

**Figure 3.** Left: paired Sharpe lead ($\Delta\mathrm{SR}$) against the 69.3% control when dropping each calendar year. Orange bars mark 2018 (+0.098) and 2022 (+0.096). Right: Deflated Sharpe Ratio across effective trial counts $N = 1$ to $50$ under the 22-peer Sharpe standard deviation (0.346) for the full sample, 2017-04+ common sample, and post-Karau window.

Paper-trading power calculations highlight the gap between proving positive crypto beta and proving genuine timing skill. Showing that the strategy beats Treasury bills alone ($\mathrm{SR} = +1.214$ naive, $+1.284$ Lo, skewness −0.15, Pearson kurtosis 16.47) takes 4.3 years (3.8 years using the Lo Sharpe). Establishing the paired Sharpe lead over the 69.3% matched-exposure control ($\Delta\mathrm{SR} = +0.190$, daily correlation $\rho = 0.864$) at 80% power requires **46.5 years** before tax. Under UK capital-gains tax, the after-tax Sharpe advantage over the benchmark shrinks to $0.007493\sqrt{365} = +0.143$ a year, which pushes the required horizon to **82.3 years**. Distinguishing the six-month moving average from its ten-month sibling on the common sample ($\Delta\mathrm{SR} = +0.045$, $\rho = 0.976$) would require **151.3 years**.

## Discussion

Taken together, the evidence explains both why `crypto-real-yield-or-trend-6m` earned a "paper trade" verdict under protocol version 11 and why that verdict warrants skepticism before capital allocation. Unlike pure exposure-scaling illusions, the combined real-yield and trend gate genuinely added full-sample value at matched exposure. It multiplied wealth 6.02x over a constant 69.3% allocation, beat 97.15% of random monthly gates, and avoided the worst of both 2018 and 2022. Because the strategy enters only 8 active spells over 10.87 years, trading costs absorb just 4% of pre-cost Sharpe, far cleaner than the rapid-switching first trial (`crypto-real-yield-falling`), whose Coinbase costs consume 26% of pre-cost Sharpe.

Yet three structural weaknesses undermine the case for live deployment. First, the rule's Sharpe lead over its ten-month sibling is mostly a warm-up artifact from buying Ether four months earlier in late 2016. On aligned dates from April 2017, the two rules correlate at 0.976 and differ by an insignificant +0.045 Sharpe. Second, the mechanism failed to work as hypothesized: the shorter six-month mean hurt rather than helped during the 2023 recovery, losing 56.64 percentage points to the matched-exposure control through whipsaw exits. Third, the entire edge belongs to the pre-2022 regime. Across the five years since Karau (2021) (1,849 daily bars), the rule lost 35% of its capital (0.65x), suffered its worst full-sample drawdown (−64.68% in 2025–2026), and trailed both a constant 69.3% control (0.85x) and its own inverted gate (1.12x).

What could make the strategy fail in live trading? Capacity is unlikely to bind at family-office scale for monthly spot BTC and ETH trades on Coinbase, and estimated spread drag stays small at 4% of pre-cost Sharpe. The primary failure modes are regime shift and crowding. If Bitcoin and Ether continue trading as institutional risk assets whose drawdowns occur during falling or flat real yields (as in 2025–2026), the conjunctive real-yield gate stays open during crashes while closing during choppy rate-normalization recoveries (as in 2023). Tax friction compounds that risk: realizing gains on bear-market exits in taxable UK accounts cuts the paired Sharpe lead by 25% (from +0.190 to +0.143) and extends the confirmation horizon from 46.5 years to 82.3 years.

Because proving the timing edge at 80% power takes 46.5 to 82.3 years, paper trading cannot serve as a statistically powered confirmation test. Instead, an 18- to 24-month paper-trading gate should act as an operational and falsification check. That phase should measure realized Coinbase execution slippage against range-estimated costs and audit vintage-safe `DFII10` availability at monthly rebalance boundaries. We should refute and demote the rule if realized trailing Sharpe over bills stays negative or trails the 69.3% matched-exposure control across a full tightening-or-drawdown cycle, or if realized transaction costs exceed 15% of pre-cost Sharpe.

## Limitations

- **Survivorship and two-coin concentration:** The universe contains only `BTC-USD` and `ETH-USD`, both ex-post survivors of the 2016–2026 crypto market (Ammann et al., 2022). Results may not generalize to broader digital-asset baskets.
- **Heavy-tailed inference:** The backtest's lower tail exponent is $2.47 \pm 0.18$, more than two standard errors below 4, so asymptotic kurtosis-based Sharpe standard errors and DSR formulas may understate tail uncertainty.
- **Only three tightening cycles:** Over 10.87 years, the rule experiences only eight active spells and three macro tightening episodes (2018, 2022, 2023), limiting effective degrees of freedom as reflected in the 0.130 circular-shift $p$-value.
- **Range-estimated spreads:** The harness estimates Coinbase transaction costs from daily bar ranges rather than historical quoted order-book spreads. Although slow monthly turnover keeps cost drag at 4% of pre-cost Sharpe, actual slippage during stressed exits (such as March 2020 or November 2022) could exceed range estimates.
- **Fixed single parameter set:** The study evaluates the committed `(126, 0, 182)` specification without sweeping neighboring windows, and uses the full-sample 69.30% constant weight as the matched-exposure control across subwindows.

## Conclusion

The strategy `crypto-real-yield-or-trend-6m` adds genuine full-sample value at matched exposure, compounding 6.02x more wealth than a static 69.30% allocation while avoiding the worst of 2018 and 2022. Yet its "paper trade" verdict rests on fragile foundations. Its advantage over the ten-month sibling is largely a late-2016 Ether warm-up artifact, and its 2023 recovery behavior contradicts its own thesis. Its paired Sharpe lead (+0.190) is statistically indistinguishable from zero at 95% confidence and fails the circular-shift placebo ($p = 0.130$). Over the five years since Karau (2021), it trailed both a static matched-exposure control and its own inverted gate. It should remain in paper trading strictly as an execution and falsification monitor rather than a candidate for near-term live capital.

## References

- Ammann, M., Burdorf, T., Liebi, L. J., & Stöckl, S. (2022). *Survivorship and delisting bias in cryptocurrency markets*. Working paper, University of St. Gallen. [Literature review](../../docs/literature/crypto-survivorship-bias.md).
- Bailey, D. H., & López de Prado, M. (2014). *The deflated Sharpe ratio: correcting for selection bias, backtest overfitting, and non-normality*. Journal of Portfolio Management, 40(5), 94–107. [Literature review](../../docs/literature/deflated-sharpe-ratio.md).
- Carver, R. (2015). *Systematic trading: a unique new method for designing trading and investing systems*. Harriman House. [Literature review](../../docs/literature/systematic-trading-carver.md).
- DeMiguel, V., Garlappi, L., & Uppal, R. (2009). *Optimal versus naive diversification: how inefficient is the 1/N portfolio strategy?* Review of Financial Studies, 22(5), 1915–1953. [Literature review](../../docs/literature/optimal-versus-naive-diversification.md).
- Faber, M. T. (2007). *A quantitative approach to tactical asset allocation*. The Journal of Wealth Management, 9(4), 69–79. [DOI 10.3905/jwm.2007.674809](https://doi.org/10.3905/jwm.2007.674809).
- Karau, S. (2021). *Monetary policy and Bitcoin*. Deutsche Bundesbank Discussion Paper No. 41/2021, 19 November 2021. [RePEc:zbw:bubdps:412021](https://econpapers.repec.org/RePEc:zbw:bubdps:412021).
- Ledoit, O., & Wolf, M. (2008). *Robust performance hypothesis testing with the Sharpe ratio*. Journal of Empirical Finance, 15(5), 850–859. [Literature review](../../docs/literature/sharpe-ratio-difference-test.md).
- Liu, Y., & Tsyvinski, A. (2021). *Risks and returns of cryptocurrency*. Review of Financial Studies, 34(6), 2689–2727. [DOI 10.1093/rfs/hhaa113](https://doi.org/10.1093/rfs/hhaa113).
- Liu, Y., Tsyvinski, A., & Wu, X. (2022). *Common risk factors in cryptocurrency*. Journal of Finance, 77(2), 1133–1177. [Literature review](../../docs/literature/crypto-risk-factors.md).
- Lo, A. W. (2002). *The statistics of Sharpe ratios*. Financial Analysts Journal, 58(4), 36–52. [Literature review](../../docs/literature/statistics-of-sharpe-ratios.md).
- Newey, W. K., & West, K. D. (1987). *A simple, positive semi-definite, heteroskedasticity and autocorrelation consistent covariance matrix*. Econometrica, 55(3), 703–708. [Literature review](../../docs/literature/newey-west-hac.md).
- Politis, D. N., & Romano, J. P. (1992). *A circular block-resampling procedure for stationary data*. In Exploring the Limits of Bootstrap (pp. 263–270). [Literature review](../../docs/literature/circular-block-bootstrap.md).
- Romano, J. P., & Wolf, M. (2005). *Stepwise multiple testing as formalized data snooping*. Econometrica, 73(4), 1237–1282. [Literature review](../../docs/literature/stepwise-multiple-testing.md).

## Appendices

### Appendix A: Reproducibility

The study script generates all numbers deterministically from the committed backtest JSON files (`backtests/crypto-real-yield-or-trend-6m.json` and 21 crypto-macro peers). Fixed NumPy seeds control every resampling step: seed 0 for 5,000-draw 30-day circular-block bootstraps, seed 1 for 2,000-draw monthly permutations, and seeds 0 through 9 for StepM:

```bash
uv run python -m scripts.crypto_real_yield_or_trend_6m_study
uv run python scripts/paper_figures.py
```

### Appendix B: Calendar-year and crisis-window breakdown

| Year | Active | Strategy (6m) | Sibling (10m) | 1/N benchmark | 69.3% control | 6m − control |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2016 | 100.0% | +64.82% | +36.83% | +52.03% | +37.75% | +27.08% |
| 2017 | 100.0% | +3,828.19% | +1,440.98% | +4,468.17% | +1,478.34% | +2,349.86% |
| 2018 | 24.9% | −45.81% | −60.75% | −75.85% | −58.76% | +12.95% |
| 2019 | 83.0% | +38.46% | +45.64% | +40.93% | +35.14% | +3.31% |
| 2020 | 100.0% | +396.74% | +396.74% | +396.74% | +232.08% | +164.66% |
| 2021 | 100.0% | +186.98% | +200.79% | +200.79% | +134.36% | +52.62% |
| 2022 | 17.0% | −28.64% | −35.88% | −65.45% | −48.90% | +20.26% |
| 2023 | 75.1% | +23.28% | +46.26% | +121.67% | +79.91% | −56.64% |
| 2024 | 100.0% | +102.13% | +80.24% | +80.24% | +57.88% | +44.24% |
| 2025 | 91.8% | −16.81% | −11.06% | −6.04% | +0.28% | −17.09% |
| 2026 | 53.2% | −46.66% | −46.63% | −48.12% | −33.85% | −12.81% |

**Table A1.** Calendar-year net returns. Year 2016 begins `2016-02-02` for 6m and `2016-06-02` for 10m, and 2026 ends `2026-12-12`.

| Crisis or regime window | Dates | Active | Strategy | Strategy DD | 1/N bench | 69.3% ctrl | Control DD |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2018 crypto winter | `2018-02-01`–`2018-12-31` | 18.0% | −50.77% | −51.53% | −78.06% | −61.94% | −69.69% |
| 2020 Covid crash | `2020-02-19`–`2020-04-30` | 100.0% | −21.69% | −57.22% | −21.69% | −10.90% | −42.40% |
| 2020–2021 rally | `2020-05-01`–`2021-11-10` | 100.0% | +1,247.63% | −47.65% | +1,312.49% | +599.24% | −38.79% |
| 2022 tightening | `2022-01-01`–`2022-12-31` | 17.0% | −28.64% | −34.96% | −65.45% | −48.90% | −52.71% |
| 2023 recovery | `2023-01-01`–`2023-12-31` | 75.1% | +23.28% | −21.82% | +121.67% | +79.91% | −14.97% |
| 2025–2026 drawdown | `2025-08-13`–`2026-12-12` | 66.7% | −63.38% | −64.68% | −64.38% | −48.21% | −52.90% |

**Table A2.** Strategy, benchmark, and 69.3% matched-exposure control returns and maximum drawdowns across six crypto market episodes.

### Appendix C: Recorded active spells

| Spell | First bar | Last bar | Days | Strategy return | 1/N return | Bills return |
| ---: | --- | --- | ---: | ---: | ---: | ---: |
| 1 | `2016-02-02` | `2018-04-01` | 790 | +3,414.68% | +3,669.91% | +1.64% |
| 2 | `2019-02-02` | `2019-03-02` | 29 | +14.44% | +17.68% | +0.19% |
| 3 | `2019-04-02` | `2022-02-01` | 1,037 | +1,277.38% | +1,423.04% | +1.95% |
| 4 | `2022-11-02` | `2022-12-01` | 30 | −10.02% | −18.17% | +0.34% |
| 5 | `2023-02-02` | `2023-09-03` | 214 | +1.59% | +4.47% | +3.03% |
| 6 | `2023-11-02` | `2025-04-01` | 517 | +94.97% | +58.82% | +7.25% |
| 7 | `2025-05-02` | `2026-04-02` | 336 | −23.20% | −10.09% | +3.70% |
| 8 | `2026-09-02` | `2026-12-02` | 92 | −28.78% | −28.06% | +1.03% |

**Table A3.** All eight recorded active spells from `backtests/crypto-real-yield-or-trend-6m.json`.

## Addenda

### 2026-12-16

**The verdict is now candidate, for its drawdown (#3118).** From protocol version 13 (#3118), a paper trade's maximum drawdown must be at most 50%, or at most 50% once vol-targeted to its benchmark's volatility. On the rerun of 16 December 2026, the rule's maximum drawdown is 64.7%. The rule is already less volatile than its benchmark, so vol-targeting does not scale it down, and the exemption does not apply. So its verdict is now *candidate*. Its other checks still pass.
