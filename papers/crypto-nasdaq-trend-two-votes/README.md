# Two Trend Votes on Bitcoin and Ether: How Stable Is StepM and Does the Rule Beat 1/N at Matched Exposure?

## Abstract

The strategy [`crypto-nasdaq-trend-two-votes`](https://open-familyoffice.com/strategies/crypto-nasdaq-trend-two-votes.html) scales monthly equal-weight holdings of Bitcoin (`BTC-USD`) and Ether (`ETH-USD`) using two 200-day trend votes: the Nasdaq-100 ETF (`QQQ`) and each coin's own price. Under protocol version 11 (#2948), its recorded verdict moved from "candidate" to "paper trade". That move happened because the excess check switched from mean excess return ($-0.000308$ per day after costs and UK tax) to the Sharpe ratio gap over bills ($+0.003503$ per day). StepM also flipped to pass on one extra day of data. We test both pillars of that verdict across 3,939 daily bars from 2 March 2016 to 13 December 2026. First, the StepM rejection is unstable. Full-sample CAPM alpha over monthly-reset 1/N is $+3.68$ bp per day ($+13.45\%$ a year) with a 5-day Newey–West $t = 1.56$ and a 10,000-replicate StepM familywise $p = 0.086$ (critical $t = 1.47$ at 10% FWER, $1.82$ at 5%). Zero of 50 bootstrap seeds pass at 5% FWER, only 6 of the last 15 end dates pass at the harness setting, and 12 December 2026 failed despite a higher $t$-statistic ($1.559$ vs $1.556$). Raising the bootstrap block length and Newey–West lags to 20 or 30 days to match the monthly rebalance horizon drops $t$ to $1.44$ and $1.39$ ($p = 0.108$ and $0.115$), failing StepM. Dropping any one of 2016, 2017, 2018, or 2022 also kills the rejection. Second, the rule does not add reliable value at the benchmark's exposure. Net of costs, its annualized Sharpe ratio over bills is $1.11$ against $1.01$ for monthly-reset 1/N, a gap of $+0.10$ ($95\%$ block-bootstrap interval $[-0.21, +0.43]$, $P(\Delta \mathrm{SR} \le 0) = 0.28$). At monthly frequency the gap shrinks to $+0.02$ ($P(\Delta \mathrm{SR} \le 0) = 0.47$). When in the market, its daily Sharpe ratio ($0.0637$) matches the benchmark ($0.0639$), and 19% of exposure-matched random schedules beat it ($p = 0.189$). After Iyer's publication date (11 January 2022, 1,797 days), the rule's Sharpe ratio over bills falls to $0.01$ with a $-62.8\%$ drawdown, trailing 1/N held at the same $68.7\%$ exposure ($+0.79\%$ a year, Sharpe $0.12$, drawdown $-52.6\%$). Distinguishing the rule from monthly 1/N at 80% power would require about 309 years of paper trading.

**Status:** Preprint. Work left: #1593, #1185, #1158.

## Note of 16 December 2026

From protocol version 13 (#3118), a paper trade's maximum drawdown must be at most 50%, or at most 50% once vol-targeted to its benchmark's volatility. On the rerun of 16 December 2026, the rule's maximum drawdown is 69.2%. The rule is already less volatile than its benchmark, so vol-targeting does not scale it down, and the exemption does not apply. So its verdict is now *candidate*. Its other checks still pass. The text below gives the record of the earlier protocol.

## Introduction

In this repository, any strategy whose recorded backtest earns the verdict "paper trade" requires a standalone research paper before live or paper deployment (#1846). The strategy [`crypto-nasdaq-trend-two-votes`](https://open-familyoffice.com/strategies/crypto-nasdaq-trend-two-votes.html) holds Bitcoin (`BTC-USD`) and Ether (`ETH-USD`) at monthly rebalance dates. It allocates one quarter of the book to each coin for each of two trend votes: `QQQ` above its 200-day simple moving average and the coin above its own 200-day simple moving average. Idle capital earns the three-month US Treasury bill rate (`DTB3`).

On 14 December 2026, two changes moved the strategy's verdict from "candidate" to "paper trade" in `backtests/crypto-nasdaq-trend-two-votes.json`. First, protocol version 11 (#2948) changed the excess check from mean excess return after costs and tax to the Sharpe ratio gap over bills after costs and tax. That rule change ensures that scaling a strategy down with cash cannot flip a pass into a fail. Under the old check, `crypto-nasdaq-trend-two-votes` failed with a mean excess return of $-0.000308$ per day. Under protocol 11, it passed with a Sharpe ratio gap of $+0.003503$ per day. Second, StepM (Romano & Wolf, 2005) on CAPM alpha at a 10% familywise error rate (FWER) flipped from fail on 12 December 2026 (3,938 days) to pass on 13 December 2026 (3,939 days).

This paper's two main contributions address the questions raised by issue #2989 under the project's [research questions](../../docs/research-questions.md). First, how stable is the StepM rejection across end dates, random seeds, block lengths, dropped calendar years, and sample splits? Second, does the two-vote rule add value at the benchmark's exposure or volatility? Both answers are negative. The StepM pass sits inside Monte Carlo noise at a 10% FWER cutoff and breaks under monthly-horizon blocks, single-year omissions, or post-source data. At matched exposure and matched volatility, the Sharpe ratio lead is statistically indistinguishable from zero over the full sample and reverses after Iyer (2022).

## Related work

`crypto-nasdaq-trend-two-votes` is the second trial in the `crypto-nasdaq-trend` family. Its parent strategy, `crypto-nasdaq-trend`, holds an equal-weight book of `BTC-USD` and `ETH-USD` at the start of each month only when `QQQ` closes above its 200-trading-day mean. The parent's thesis write-up identified two weaknesses. First, `QQQ` stayed above its 200-day mean through much of crypto's 2018 crash, leaving the parent fully exposed to a $-74.9\%$ drawdown. Second, the parent missed crypto rebounds after 2022 that began while `QQQ` was still below its 200-day mean.

A logical AND of `QQQ` trend and coin trend would cut 2018 losses but miss even more rebounds. A logical OR would catch rebounds but hold through 2018. The revision therefore splits each coin's $50\%$ equal-weight target into two $25\%$ votes. At the first bar of each month, coin $i \in \{\text{BTC}, \text{ETH}\}$ receives weight

$$w(i, t) = \frac{1}{4}\mathbf{1}\!\left(P^{\text{QQQ}}(t) > \text{SMA200}^{\text{QQQ}}(t)\right) + \frac{1}{4}\mathbf{1}\!\left(P^{i}(t) > \text{SMA200}^{i}(t)\right),$$

where $\text{SMA200}^{\text{QQQ}}(t)$ is the mean of the last 200 `QQQ` daily closes and $\text{SMA200}^{i}(t)$ is the mean of the coin's last 200 calendar-day closes. Each coin receives $1/2$, $1/4$, or $0$ of the portfolio, and the unallocated share $1 - w(\text{BTC}, t) - w(\text{ETH}, t)$ earns three-month Treasury bills.

The economic mechanism combines two spillover channels. First, Iyer (2022) documents rising return and volatility spillovers between crypto and equity markets after early 2020, suggesting that risk-off equity regimes spill into digital assets when cross-asset holders deleverage. Second, Liu and Tsyvinski (2021) and Liu et al. (2022) document short-to-medium horizon momentum in cryptocurrency returns, motivating a coin-specific trend filter for crypto-native busts. Third, Faber (2007) popularizes the 10-month (roughly 200-day) moving average as a low-turnover tactical trend filter across asset classes. None of these three sources tests the two votes together. The pre-registered spec fixed the half-and-half split and shared 200-day window without optimization.

## Method

All numbers in this paper come from `scripts/crypto_nasdaq_two_votes_study.py`, which reads the recorded backtests `backtests/crypto-nasdaq-trend-two-votes.json` and `backtests/crypto-nasdaq-trend.json` and writes `results.jsonl`. The sample runs from 2 March 2016 to 13 December 2026 ($n = 3,939$ daily calendar bars, $10.78$ years). The start date follows the parent's by seven months because `ETH-USD` requires a 200-day warm-up window. Prices come from Yahoo Finance daily bars (`BTC-USD`, `ETH-USD`, and `QQQ` read only as a signal). On weekends, `QQQ` carries Friday's close. Idle cash earns FRED's three-month Treasury bill rate (`DTB3`).

The harness models trading costs with range-based spreads and venue fees. Costs reduce the pre-cost Sharpe ratio by $5\%$ (well inside the harness's one-third limit) at a daily turnover of $0.59\%$. The harness also applies UK capital-gains tax to realized gains for its excess check. The recorded daily return series in `series` is net of costs and before tax. Therefore, the pre-tax daily Sharpe gap over bills is $+0.00533$ per day ($+0.102$ annualized at $\sqrt{365.25}$), whereas the after-tax Sharpe gap in the protocol 11 check is $+0.003503$ per day.

The primary benchmark is monthly-reset 1/N of `BTC-USD` and `ETH-USD`. Over the two trials of the `crypto-nasdaq-trend` family, the Deflated Sharpe Ratio (Bailey & López de Prado, 2014) is $1.000$ against the harness threshold of $0.95$, matching the single-trial Probabilistic Sharpe Ratio ($0.9999$). Two harness warnings qualify that figure. First, the lower tail exponent is $2.47 \pm 0.18$, more than two standard errors below $4$, so fourth-moment kurtosis corrections in DSR and PSR may not hold. Second, the strategy fails the shared-pool check (`pool candidate`) because its exposure-matched null $p$-value is $0.189$ (81.2th percentile) against the $0.05$ cutoff.

To test StepM stability, we reproduce the harness's studentized circular block-bootstrap test (Politis & Romano, 1992) from Romano and Wolf (2005) with Newey and West (1987) long-run standard errors. We perturb the end date, random seed, block length and lag order, calendar years, and sample split. To test matched-exposure value, we scale the benchmark down with Treasury bills to match the rule's exposure, beta, and volatility, and scale the rule up to match benchmark volatility at $0$, $150$, and $500$ bp a year of financing spread. We test every Sharpe ratio difference with a paired circular block bootstrap (Ledoit & Wolf, 2008) using 30-day blocks daily and 6-month blocks monthly (5,000 draws, seed 0).

## Results

### Stability of the StepM rejection

The harness runs studentized StepM (Romano & Wolf, 2005) on CAPM alphas over bills for both family members aligned to the unit's 3,939 timestamps. It uses a circular block bootstrap (Politis & Romano, 1992) with block length $b = 5$, Newey and West (1987) lags $L = 5$, $M = 1,000$ replicates, random seed $0$, and $\alpha = 0.10$ FWER. Over the full sample, the two-vote rule has a daily CAPM alpha of $+3.68$ bp per day ($+13.45\%$ annualized, benchmark $\beta = 0.70$) and a 5-day Newey–West $t$-statistic of $1.556$. The parent has $+2.89$ bp per day ($t = 1.207$).

With $10,000$ bootstrap replicates at $(b, L) = (5, 5)$, the 10% FWER critical value is $t = 1.472$ and the 5% FWER critical value is $t = 1.821$. The two-vote rule's familywise $p$-value is $0.0863$ (the parent's is $0.1593$). That leaves a margin of only $0.084$ in $t$-statistic above the 10% cutoff and leaves the strategy far short of a 5% test. Across 50 random seeds at $M = 1,000$, the rule passes 48 of 50 seeds at 10% FWER ($p \in [0.067, 0.108]$, median $0.086$) and **0 of 50** seeds at 5% FWER.

![StepM end-date flips and sensitivity across blocks, dropped years, and split](media/stepm_stability.svg)

**Figure 1.** StepM end-date flips across the last 15 trading days (left) and sensitivity to bootstrap block lengths, leave-one-year-out omissions, and the post-Iyer split (right). Only 6 of the last 15 end dates pass at the harness setting, and every monthly-horizon block or key-year omission drops below the 10% FWER cutoff.

Four further tests show that this borderline pass does not survive small, defensible changes to the test design (Table 1 and Figure 1).

**Table 1.** Stability of the StepM rejection for `crypto-nasdaq-trend-two-votes` across end dates, bootstrap block lengths and Newey–West lags, leave-one-year-out omissions, and the Iyer (2022) publication split.

| Specification | Sample / Setting | Child Alpha (bp/d) | Child $t$ | 10% Cutoff $t$ | FWER $p$ | Pass (10%) |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| Harness default | 2026-12-13, $b=5, L=5, M=1,000$ | $+3.68$ | $1.56$ | $1.55$ | $0.097$ | Yes |
| High-precision baseline | 2026-12-13, $b=5, L=5, M=10,000$ | $+3.68$ | $1.56$ | $1.47$ | $0.086$ | Yes |
| One day earlier | 2026-12-12, $b=5, L=5, M=1,000$ | $+3.69$ | $1.56$ | $1.60$ | $0.103$ | No |
| Before Dec 3–4 drop | 2026-12-02, $b=5, L=5, M=1,000$ | $+3.34$ | $1.42$ | $1.55$ | $0.130$ | No |
| 20-day blocks and lags | Full, $b=20, L=20, M=5,000$ | $+3.68$ | $1.44$ | $1.49$ | $0.108$ | No |
| 30-day blocks (monthly) | Full, $b=30, L=30, M=5,000$ | $+3.68$ | $1.39$ | $1.46$ | $0.115$ | No |
| 60-day blocks, 30 lags | Full, $b=60, L=30, M=5,000$ | $+3.68$ | $1.39$ | $1.45$ | $0.110$ | No |
| Drop 2016 | 10 years, $b=5, L=5, M=3,000$ | $+2.99$ | $1.20$ | $1.42$ | $0.153$ | No |
| Drop 2017 | 10 years, $b=5, L=5, M=3,000$ | $+1.62$ | $0.67$ | $1.46$ | $0.334$ | No |
| Drop 2018 | 10 years, $b=5, L=5, M=3,000$ | $+3.26$ | $1.39$ | $1.44$ | $0.114$ | No |
| Drop 2022 | 10 years, $b=5, L=5, M=3,000$ | $+1.33$ | $0.62$ | $1.53$ | $0.369$ | No |
| Pre-Iyer: 2016–2022 | $n=2,142$, $b=5, L=5, M=5,000$ | $+4.97$ | $1.58$ | $1.51$ | $0.085$ | Yes |
| Post-Iyer: 2022–2026 | $n=1,797$, $b=5, L=5, M=5,000$ | $-0.84$ | $-0.28$ | $1.45$ | $0.680$ | No |

**End-date and Monte Carlo fragility.** Across the last 15 end dates (29 November to 13 December 2026), only 6 pass StepM at the harness setting ($M = 1,000$, seed $0$). The flip between 12 December ($n = 3,938$, fail) and 13 December ($n = 3,939$, pass) was not caused by a stronger signal. On 12 December, the child's $t$-statistic was slightly higher ($1.559$ vs $1.556$), yet it failed. Changing $n$ by one day changed the pseudo-random block draws under seed $0$ and moved the 90th-percentile critical value from $1.595$ to $1.547$ (Monte Carlo standard error of $p \approx 0.009$ at $M = 1,000$). Before the 3–4 December 2026 crypto drop (`BTC-USD` fell $-10.4\%$ and $-13.9\%$ while the strategy held bills), the $t$-statistic was $1.42$ to $1.47$ ($p = 0.117$ to $0.130$), failing StepM regardless of seed.

**Block-length and lag fragility.** The strategy rebalances once a month, holding each allocation for roughly 30 calendar days. The harness's default $(b, L) = (5, 5)$ captures only five days of serial dependence. Because monthly-rebalanced alpha has positive autocorrelation beyond five days, enlarging $(b, L)$ to $(20, 20)$ cuts the Newey–West $t$-statistic from $1.56$ to $1.44$ ($p = 0.108$, fail). At $(30, 30)$, matching the monthly rebalance cycle, $t$ falls to $1.39$ ($p = 0.115$, fail), and $(60, 30)$ likewise fails ($p = 0.110$).

**Leave-one-year-out fragility.** Removing any one of four calendar years eliminates the StepM pass: 2016 ($t = 1.20$, $p = 0.153$), 2017 ($t = 0.67$, $p = 0.334$), 2018 ($t = 1.39$, $p = 0.114$), or 2022 ($t = 0.62$, $p = 0.369$). Dropping 2017 or 2022 cuts daily alpha by more than half.

**Post-source collapse.** Before Iyer's publication on 11 January 2022 ($n = 2,142$), daily alpha is $+4.97$ bp ($t = 1.58$, $p = 0.085$). Across the 1,797 days after Iyer (nearly five full years), daily alpha turns negative at $-0.84$ bp ($-3.07\%$ annualized, $t = -0.28$, $p = 0.680$).

### Value at the benchmark's exposure

Over the full 3,939-day span, `crypto-nasdaq-trend-two-votes` compounds at $+65.63\%$ a year with $58.91\%$ annualized volatility, an annualized Sharpe ratio over bills of $1.112$ ($0.05819$ per day), and a maximum daily drawdown of $-69.19\%$ (Table 2). Monthly-reset 1/N compounds at $+63.89\%$ with $73.78\%$ volatility, a Sharpe ratio of $1.010$ ($0.05286$ per day), and a maximum drawdown of $-87.62\%$. The parent `crypto-nasdaq-trend` on the same dates compounds at $+66.70\%$ with $66.60\%$ volatility, a Sharpe ratio of $1.069$, and a $-74.90\%$ drawdown.

![Log growth of 1 and monthly drawdown from peak, 2016 to 2026](media/wealth.svg)

**Figure 2.** Animated month-end log growth of 1 (top) and drawdown from peak in percent (bottom) for two-votes, monthly 1/N, and monthly 1/N held at the rule's $68.7\%$ mean exposure, net of costs and before tax, 2016 to 2026.

Because the two-vote rule holds an average gross exposure of $68.72\%$ ($\beta = 0.70$, in the market $85.1\%$ of days), comparing unscaled drawdowns and compound returns conflates timing skill with holding $31.3\%$ cash. Table 2 puts the rule and the benchmark on identical footing in both directions. First, we scale the benchmark down with Treasury bills to match the rule's exposure ($0.6872$ times), beta ($0.6985$ times), or volatility ($0.7984$ times). Second, we scale the rule up to match the benchmark's volatility ($1.2525$ times) or $100\%$ exposure ($1.4551$ times) with $0$, $150$, or $500$ bp a year of financing spread on borrowed funds.

**Table 2.** Full-sample risk-matched and exposure-matched comparison across 3,939 daily bars (2 March 2016 to 13 December 2026, net of costs, before tax).

| Portfolio | Scale | CAGR (%) | Vol (%) | Sharpe (bills) | Max DD (%) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Two-votes (net of costs) | $1.00$ | $+65.63$ | $58.91$ | $1.112$ | $-69.19$ |
| Parent `crypto-nasdaq-trend` (net) | $1.00$ | $+66.70$ | $66.60$ | $1.069$ | $-74.90$ |
| Monthly 1/N BTC-ETH (benchmark) | $1.00$ | $+63.89$ | $73.78$ | $1.010$ | $-87.62$ |
| Benchmark at $68.7\%$ mean exposure | $0.69$ | $+50.18$ | $50.71$ | $1.010$ | $-74.06$ |
| Benchmark at $0.70$ beta | $0.70$ | $+50.80$ | $51.54$ | $1.010$ | $-74.71$ |
| Benchmark at matched volatility | $0.80$ | $+55.90$ | $58.91$ | $1.010$ | $-79.89$ |
| Two-votes at benchmark vol ($0$ bp) | $1.25$ | $+76.85$ | $73.78$ | $1.112$ | $-79.83$ |
| Two-votes at benchmark vol ($150$ bp) | $1.25$ | $+76.18$ | $73.78$ | $1.107$ | $-80.00$ |
| Two-votes at benchmark vol ($500$ bp) | $1.25$ | $+74.64$ | $73.78$ | $1.095$ | $-80.38$ |
| Two-votes at $100\%$ exposure ($0$ bp) | $1.46$ | $+83.30$ | $85.72$ | $1.112$ | $-86.65$ |

Point estimates favor the two-vote rule over the full 11-year sample. At matched volatility it adds $+9.7$ percentage points of CAGR scaled down ($+65.6\%$ vs $+55.9\%$) or $+12.3$ percentage points scaled up at $150$ bp margin ($+76.2\%$ vs $+63.9\%$), and trims maximum drawdown by $7.6$ to $10.7$ percentage points. Yet four statistical checks show that this point lead is neither significant nor persistent (Figure 3).

![Paired Sharpe-difference bootstrap intervals and pre/post-Iyer Sharpe ratios](media/risk_matched.svg)

**Figure 3.** Paired circular block-bootstrap 95% confidence intervals for annualized Sharpe ratio differences (left) and annualized Sharpe ratios over bills before and after Iyer (2022) (right). Every interval crosses zero.

1. **Paired block bootstrap (Ledoit & Wolf, 2008).** Resampling excess returns jointly in 30-day circular blocks ($5,000$ draws, seed $0$) gives a full-sample annualized Sharpe difference of $\Delta \mathrm{SR} = +0.102$ with bootstrap standard error $0.164$, a $95\%$ interval of $[-0.214, +0.431]$, and $P(\Delta \mathrm{SR} \le 0) = 0.279$. Against the parent strategy, $\Delta \mathrm{SR} = +0.043$ ($95\%$ CI $[-0.110, +0.196]$, $P(\Delta \mathrm{SR} \le 0) = 0.301$).
2. **Monthly horizon.** Compounding returns to the strategy's actual 130 monthly rebalance periods gives annualized Sharpe ratios over bills of $0.930$ for two-votes, $0.925$ for the parent, and $0.906$ for monthly 1/N. The monthly gap is $+0.024$ ($95\%$ CI $[-0.225, +0.286]$, $P(\Delta \mathrm{SR} \le 0) = 0.465$), indistinguishable from a coin flip.
3. **In-market returns and exposure-matched null.** Across the 3,352 days when the rule holds crypto, its daily Sharpe ratio is $0.06374 \pm 0.01729$ against the benchmark's $0.06391 \pm 0.01729$ ($\Delta = -0.00017 \pm 0.00498$). The rule adds nothing while invested. In the harness's exposure-matched random-timing null, $18.9\%$ of random schedules with the same exposure beat the strategy ($p = 0.189$).
4. **Post-Iyer reversal (Table 3).** Before Iyer (2022), the two-vote rule led monthly 1/N by $+0.126$ in Sharpe ($1.675$ vs $1.549$, $P(\Delta \mathrm{SR} \le 0) = 0.257$). After 11 January 2022 ($4.92$ years), the rule's Sharpe ratio over bills collapsed to $0.006$ (CAGR $-2.86\%$, max drawdown $-62.76\%$), behind unscaled 1/N ($0.116$, CAGR $-5.74\%$, drawdown $-68.66\%$) and behind the parent ($0.105$, CAGR $-1.04\%$). At the rule's own $68.7\%$ exposure, static 1/N earned $+0.79\%$ a year with a $-52.56\%$ drawdown — beating two-votes by $+3.65$ percentage points a year with $10.2$ percentage points less drawdown.

**Table 3.** Pre-Iyer versus post-Iyer performance at unscaled and exposure-matched levels.

| Era | Metric | Two-Votes | Parent | 1/N (100%) | 1/N (68.7%) |
| --- | --- | ---: | ---: | ---: | ---: |
| Pre-Iyer: 2016–2022 ($n=2,142$) | CAGR (%) | $+159.15$ | $+158.20$ | $+160.65$ | $+109.84$ |
| Pre-Iyer: 2016–2022 ($n=2,142$) | Sharpe (bills) | $1.675$ | $1.575$ | $1.549$ | $1.549$ |
| Pre-Iyer: 2016–2022 ($n=2,142$) | Max DD (%) | $-69.19$ | $-74.90$ | $-87.62$ | $-74.06$ |
| Post-Iyer: 2022–2026 ($n=1,797$) | CAGR (%) | $-2.86$ | $-1.04$ | $-5.74$ | $+0.79$ |
| Post-Iyer: 2022–2026 ($n=1,797$) | Sharpe (bills) | $0.006$ | $0.105$ | $0.116$ | $0.116$ |
| Post-Iyer: 2022–2026 ($n=1,797$) | Max DD (%) | $-62.76$ | $-68.29$ | $-68.66$ | $-52.56$ |

## Discussion

The calendar-year record explains why the post-source reversal happened (Figure 2). Two bear markets supplied almost all of the relative gain: 2018 ($-54.4\%$ vs $-75.8\%$ for 1/N) and 2022 ($-14.9\%$ vs $-65.4\%$). Every subsequent recovery and choppy year gave back those gains. In 2023, `QQQ` turned above its 200-day mean before the coins' own 200-day means recovered, so the coin vote held the book at half weight while 1/N rallied $+121.7\%$ and the parent earned $+56.4\%$, leaving two-votes at $+39.4\%$. Two-votes trailed 1/N again in 2024 ($+55.0\%$ vs $+80.2\%$) and 2025 ($-31.7\%$ vs $-6.0\%$), and beat 1/N only modestly in 2026 ($-36.0\%$ vs $-47.9\%$). The strategy's own pre-registered thesis predicted positive post-Iyer excess return. The data refuted that prediction.

What would paper trading have to prove, and for how long? Under Lo (2002), showing a positive annualized Sharpe ratio $S$ at 80% power and 5% one-sided significance requires $T = (1.645 + 0.842)^2 / S^2 \approx 6.18 / S^2$ years. At the full-sample Sharpe of $1.112$, showing positive excess return over bills takes $5.0$ years. At the post-Iyer raw Sharpe of $0.117$ (or $0.006$ over bills), it takes $450$ years (or millennia). Worse, the relevant paper-trading test is beating monthly 1/N, not beating bills. For two correlated series ($\rho = 0.875$) with Sharpe ratios $S = 1.112$ and $B = 1.010$ ($\Delta \mathrm{SR} = 0.102$), the asymptotic variance of the annualized Sharpe difference is $v = 2(1-\rho) + \frac{1}{2}(S^2 + B^2 - 2\rho^2 S B) = 0.519$, which requires

$$T_{\Delta} = \frac{6.18 \times v}{(\Delta \mathrm{SR})^2} \approx 309 \text{ years}$$

of live data at 80% power. Any practical paper-trading window of one to three years can monitor execution slippage and signal fidelity, but it cannot distinguish this rule from holding 1/N with cash.

## Limitations

Six structural risks limit confidence in this rule even if one took the historical Sharpe gap at face value.

- **Two-event concentration.** Eleven years contain one crypto-only crash (2018) and one synchronized equity-crypto bear market (2022). Each vote rests on a single historical episode.
- **Survivor bias.** `BTC-USD` and `ETH-USD` are the two largest surviving cryptocurrencies from 2016. Testing a trend rule on ex-post survivors overstates absolute Sharpe ratios and masks delisting risk.
- **Post-source failure.** The claimed equity-crypto spillover mechanism (Iyer, 2022) should be strongest after 2020. Instead, the rule's edge came entirely before 2022 and turned negative over the nearly five years since publication.
- **Heavy left tails.** The lower tail exponent of $2.47 \pm 0.18$ violates finite fourth-moment assumptions, making Gaussian and kurtosis-based Sharpe standard errors optimistic.
- **Signal timing and spreads.** On months starting on a weekend, the `QQQ` vote reads Friday's close while crypto trades continuously. The harness estimates spreads from daily ranges rather than quoted Coinbase orderbooks.
- **Scaling cost.** Delivering benchmark volatility requires $1.25$ times leverage ($1.46$ times for $100\%$ mean exposure). Retail crypto margin or perpetual funding spreads commonly exceed $500$ bp a year, erasing part of the small unlevered Sharpe gap.

## Conclusion

`crypto-nasdaq-trend-two-votes` reached the "paper trade" label through a protocol change and a razor-thin StepM pass, not through stable outperformance. Its StepM rejection fails on 9 of the last 15 end dates, fails on 12 December 2026 despite a higher $t$-statistic, and fails at 5% FWER across all 50 seeds. It also fails at monthly-horizon blocks and lags ($b = 20$ or $30$), fails when omitting any of 2016, 2017, 2018, or 2022, and fails after Iyer (2022). At matched exposure and volatility, the full-sample Sharpe lead ($+0.10$ daily, $+0.02$ monthly) is statistically indistinguishable from zero, adds nothing while in the market, and turns negative over the 4.9 years since Iyer's note. The strategy should remain `prelive` rather than advancing to live capital.

## References

- Bailey, D. H., & López de Prado, M. (2014). *The deflated Sharpe ratio: Correcting for selection bias, backtest overfitting, and non-normality*. Journal of Portfolio Management, 40(5), 94–107. [doi.org/10.3905/jpm.2014.40.5.094](https://doi.org/10.3905/jpm.2014.40.5.094).
- Faber, M. T. (2007). *A quantitative approach to tactical asset allocation*. The Journal of Wealth Management, 9(4), 69–79. [doi.org/10.3905/jwm.2007.674809](https://doi.org/10.3905/jwm.2007.674809).
- Iyer, T. (2022). *Cryptic connections: Spillovers between crypto and equity markets*. IMF Global Financial Stability Note 2022/001. [doi.org/10.5089/9781616358068.065](https://doi.org/10.5089/9781616358068.065).
- Ledoit, O., & Wolf, M. (2008). *Robust performance hypothesis testing with the Sharpe ratio*. Journal of Empirical Finance, 15(5), 850–859. [doi.org/10.1016/j.jempfin.2008.03.002](https://doi.org/10.1016/j.jempfin.2008.03.002).
- Liu, Y., & Tsyvinski, A. (2021). *Risks and returns of cryptocurrency*. The Review of Financial Studies, 34(6), 2689–2727. [doi.org/10.1093/rfs/hhaa113](https://doi.org/10.1093/rfs/hhaa113).
- Liu, Y., Tsyvinski, A., & Wu, X. (2022). *Common risk factors in cryptocurrency*. Journal of Finance, 77(2), 1133–1177. [doi.org/10.1111/jofi.13119](https://doi.org/10.1111/jofi.13119).
- Lo, A. W. (2002). *The statistics of Sharpe ratios*. Financial Analysts Journal, 58(4), 36–52. [doi.org/10.2469/faj.v58.n4.2453](https://doi.org/10.2469/faj.v58.n4.2453).
- Newey, W. K., & West, K. D. (1987). *A simple, positive semi-definite, heteroskedasticity and autocorrelation consistent covariance matrix*. Econometrica, 55(3), 703–708. [doi.org/10.2307/1913610](https://doi.org/10.2307/1913610).
- Politis, D. N., & Romano, J. P. (1992). *A circular block-resampling procedure for stationary data*. In R. LePage & L. Billard (Eds.), Exploring the Limits of Bootstrap (pp. 263–270). Wiley. [Purdue Statistics technical report](https://www.stat.purdue.edu/research/technical-reports/1991).
- Romano, J. P., & Wolf, M. (2005). *Stepwise multiple testing as formalized data snooping*. Econometrica, 73(4), 1237–1282. [doi.org/10.1111/j.1468-0262.2005.00615.x](https://doi.org/10.1111/j.1468-0262.2005.00615.x).

## Appendices

### Reproduce

All tables and figures come deterministically from the recorded backtest JSON files in `backtests/` using seed 0 for the circular block bootstraps. Run:

```bash
uv run python scripts/crypto_nasdaq_two_votes_study.py
uv run python scripts/paper_figures.py
uv run pytest tests/test_papers.py tests/test_unit_papers.py tests/test_paper_figures.py -q
```

Antigravity (Gemini) proposed, analysed, and drafted this paper from the recorded backtest artifacts in the repository, and an independent verification subagent audited the citations and numbers before publication.
