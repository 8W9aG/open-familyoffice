# Does Betting Against Beta Survive Financing, Borrow Fees and a Large-Cap Universe?

Frazzini and Pedersen (2014) reported strong risk-adjusted returns for Betting Against Beta (BAB) before trading or financing costs. We test whether BAB passes this repository's point-in-time evaluation harness (decision rule version 5, judged against cash) after Interactive Brokers commissions, estimated bid-ask spreads, a 1.50% margin spread, a 0.20% borrow fee and segregated short collateral. We test five universes spanning 23 to 34 years of daily data: 16 country exchange-traded funds (ETFs), nine US sector ETFs, five US Treasury ETFs, seven US bond ETFs and 101 survivor-biased S&P 100 stocks. Every pre-registered baseline fails to beat three-month Treasury bills net of IBKR costs. Annualised net excess returns are −3.41% (Sharpe ratio −0.28) on countries, +0.03% (0.00) on sectors, −1.08% (−0.15) on Treasuries, −1.35% (−0.13) on broader bonds and −5.15% (−0.27) on S&P 100 stocks. Removing shrinkage on Treasuries restores 4.2× gross leverage, where IBKR costs drive net excess return down to −4.13% a year (Sharpe ratio −0.80). Across 50 construction trials logged in the trial ledger, only one variant (unshrunk 1-year S&P 100 BAB, on a survivor-biased universe) reaches a standalone paper trade verdict, and multiple-testing deflation rejects all 50 trials. Over 354 overlapping months (1997–2026), Yahoo S&P 100 BAB correlates at 0.58 with AQR's published all-CRSP US BAB factor yet trails it by 0.91% a month gross. That gap is consistent with evidence that BAB returns reside mainly in microcaps and do not survive liquid large-cap universes and realistic financing costs.

**Status:** Published 2026-12-01. Changes since are in the addenda at the end.

## Introduction

Leverage-constrained investors who seek higher expected returns often buy high-beta assets instead of levering low-beta assets. Frazzini and Pedersen (2014) formalised this mechanism in the Betting Against Beta (BAB) factor, which buys a levered low-beta portfolio and sells short a de-levered high-beta portfolio so each leg has an ex-ante beta of 1. In their December 2010 working paper (NBER w16601), they reported gross annualised Sharpe ratios of 0.75 on US stocks, 0.85 on US Treasuries and 0.51 on equity index futures.

Those gross figures leave two practical questions open for an implementable portfolio. First, BAB requires substantial leverage on the low-beta leg — roughly 1.5× capital in US stocks and 2.7× to 4.8× capital in US Treasuries — beside continuous short selling and monthly rebalancing. A real brokerage account charges bid-ask spreads, commissions, a margin spread over Treasury bills on borrowed cash, a borrow fee on shorts and a rebate haircut on segregated short proceeds. Second, Novy-Marx and Velikov (2022) showed that rank weighting puts heavy capital into microcaps, while Frazzini and Pedersen's own largest-size decile earned an insignificant alpha. Public, liquid universes consist of ETFs and large-capitalisation stocks rather than microcaps.

This paper evaluates BAB on what an open, point-in-time research stack can obtain and price. We fixed the baseline rule from Frazzini and Pedersen's working paper before running any backtest. We logged every construction variant in the repository's trial ledger and judged every run under decision rule version 5 with cash as the named benchmark.

Our contributions are:

- A point-in-time backtest of the pre-registered BAB rule across five accessible universes — 16 country ETFs, nine US sector ETFs, five US Treasury ETFs, seven US bond ETFs and 101 survivor-biased S&P 100 stocks — spanning 1992–2026.
- A cost decomposition separating bid-ask spreads and commissions, Interactive Brokers (IBKR) prime-broker-netted carry, and segregated retail short-sale collateral with reduced or zero cash rebates.
- A 50-trial construction sweep in the trial ledger contrasting Frazzini and Pedersen's rule with a simplified dollar-neutral benchmark adapted from Novy-Marx and Velikov, showing how deflation overturns a standalone false positive.
- An analysis of funding-stress regimes across lagged VIX terciles and crisis windows, plus a 354-month validation against AQR's published all-CRSP US BAB factor before and after publication.

This paper answers research question 9 in [`docs/research-questions.md`](../../docs/research-questions.md) (issue #588).

## Related work

Frazzini and Pedersen (2014) studied BAB in their December 2010 working paper (NBER w16601, later published in revised form, [review](../../docs/literature/betting-against-beta.md)). Their datasets span CRSP common stocks (1926–2009), 19 other MSCI developed markets, CRSP Fama Treasury portfolios, Barclays credit indices and private AQR futures data. Their main tables charge no trading cost, no short borrow fee and no rebate haircut. Their sole funding test replaces Treasury bills with LIBOR, trimming US stock BAB excess return by only 0.04% a month. Notably, their Appendix Table B5 reports that within the largest US size decile, monthly excess return falls to 0.13% ($t = 1.01$) and four-factor alpha falls to 0.15% ($t = 1.24$), neither significant.

Novy-Marx and Velikov (2022) examined BAB on US stocks from 1968 to 2017 in their November 2018 working paper ([review](../../docs/literature/betting-against-betting-against-beta.md)). They showed that rank weights closely mimic equal weights, committing $1.05 per dollar of BAB to stocks in the bottom 1% of market capitalisation. Switching to value weights halves the gross Sharpe ratio from 1.08 to 0.49 and renders the five-factor alpha insignificant ($t = 1.63$). Using their earlier transaction-cost estimates (Novy-Marx & Velikov, 2016, [review](../../docs/literature/trading-costs-anomalies.md)), they reported 215% annual turnover and 0.60% monthly trading costs, leaving no significant generalised five-factor alpha net of costs. They also argued that dividing legs by noisy estimated betas creates conditional market tilts. They recommended benchmarking exotic beta-arbitrage constructions against a standard rule built from five-year ordinary least squares (OLS) betas, value or rank-and-capitalisation weights, and a market hedge estimated from the portfolio's own trailing-year returns.

Our evaluation framework draws on multiple-testing methods to guard against data snooping. We deflate Sharpe ratios across logged trials with the Deflated Sharpe Ratio (DSR) of Bailey and López de Prado (2014, [review](../../docs/literature/deflated-sharpe-ratio.md)). We control the family-wise error rate across trials with the studentised StepM procedure of Romano and Wolf (2005, [review](../../docs/literature/stepwise-multiple-testing.md)). Standard errors for daily excess returns and betas use the heteroskedasticity- and autocorrelation-consistent (HAC) estimator of Newey and West (1987, [review](../../docs/literature/newey-west-hac.md)). Jensen et al. (2023) showed that low-risk factors can fail on raw returns while still earning a positive alpha ([review](../../docs/literature/jkp-replication-crisis.md)). That finding motivated decision rule version 5, where a market-neutral strategy names cash as its benchmark while still reporting excess over its market's main competitor (`SPY` or `AGG`) as a non-gating warning. Finally, McLean and Pontiff (2016) documented post-publication return decay across 97 anomalies ([review](../../docs/literature/post-publication-decay.md)), motivating our post-2010 split of AQR's published BAB series.

## Method

**Terms and definitions.** We define each measure used in this paper before presenting results. The *excess return* on trading day $t$ is the portfolio's net return minus the daily three-month Treasury bill return $r_{f,t}$. The *annualised excess Sharpe ratio* is $\bar e / \sigma_e \cdot \sqrt{N_{\text{yr}}}$, where $\bar e$ and $\sigma_e$ are the sample mean and population standard deviation of daily excess returns and $N_{\text{yr}}$ is the observed trading days per year. *Maximum drawdown* is the largest peak-to-trough fractional fall in cumulative net equity. *Annualised turnover* is the mean daily sum of absolute weight changes multiplied by $N_{\text{yr}}$. *Look-ahead bias* arises when a rule reads data not public at the trade timestamp, and *survivorship bias* arises when a dataset omits delisted assets. *Data snooping* occurs when multiple rules or parameter sets are tested on one sample without adjusting inference for the search.

**Data and universes.** All daily prices and dividends come from Yahoo Finance (`yahoo-finance`, free access, derived publication only, survivor-biased for individual stocks) from 1 January 1992 through 30 September 2026. Daily bill rates for harness cash accounting come from FRED (`DTB3`), and volatility regimes use FRED (`VIXCLS`). Equity beta regressions use Kenneth French's daily US market excess return (`ff3.Mkt-RF`) and risk-free return (`ff3.RF`). External comparison uses AQR's public monthly US BAB factor (`aqr-data-library/bab.USA`, 1931–2026). Every run ends on 30 September 2026, the latest date covered by both French's library and AQR.

We evaluate five universes across two markets on the `ibkr-us-stocks` venue with monthly rebalancing:

- **Country ETFs (`countries`, 16 tickers, 1997–2026):** `EWA`, `EWC`, `EWG`, `EWH`, `EWI`, `EWJ`, `EWL`, `EWN`, `EWP`, `EWQ`, `EWS`, `EWU`, `EWW`, `EWY`, `EWZ` and `SPY`.
- **US sector ETFs (`sectors`, 9 tickers, 1999–2026):** `XLB`, `XLE`, `XLF`, `XLI`, `XLK`, `XLP`, `XLU`, `XLV` and `XLY`.
- **US Treasury maturity ETFs (`treasuries`, 5 tickers, 2003–2026):** `SHY`, `IEI`, `IEF`, `TLH` and `TLT`.
- **US Treasury and credit ETFs (`bonds_all`, 7 tickers, 2003–2026):** the five Treasury ETFs plus `LQD` and `HYG`.
- **Large-cap US stocks (`sp100`, 101 tickers, 1992–2026):** the 101 current S&P 100 members registered in the repository, carrying known survivorship bias because Yahoo Finance omits delisted stocks.

**Beta estimation and portfolio construction.** On the first trading day of each calendar month, we estimate each listed asset's beta strictly from daily excess returns ending prior to that bar. For asset $i$ with daily excess return $e_{i,s} = r_{i,s} - r_{f,s}$ and market excess return $m_s$, the lagged-beta regression over the trailing $W$ trading days with $L$ daily market lags is:

$$
e_{i,s} = \alpha_i + \sum_{k=0}^{L} \beta_{i,k}\, m_{s-k} + \varepsilon_{i,s}, \qquad \hat\beta_i^{\mathrm{TS}} = \sum_{k=0}^{L} \hat\beta_{i,k}.
$$

For equity universes, $m_s$ is `ff3.Mkt-RF`. For bond universes, we set $m_s$ to the equal-weighted daily excess return of the listed bond ETFs in that universe. We apply linear shrinkage toward 1 with weight $\lambda$ and a lower floor $\beta_{\min} = 0.20$:

$$
\hat\beta_i = \max\left(\beta_{\min},\, (1 - \lambda)\,\hat\beta_i^{\mathrm{TS}} + \lambda\right).
$$

The pre-registered baseline sets $W = 252$ trading days (at least 200 valid observations), $L = 5$ lags and $\lambda = 0.5$ from Frazzini and Pedersen's working paper. The floor $\beta_{\min} = 0.20$ caps single-leg leverage at 5.0×, just above the 4.8× Treasury upper bound in their working paper. Without that floor, unshrunk 1-year lagged regressions on US sectors hit 20× leverage and went bankrupt in simulation. That failure illustrates Novy-Marx and Velikov's (2022) warning about inverting noisy beta estimates.

At each monthly rebalance, qualifying assets are ranked by $\hat\beta_i$ with average ranks $z_i \in \{1, \dots, N\}$ and mean rank $\bar z = (N + 1)/2$. Assets with $z_i < \bar z$ form the low-beta leg with rank weights $w_i^L \propto (\bar z - z_i)$ summing to 1. Assets with $z_i > \bar z$ form the high-beta leg with rank weights $w_i^H \propto (z_i - \bar z)$ summing to 1. Letting $\beta^L = \sum_{i \in L} w_i^L \hat\beta_i$ and $\beta^H = \sum_{i \in H} w_i^H \hat\beta_i$, target weights are:

$$
w_i^{\mathrm{BAB}} = \begin{cases} +w_i^L / \beta^L & \text{if } z_i < \bar z, \\ -w_i^H / \beta^H & \text{if } z_i > \bar z, \\ 0 & \text{if } z_i = \bar z. \end{cases}
$$

By construction, the ex-ante market beta is $\beta^L / \beta^L - \beta^H / \beta^H = 0$, while total net weight is $L - S = 1/\beta^L - 1/\beta^H$. Inside the harness simulator, idle cash $1 - (L - S)$ earns the daily `DTB3` bill return. Before costs, portfolio return therefore equals $r_{f,t} + \sum_i w_i (r_{i,t} - r_{f,t})$, matching Frazzini and Pedersen's zero-cost excess return plus cash.

**Cost model and segregated financing.** Every backtest begins with $100,000 on `ibkr-us-stocks`, which charges IBKR Pro Fixed commissions ($0.005 per share, minimum $1.00, maximum 1% of trade value). Each fill also pays half the monthly lagged close–high–low (CHL) spread estimated from daily closes, highs and lows in `open_familyoffice/spreads.py` (or a 1 bp quoted spread for `SPY` and `TLT`). Under the harness's default prime-broker-netted carry rule, net borrowed cash $\max(L - S - 1, 0)$ pays a 1.50% annual margin spread over bills on a 360-day basis. Short notional $S$ pays a 0.20% annual easy-to-borrow fee. Because short positions sit outside the harness's long-only tax matcher, all net returns are before tax.

Retail and small-account brokers rarely allow short proceeds to fund levered long positions without a rebate haircut. We therefore compute two stricter segregated-collateral adjustments on top of the netted IBKR run. In the *segregated 50 bp rebate* model, every dollar of long notional above 1 ($\max(L - 1, 0)$) pays the 1.50% margin spread and short proceeds suffer a 0.50% annual rebate haircut. In the *segregated zero-rebate* model, short proceeds earn 0% (forfeiting the full bill rate), matching IBKR's schedule on cash balances below $100,000.

**Decision rule and trial ledger.** Every run is evaluated under `verdict.PROTOCOL_VERSION = 5` with `benchmark: cash`. A strategy becomes a *candidate* if the look-ahead oracle passes, mean gross exposure is at least 1% and DSR is at least 0.95 (Bailey & López de Prado, 2014). A candidate advances to *paper trade* if StepM (Romano & Wolf, 2005) at a 10% family-wise error rate rejects zero on daily excess returns over bills ($r_t - r_{f,t}$) and mean excess over cash after costs is positive. Excess over each market's main competitor (`SPY` for equities, `AGG` for bonds) is reported as a non-gating warning. In Experiment 3, all 10 pre-registered construction variants per universe (50 trials total) are written to the trial ledger before computing any deflated verdict.

**Setup.** The model core is `scripts/bab_model.py`, the experiments are `scripts/bab_experiments.py` and `scripts/bab_trials.py` (fixed seed 588), and the figures are generated from `papers/betting-against-beta/results.jsonl` by `scripts/bab_figures.py`. Appendix A gives the reproduction commands.

## Does the pre-registered BAB baseline survive costs in any universe?

The first experiment runs the exact pre-registered baseline across all five universes and traces performance from gross returns through bid-ask spreads, IBKR netted financing and segregated retail financing.

Table 1 and Figure 1 show that the pre-registered baseline fails to beat cash after IBKR costs in every universe. It also delivers negative gross excess returns in four of the five universes. On 16 country ETFs over 29.7 years, gross excess return is −2.84% a year (Sharpe ratio −0.23, HAC $t = -1.35$). Bid-ask spreads and commissions trim 0.37% a year and IBKR carry trims another 0.20%, leaving −3.41% a year (Sharpe ratio −0.28, maximum drawdown −79.0%). On nine US sector ETFs over 26.9 years, gross excess return is barely positive at +0.39% a year (Sharpe ratio +0.02, $t = +0.12$). Spreads and IBKR carry compress that to +0.03% a year (Sharpe ratio 0.00, DSR 0.661). Under segregated collateral with a 50 bp rebate haircut, sectors fall to −0.92% a year, and under zero short rebate they fall to −1.75% a year.

![Figure 1. Animated cost waterfall showing annualised excess return over cash across all five universes as bid-ask spreads, IBKR financing and segregated retail short collateral are added step by step.](media/waterfall.svg)

**Figure 1.** Annualised excess return over three-month Treasury bills (%) for the pre-registered baseline across five universes, adding bid-ask spreads and commissions, netted IBKR carry (1.50% margin spread, 0.20% borrow fee) and segregated retail financing (0% short rebate). The animation reveals one cost stage at a time. The asterisk marks the survivor-biased S&P 100 universe.

| Universe | Years | Mean $L / S$ | Turnover | Gross excess (SR) | Net IBKR excess (SR) | Seg. 0% rebate (SR) | Realised $\beta$ | Competitor SR | Verdict |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Countries (16) | 29.7 | 1.19 / 0.92 | 6.87× | −2.84% (−0.23) | −3.41% (−0.28) | −4.90% (−0.40) | −0.06 $\pm$ 0.01 | `SPY` +0.51 | rejected |
| Sectors (9) | 26.9 | 1.33 / 0.91 | 5.82× | +0.39% (+0.02) | +0.03% (0.00) | −1.75% (−0.10) | −0.29 $\pm$ 0.03 | `SPY` +0.44 | rejected |
| Treasuries (5) | 23.3 | 1.62 / 0.71 | 0.89× | −0.88% (−0.12) | −1.08% (−0.15) | −3.17% (−0.45) | −0.88 $\pm$ 0.02 | `AGG` +0.17 | rejected |
| Bonds + Credit (7) | 23.3 | 1.62 / 0.71 | 3.00× | −1.01% (−0.10) | −1.35% (−0.13) | −3.36% (−0.33) | −0.69 $\pm$ 0.06 | `AGG` +0.17 | rejected |
| S&P 100\* (101) | 33.9 | 1.42 / 0.77 | 6.57× | −2.82% (−0.15) | −5.15% (−0.27) | −6.62% (−0.35) | −0.19 $\pm$ 0.03 | `SPY` +0.57 | rejected |

**Table 1.** Baseline performance of the pre-registered BAB rule ($W = 252$, $L = 5$, $\lambda = 0.5$, rank weights) across all five universes. Excess returns are annualised over `DTB3`, SR is annualised excess Sharpe ratio, $L$ and $S$ are average long and short notional per dollar of capital, and $\beta$ is the realised HAC slope against the universe factor. Every universe is judged `rejected` under `PROTOCOL_VERSION = 5` with `benchmark: cash`. The asterisk marks the survivor-biased S&P 100 universe.

The bond and large-cap stock universes expose two distinct failure modes. On 101 survivor-biased S&P 100 stocks over 33.9 years, average leverage is 1.42× long and 0.77× short — closely matching Frazzini and Pedersen's 1.5× long and 0.7× short — yet gross excess return is −2.82% a year (Sharpe ratio −0.15). Monthly rebalancing across 101 stocks generates 6.57× annual turnover, costing 2.05% a year in spreads and commissions before financing. That drag pulls net IBKR excess return to −5.15% a year (Sharpe ratio −0.27, maximum drawdown −92.2%). On US Treasuries, 50% linear shrinkage toward 1 compresses short-maturity duration betas upward (moving `SHY` from roughly 0.14 toward 0.57), capping the long leg at 1.62× instead of the 3× to 4× needed for duration neutrality. The portfolio therefore carries a realised bond-market beta of −0.88 ($\pm$ 0.02), effectively shorting bond duration across two decades of low yields.

Every baseline run also trails its market's main competitor by a wide margin. Against `SPY`, net IBKR BAB lags by 13.31% a year on countries, 8.32% on sectors and 15.67% on S&P 100 stocks. Against `AGG`, Treasury BAB lags by 1.94% a year and broader bond BAB lags by 2.21% a year.

## How sensitive is BAB to margin spreads, borrow fees and collateral rules?

The second experiment sweeps the margin spread from 0% to 3.0% and the short borrow fee from 0% to 5.0% while holding the baseline monthly weight schedule fixed. Table 2 reports sensitivity under both prime-broker-netted financing and segregated retail collateral (50 bp rebate haircut).

| Universe | 0% / 0% net | 1.5% / 0.2% net | 3.0% / 0.2% net | 1.5% / 1.0% net | 1.5% / 5.0% net | 1.5% / 0.2% seg. | 3.0% / 0.2% seg. |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Countries | −3.21% (−0.26) | −3.41% (−0.28) | −3.41% (−0.28) | −4.19% (−0.34) | −8.25% (−0.67) | −4.18% (−0.34) | −4.48% (−0.36) |
| Sectors | +0.23% (+0.01) | +0.03% (0.00) | +0.02% (0.00) | −0.72% (−0.04) | −4.49% (−0.25) | −0.92% (−0.05) | −1.43% (−0.08) |
| Treasuries | −0.92% (−0.13) | −1.08% (−0.15) | −1.10% (−0.16) | −1.66% (−0.24) | −4.55% (−0.65) | −2.36% (−0.34) | −3.30% (−0.47) |
| Bonds + Credit | −1.09% (−0.11) | −1.35% (−0.13) | −1.47% (−0.15) | −1.94% (−0.19) | −4.86% (−0.48) | −2.54% (−0.25) | −3.48% (−0.35) |
| S&P 100\* | −4.87% (−0.26) | −5.15% (−0.27) | −5.22% (−0.28) | −6.03% (−0.32) | −10.59% (−0.56) | −6.12% (−0.32) | −6.78% (−0.36) |

**Table 2.** Annualised net excess return and excess Sharpe ratio across margin-spread / borrow-fee pairs (margin spread first, borrow fee second) for the pre-registered baseline under prime-broker netting (`net`) and segregated collateral with a 50 bp short-rebate haircut (`seg.`).

Two structural findings emerge from Table 2. First, under prime-broker netting, the baseline's net weight $L - S$ rarely exceeds 1 (mean net borrowing is at most 0.08× capital), so raising the margin spread from 0% to 3.0% barely shifts netted returns. Under segregated retail collateral, however, every dollar of long notional above 1 pays the margin spread without offset from short proceeds. At a 3.0% margin spread, segregated collateral cuts an extra 2.20% a year from Treasuries (to −3.30% versus −1.10% netted) and 1.45% from sectors (to −1.43% versus +0.02% netted). Second, borrow fees scale linearly with the short leg $S \approx 0.7\text{–}0.9\times$ capital under both accounting rules. At a 1.0% or 2.0% annual fee on hard-to-borrow high-beta stocks, S&P 100 net excess return drops to −6.03% and −7.15% a year. At a 5.0% special borrow fee, it plunges to −10.59% a year.

The sharpest financing test occurs when Treasury betas are left unshrunk in Experiment 3, restoring gross exposure of 4.17× to 4.19× capital. At that leverage, total financing and trading costs — dominated by IBKR's 1.50% margin spread on netted borrowing — subtract 3.31% to 3.36% a year. That drag turns a −0.77% gross Treasury return (`fp-1y-unshrunk`) into −4.13% net (Sharpe ratio −0.80), and flips a +1.07% gross broader-bond return (`ols-5y-unshrunk`) into −1.49% net. That result confirms the Treasury financing hypothesis raised in issue #588.

## Do alternative constructions survive multiple-testing deflation?

Following Frazzini and Pedersen's appendix robustness tests and Novy-Marx and Velikov's (2022) critique, Experiment 3 evaluates 10 pre-registered construction variants in each universe (50 trials total). The variants span the 2010 working-paper baseline, lighter shrinkage ($\lambda = 0.4$, `fp-2014-shrink`), unshrunk 1-year lagged betas ($\lambda = 0.0$), 3-year and 5-year windows, plain 1-year and unshrunk 5-year OLS betas (zero lags), equal-weighted halves and 1× gross unlevered BAB. Because Yahoo Finance lacks historical market capitalisations, we also include `nmv-plain`, a simplified equal-weighted 1:1 dollar-neutral 5-year OLS benchmark adapted from Novy-Marx and Velikov. Every variant is logged in `trials.Ledger` before computing deflated verdicts.

| Variant | Countries net SR | Sectors net SR | Treasuries net SR (gross exp.) | S&P 100\* net SR ($\alpha$ vs NMV) | S&P 100\* single / deflated |
| --- | --- | --- | --- | --- | --- |
| `fp-baseline` (1y, 5L, 0.5) | −0.28 | 0.00 | −0.15 (2.32×) | −0.27 (+4.57%, $t = 2.10$) | rejected / rejected (DSR 0.000) |
| `fp-2014-shrink` (1y, 5L, 0.4) | −0.23 | +0.04 | −0.21 (2.51×) | −0.10 (+7.08%, $t = 2.76$) | rejected / rejected (DSR 0.007) |
| `fp-1y-unshrunk` (1y, 5L, 0.0) | −0.04 | +0.08 | −0.80 (4.19×) | +0.31 (+14.98%, $t = 3.31$) | **paper trade** / rejected (DSR 0.372) |
| `fp-3y` (3y, 5L, 0.5) | −0.38 | −0.12 | −0.19 (2.32×) | −0.42 (+2.36%, $t = 1.39$) | rejected / rejected (DSR 0.000) |
| `fp-5y` (5y, 5L, 0.5) | −0.33 | +0.08 | −0.12 (2.32×) | −0.38 (+3.77%, $t = 2.58$) | rejected / rejected (DSR 0.000) |
| `ols-1y` (1y, 0L, 0.5) | −0.13 | −0.02 | −0.15 (2.31×) | −0.52 (+1.43%, $t = 0.86$) | rejected / rejected (DSR 0.000) |
| `ols-5y-unshrunk` (5y, 0L, 0.0) | 0.00 | +0.24 | −0.69 (4.17×) | +0.10 (+10.90%, $t = 4.42$) | rejected / rejected (DSR 0.079) |
| `equal-weight-bab` | −0.32 | +0.03 | −0.14 (2.29×) | −0.36 (+2.05%, $t = 1.24$) | rejected / rejected (DSR 0.000) |
| `unlevered-1x` | −0.27 | −0.04 | −0.16 (1.00×) | −0.32 (+1.56%, $t = 1.73$) | rejected / rejected (DSR 0.001) |
| `nmv-plain` (5y OLS, 1:1) | −0.37 | −0.04 | −0.10 (1.00×) | −0.67 (0.00%) | rejected / rejected (DSR 0.000) |

**Table 3.** Net IBKR excess Sharpe ratios across all 10 construction variants in the four primary universes, plus Treasury gross exposure, S&P 100 annualised alpha against `nmv-plain` (with HAC $t$-statistic) and S&P 100 standalone versus 10-trial deflated verdicts (`PROTOCOL_VERSION = 5`). Zero of 50 trials pass after deflation.

Figure 2 and Table 3 highlight three central lessons. First, zero of the 50 trials pass `PROTOCOL_VERSION = 5` once DSR and StepM deflate across the 10-trial ledger family in each universe. Second, S&P 100 `fp-1y-unshrunk` illustrates why the trial ledger is indispensable. Evaluated alone on a survivor-biased universe, it earns +8.50% a year net (Sharpe ratio +0.31) and receives a standalone `paper trade` verdict. Deflating across the 10 variants drops its DSR to 0.372 and flips StepM to `False`, rejecting it cleanly. Third, removing shrinkage helps equity ETFs (`sectors ols-5y-unshrunk` reaches +0.24 net Sharpe, deflated DSR 0.817, still below 0.95) by removing the negative-beta drag from 50% shrinkage. In contrast, removing shrinkage destroys Treasury BAB by pushing gross exposure above 4.1× into IBKR's 1.50% margin spread. Across every ETF universe, no variant earns a significant alpha over `nmv-plain` (maximum $t = +1.68$ on `sectors ols-5y-unshrunk`).

![Figure 2. Net excess Sharpe ratios across all ten BAB construction variants and comparison of single-trial PSR with 10-trial deflated DSR against the 0.95 candidate threshold.](media/trials.svg)

**Figure 2.** Left: annualised net IBKR excess Sharpe ratios of all 10 pre-registered BAB variants across four universes. Right: single-trial Probabilistic Sharpe Ratio (PSR, blue) versus 10-trial Deflated Sharpe Ratio (DSR, orange) for each universe's highest-Sharpe variant, against the 0.95 candidate threshold (grey line). Every deflated DSR stays well below 0.95.

## How does BAB behave under funding stress and market downturns?

Frazzini and Pedersen (2014) predicted that tighter funding constraints compress betas and cause BAB losses. Novy-Marx and Velikov (2022) noted that dividing legs by noisy betas induces conditional market exposure rather than true neutrality. Experiment 4 splits daily net BAB returns by lagged `VIXCLS` terciles and examines three crisis windows. The windows cover the 2008 global financial crisis (September 2008 to March 2009), the 2020 Covid crash (February to April 2020) and the 2022 interest-rate shock (January to October 2022).

| Universe | Low VIX excess (SR) | Mid VIX excess (SR) | High VIX excess (SR) | Down / Up $\beta$ | GFC 2008 ret. (MDD) | Covid 2020 ret. (MDD) | Rates 2022 ret. (MDD) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Countries | −2.60% (−0.30) | +2.44% (+0.21) | −9.38% (−0.60) | −0.07 / −0.06 | −6.3% (−13.9%) | +3.2% (−4.3%) | −5.5% (−13.9%) |
| Sectors | −0.61% (−0.05) | +3.45% (+0.22) | −1.83% (−0.08) | −0.25 / −0.33 | +5.1% (−15.1%) | +3.7% (−12.5%) | +51.3% (−15.0%) |
| Treasuries | −2.13% (−0.39) | −2.31% (−0.38) | +1.23% (+0.13) | −0.89 / −0.87 | −5.8% (−16.0%) | −4.6% (−8.5%) | +15.9% (−3.3%) |
| S&P 100\* | −1.41% (−0.12) | −2.72% (−0.16) | −10.79% (−0.43) | −0.14 / −0.24 | −10.1% (−21.4%) | −2.6% (−11.6%) | +31.0% (−18.1%) |

**Table 4.** Annualised net excess return and Sharpe ratio across lagged VIX terciles, down-market versus up-market realised betas, and cumulative net return and maximum drawdown in three fixed crisis windows.

The left panel of Figure 3 and Table 4 confirm both mechanisms. High-VIX funding stress produces the steepest losses in equity BAB: country ETFs lose −9.38% a year (Sharpe ratio −0.60) and S&P 100 stocks lose −10.79% a year (Sharpe ratio −0.43) during the top VIX tercile. Those losses match Frazzini and Pedersen's funding-tightening prediction. At the same time, 50% shrinkage creates persistent negative market betas (down/up betas of −0.25/−0.33 on sectors, −0.14/−0.24 on S&P 100 and −0.89/−0.87 on Treasuries). BAB therefore behaves partly as a short-market and short-duration bet. That tilt produced large gains during the 2022 rate-driven sell-off (+51.3% on sectors, +31.0% on S&P 100 and +15.9% on Treasuries) while bleeding steadily across the 2009–2021 and 2023–2026 bull markets.

![Figure 3. Net BAB excess returns across lagged VIX terciles and monthly excess return comparison between AQR's published all-CRSP US BAB factor and Yahoo S&P 100 BAB.](media/regimes.svg)

**Figure 3.** Left: annualised net IBKR excess return (%) by lagged VIX tercile across four universes, showing steep high-VIX losses in countries (−9.38%) and S&P 100 (−10.79%). Right: mean monthly excess return (%) of AQR's published all-CRSP `bab.USA` before (1931–2009) and after (2010–2026) the working paper, beside Yahoo S&P 100 BAB gross and net over the 354-month overlap (1997–2026).

## How does large-cap US BAB compare with AQR's published factor?

Experiment 5 compares our Yahoo S&P 100 BAB series with AQR's public monthly `bab.USA` factor (all CRSP stocks, before costs) to separate implementation fidelity from universe size and post-publication decay (McLean & Pontiff, 2016).

| Period | Months | AQR `bab.USA` monthly (SR) | S&P 100\* gross monthly (SR) | S&P 100\* net monthly (SR) | Monthly correlation |
| --- | --- | --- | --- | --- | --- |
| AQR full pre-paper (1931–2009) | 948 | +0.68% (+0.70) | — | — | — |
| AQR post-paper (2010–2026) | 198 | +0.51% (+0.75) | — | — | — |
| Overlap pre-2010 (1997–2009) | 156 | +0.65% (+0.43) | −0.34% (−0.17) | −0.49% (−0.24) | 0.62 |
| Overlap post-2010 (2010–2026) | 198 | +0.51% (+0.75) | −0.33% (−0.24) | −0.57% (−0.41) | 0.51 |
| Full overlap (1997–2026) | 354 | +0.57% (+0.51) | −0.33% (−0.20) | −0.54% (−0.31) | 0.58 |

**Table 5.** Monthly mean excess return, annualised Sharpe ratio and monthly correlation comparing AQR's published gross all-CRSP `bab.USA` factor against our Yahoo large-cap S&P 100 BAB series before and after the December 2010 working paper.

Table 5 and the right panel of Figure 3 provide a clear diagnostic. First, our S&P 100 gross BAB series correlates at 0.58 with AQR's all-CRSP `bab.USA` across 354 months (0.62 in 1997–2009 and 0.51 in 2010–2026), confirming that our implementation captures the same underlying low-beta-minus-high-beta factor. Second, AQR's gross all-CRSP factor shows almost no post-publication Sharpe decay: its annualised Sharpe ratio is 0.70 in 1931–2009 and 0.75 in 2010–2026, with mean monthly return moving from +0.68% to +0.51% as volatility falls. Third, over the same 354 months, AQR's all-CRSP gross factor earns +0.57% a month (Sharpe ratio +0.51) whereas our S&P 100 large-cap gross factor earns −0.33% a month (Sharpe ratio −0.20). That **0.91% per month (about 11% a year) universe gap** appears before any cost and despite survivorship bias in the S&P 100 sample. It aligns with Frazzini and Pedersen's working-paper Table B5 (largest decile +0.13%/month, insignificant, versus smallest decile +1.91%/month) and Novy-Marx and Velikov's (2022) finding that BAB returns concentrate in illiquid microcaps.

## Discussion

Together, the five experiments give a clear negative answer to issue #588: Betting Against Beta does not survive realistic financing, borrow fees and liquid ETF or large-cap universes in this repository's evaluation harness. Crucially, financing costs are only half of the obstacle. In four of the five universes, the pre-registered rule fails to beat cash even before a single basis point of spreads or carry is charged.

Three mechanisms explain why BAB fails here despite AQR's 0.75 post-2010 gross Sharpe ratio. First, **universe composition** dominates equity BAB. Moving from all CRSP stocks to liquid large-cap stocks or equity ETFs removes the microcap tail where rank weighting concentrates capital, creating a 0.91% monthly shortfall against AQR's series. Second, **beta shrinkage mis-calibrates hedge ratios** on ETFs and bonds. Shrinking low-duration Treasuries or defensive sectors 50% toward 1 leaves large negative market betas (−0.88 on Treasuries, −0.29 on sectors) that lose in rising markets. Removing shrinkage on Treasuries pushes gross leverage above 4.1×, where IBKR financing and trading costs subtract over 3.3% a year. Third, **institutional versus retail carry** creates a steep wedge. Segregated short-sale collateral with a 50 bp rebate haircut cuts net returns by an additional 0.8% to 1.3% a year across universes, and zero short rebate cuts 1.5% to 2.1% a year. Hard-to-borrow fees of 1% to 5% remove any remaining marginal return.

From a protocol standpoint, Experiment 3 supports two design choices in this repository. Evaluating BAB with `benchmark: cash` (`PROTOCOL_VERSION = 5`) judged the strategy fairly against bills without penalising market neutrality in a bull market, while still logging large deficits against `SPY` and `AGG` as non-gating warnings. Meanwhile, recording all 10 construction variants in `trials.Ledger` caught the sole standalone `paper trade` hit (`sp100 fp-1y-unshrunk`), lowering its DSR to 0.372 and rejecting it after deflation.

## Limitations

- **Survivorship bias in S&P 100 stocks.** Yahoo Finance omits delisted companies, so the 101-stock S&P 100 universe holds only surviving 2026 large-cap firms. Because delisted distressed stocks often carry high betas and negative terminal returns, a survivor-free large-cap universe could shift S&P 100 BAB higher, although Frazzini and Pedersen's survivor-free CRSP largest decile still earned an insignificant alpha ($t = 1.24$).
- **Default short borrow fee.** The harness applies a uniform 0.20% easy-to-borrow rate rather than ticker- and date-specific stock-loan rates. Experiment 2 bounds this uncertainty by sweeping borrow fees up to 5.0%, where performance deteriorates monotonically.
- **No short-side tax matching.** The repository's tax engine covers long-only capital gains and dividend withholding, so net BAB returns exclude taxes on short sales and interest deductions. Adding taxes would further reduce any positive trial.
- **Close–high–low spread estimates.** Most ETFs and stocks lack historical quoted spreads in the registry (`SPY` and `TLT` use 1 bp quoted spreads). Monthly spreads therefore come from the lagged CHL estimator in `open_familyoffice/spreads.py`, which can overstate spreads for the most liquid ETFs and understate them in stress episodes.
- **US market factor for international ETFs.** Country ETFs trade on NYSE Arca in US hours and are regressed against `ff3.Mkt-RF` rather than local MSCI indices as in Frazzini and Pedersen's global stock tables.
- **No futures or institutional repo rates.** Institutional asset managers access Treasury futures and repo financing far below IBKR's 1.50% retail margin spread. Our negative result for Treasury BAB applies to cash ETFs funded at retail brokerage margin rates, not to institutional futures books.
- **Disclosure of agent roles.** An automated coding agent (Open Family Office) wrote the experiment scripts, executed the backtests, generated the SVG figures and drafted this manuscript. A separate fresh agent audited every citation against `docs/literature/` and verified table cells against `results.jsonl`.

## Conclusion

Betting Against Beta does not pass this repository's point-in-time evaluation harness on liquid country ETFs, US sector ETFs, US Treasury and bond ETFs or large-cap US stocks. Every pre-registered baseline is rejected against cash net of IBKR costs (net excess Sharpe ratios from −0.28 to 0.00). Segregated short-sale collateral cuts returns by another 0.8% to 2.1% a year, unshrunk Treasury leverage above 4.1× is overwhelmed by IBKR financing costs, and zero of 50 construction trials survive multiple-testing deflation. Consistent with Novy-Marx and Velikov (2022) and Frazzini and Pedersen's own large-cap decile, BAB's historical return resides mainly in small and illiquid stocks outside the liquid universes and retail financing rates that this repository can trade.

## References

- Bailey, D. H., & López de Prado, M. (2014). *The deflated Sharpe ratio: Correcting for selection bias, backtest overfitting and non-normality*. Journal of Portfolio Management, 40(5). [doi.org/10.3905/jpm.2014.40.5.094](https://doi.org/10.3905/jpm.2014.40.5.094).
- Frazzini, A., & Pedersen, L. H. (2014). *Betting against beta*. Journal of Financial Economics, 111(1), 1–25 (working paper: NBER w16601, December 2010). [doi.org/10.1016/j.jfineco.2013.10.005](https://doi.org/10.1016/j.jfineco.2013.10.005).
- Jensen, T. I., Kelly, B. T., & Pedersen, L. H. (2023). *Is there a replication crisis in finance?* The Journal of Finance, 78(5), 2465–2518. [doi.org/10.1111/jofi.13249](https://doi.org/10.1111/jofi.13249).
- McLean, R. D., & Pontiff, J. (2016). *Does academic research destroy stock return predictability?* The Journal of Finance, 71(1), 5–32. [doi.org/10.1111/jofi.12365](https://doi.org/10.1111/jofi.12365).
- Newey, W. K., & West, K. D. (1987). *A simple, positive semi-definite, heteroskedasticity and autocorrelation consistent covariance matrix*. Econometrica, 55(3), 703–708. [doi.org/10.2307/1913610](https://doi.org/10.2307/1913610).
- Novy-Marx, R., & Velikov, M. (2016). *A taxonomy of anomalies and their trading costs*. The Review of Financial Studies, 29(1), 104–147. [doi.org/10.1093/rfs/hhv063](https://doi.org/10.1093/rfs/hhv063).
- Novy-Marx, R., & Velikov, M. (2022). *Betting against betting against beta*. Journal of Financial Economics, 143(1), 80–106 (working paper: SSRN 3300965, November 2018). [doi.org/10.1016/j.jfineco.2021.05.023](https://doi.org/10.1016/j.jfineco.2021.05.023).
- Romano, J. P., & Wolf, M. (2005). *Stepwise multiple testing as formalized data snooping*. Econometrica, 73(4), 1237–1282. [doi.org/10.1111/j.1468-0262.2005.00615.x](https://doi.org/10.1111/j.1468-0262.2005.00615.x).

## Appendices

### Appendix A: Reproduce

All results in `papers/betting-against-beta/results.jsonl` and all figures in `papers/betting-against-beta/media/` are reproduced with fixed seed 588 by running:

```bash
uv run python scripts/bab_experiments.py --store /tmp/ofo-bab-daily
uv run python scripts/paper_figures.py
```

The first command downloads daily Yahoo Finance, FRED (`DTB3`, `VIXCLS`, `BAA10Y`), Kenneth French (`ff3.Mkt-RF`, `ff3.RF`) and AQR (`bab.USA`) series into the scratch folder. It then executes all five experiments, records every construction variant in the scratch store's trial ledger and writes 130 derived result rows to `results.jsonl`. The second command regenerates `media/waterfall.svg`, `media/trials.svg` and `media/regimes.svg` directly from `results.jsonl`.

### Appendix B: Trial ledger family summary

Each of the five universes logged 10 pre-registered variants in `trials.Ledger` (50 trials total): `fp-baseline`, `fp-2014-shrink`, `fp-1y-unshrunk`, `fp-3y`, `fp-5y`, `ols-1y`, `ols-5y-unshrunk`, `equal-weight-bab`, `unlevered-1x` and `nmv-plain`. Across all 50 trials, the highest deflated DSR under `PROTOCOL_VERSION = 5` is 0.817 (`sectors ols-5y-unshrunk`, net Sharpe ratio +0.24), followed by 0.681 (`bonds_all unlevered-1x`, net Sharpe ratio −0.16) and 0.610 (`sectors nmv-plain`, net Sharpe ratio −0.04). Every trial fails the 0.95 DSR threshold after multiple-testing deflation and fails StepM at the 10% family-wise error rate.
