# Does Time-Series Momentum Work on Free Instruments?

A 12-month time-series momentum rule across 58 liquid futures earned a gross annualised Sharpe ratio above 1 from 1985 to 2009 (Moskowitz et al., 2012). We test that exact rule on the 12 free instruments in this repository over 32.8 years (1994–2026). Each month, we take the sign of each instrument's past 12-month excess return, size each position to 40% annual volatility using a 60-day centre-of-mass exponentially weighted daily variance, and weight all active instruments equally. Through our point-in-time harness (decision rule version 5, `benchmark: cash`), we charge Interactive Brokers commissions, close-high-low spreads, futures roll costs, a 1.50% annual margin spread and a 0.20% stock borrow fee. The 12-instrument rule earns 10.23% a year net (23.99% volatility, 0.48 $\pm$ 0.17 excess Sharpe, 0.74 $\pm$ 0.25 Sortino, 46.9% $\pm$ 11.2% maximum drawdown). Although it passes a single-trial cash gate, so does Huang et al.'s (2020) expanding-mean Time-Series History benchmark (0.35 $\pm$ 0.17 excess Sharpe), which uses zero time-series predictability. Deflating across 12 pre-registered trials over the balanced all-12 window (2008–2026, 4,674 days) leaves zero survivors under Romano–Wolf StepM against cash, Time-Series History or SPY. On that balanced window, the 12-instrument excess Sharpe drops to 0.21 $\pm$ 0.23 (`rejected`), probability of backtest overfitting reaches 39.1% and maximum deflated Sharpe is 0.712. Yahoo's unadjusted continuous futures lose 8.75% a year to roll and spread drag, collapsing the four-futures sleeve from 0.40 gross to 0.08 net, whereas dropping them raises return to 10.77% (0.48 Sharpe). All net profit comes from the long leg (+12.43%, 0.60 Sharpe), while the short leg loses 1.95% a year (−0.20 Sharpe). Yet time-series momentum differs sharply from expanding-mean investing during protracted bear markets. It gains +23.4% to +49.1% in the Dot-com bust, global financial crisis and 2022 rate bear market where Time-Series History loses 18.1% to 39.8%, cutting a 60/40 portfolio's maximum drawdown from 31.5% to 18.8%–21.1% in an 80/20 overlay. Under the repository's strict S2 pool score, however, zero variants clear the 5% stationary-bootstrap admission bar against SPY or 60/40. Comparing monthly excess returns against AQR Capital Management's 58-futures factor shows that post-2010 trend decay cuts AQR's gross Sharpe from 1.27 (1994–2009) to 0.40 (2010–2026), right beside our net free-instrument Sharpe of 0.31 (correlation 0.62).

**Status:** Published 2026-12-01. Changes since are in the addenda at the end.

## Introduction

Trend-following across asset classes is one of the most widely cited return premia in empirical finance. Moskowitz et al. (2012) showed that going long or short each of 58 liquid futures contracts by the sign of its trailing 12-month excess return, scaled to 40% annual volatility, generated a gross Sharpe ratio above 1 from 1985 to 2009. Hurst et al. (2017) extended a 1-, 3- and 12-month blend back to 1880 across 67 markets and reported a 0.76 Sharpe ratio after estimated costs and hedge-fund fees, with positive returns in 8 of the 10 worst drawdowns of a 60/40 portfolio.

Three practical obstacles separate those institutional futures results from a strategy built on free public data. First, free datasets replace 58 low-correlation global futures with a narrow set of 12 instruments dominated by US equity ETFs, spot currency pairs that lack foreign interest carry, and Yahoo Finance continuous futures spliced at unstated roll dates. Second, Moskowitz et al. (2012) report gross returns with no commissions, bid-ask spreads, roll costs, stock borrow fees or margin financing, even though a 40% volatility target requires 2.8× to 3.2× average gross leverage on cash ETFs. Third, Huang et al. (2020) argued that pooled trend regressions over-reject under standard errors and that a static Time-Series History (TSH) strategy, which holds each asset by the sign of its expanding historical mean without predicting returns, earns roughly comparable returns.

This paper evaluates time-series momentum on the 12 free instruments in this repository through our point-in-time evaluation harness (`PROTOCOL_VERSION = 5`) with leverage financing and named cash benchmarks. We fix the baseline rule from Moskowitz et al. (2012) before running any backtest, pre-register 12 trials in one family, and judge every variant both standalone against cash and inside a multi-asset pool via the repository's S2 pool score.

Our contributions are:

- A point-in-time backtest of 12 pre-registered variants (1994–2026: 8,263 common trading days and 8,539 FX-inclusive days, plus the balanced all-12 window from 2008 to 2026 with 4,674 common and 4,845 FX-inclusive days). It charges Interactive Brokers commissions, lagged close-high-low spreads, futures rolls, 1.50% margin financing, 0.20% borrow fees and Reg T segregated collateral.
- A direct test of Yahoo Finance continuous futures (`CL`, `GC`, `HG`, `SI`), isolating an 8.75% annual trading and roll drag on the four-futures sleeve and fixing two harness unit-scaling bugs uncovered while running leveraged futures backtests.
- An asset-by-asset and pooled pairs-bootstrap replication of Huang et al.'s (2020) critique on our 12 instruments. It contrasts standalone predictability (where TSH matches or beats TSMOM on 6 of 12 assets) with crisis diversification (where TSMOM earns +23% to +49% in long bear markets while TSH loses 18% to 40%).
- A formal evaluation using the repository's S2 pool score (`open_familyoffice/pool_score.py`), Hurst et al.'s (2017) Exhibits 6 and 7 drawdown overlays, and a 388-month comparison against AQR Capital Management's 58-futures `TSMOM` factors across pre-2010 and post-2010 regimes.

This paper answers research question 11 in [`docs/research-questions.md`](../../docs/research-questions.md) (issue #652).

## Related work

Moskowitz et al. (2012, [review](../../docs/literature/time-series-momentum.md)) studied 58 liquid futures contracts (24 commodities, 12 currency pairs, 9 equity indices and 13 government bonds) from 1985 to 2009, with an out-of-sample check from 1966 to 1985. Their 12-month signal scaled each contract to 40% annualised volatility using a 60-day centre-of-mass exponentially weighted variance and weighted all contracts equally. They reported positive gross Sharpe ratios on every contract, a diversified gross Sharpe ratio above 1 (1.1 out of sample from 1966 to 1985), low exposure to standard equity factors and strong gains in extreme market tails. Every return was gross of trading costs, roll costs and margin financing.

Hurst et al. (2017, [review](../../docs/literature/century-of-trend-following.md)) tested an equal blend of 1-, 3- and 12-month time-series momentum across 67 markets from 1880 to 2016, scaled to 10% portfolio volatility. They reported an 18.0% gross excess return, 11.0% after estimated trading costs and 7.3% (0.76 Sharpe ratio) after 2% management and 20% performance fees. Their trend portfolio posted positive returns in 8 of the 10 worst drawdowns of a 60/40 stock-bond portfolio, and an 80/20 allocation cut 60/40 maximum drawdown from 62.3% to 50.2%. Performance weakened in their final decade (0.41 Sharpe ratio from 2010 to 2016), and their simulation charged no futures roll costs.

Huang et al. (2020, [review](../../docs/literature/time-series-momentum-is-it-there.md)) challenged the statistical basis of time-series momentum across 55 futures from 1985 to 2015. Running asset-by-asset regressions with Newey–West standard errors (Newey & West, 1987, [review](../../docs/literature/newey-west-hac.md)), they found only 8 of 55 slopes significant at 10% and 3 at 5%, alongside negative out-of-sample $R^2$ on 45 of 55 assets over 2000–2015. They showed that Moskowitz et al.'s pooled $t$-statistic (4.34) fell below the 5% pairs-bootstrap critical value (4.83) and collapsed to 1.68 without volatility scaling. Critically, their expanding-mean TSH benchmark earned 0.25% a month equal-weighted versus 0.39% for TSMOM ($p = 0.19$), and 0.74% versus 1.16% volatility-weighted ($p = 0.07$), with all statistically significant profits coming from the long legs.

Commodity roll mechanics matter directly for free futures feeds. Mou (2010, [review](../../docs/literature/goldman-roll.md)) documented calendar-spread price pressure around predictable commodity index roll windows (business days 5 to 9). Separately, our inspection of Yahoo Finance continuous series shows that unadjusted front-month splicing mixes contract roll gaps into 12-month price ratios. Post-publication return decay also bears on trend tests: McLean and Pontiff (2016, [review](../../docs/literature/post-publication-decay.md)) documented steep out-of-sample declines after academic publication across 97 predictors.

Our evaluation framework follows the repository's anti-overfitting protocol. We deflate Sharpe ratios across logged trials using the Deflated Sharpe Ratio (DSR) of Bailey and López de Prado (2014, [review](../../docs/literature/deflated-sharpe-ratio.md)), measure selection overfitting via Combinatorially Symmetric Cross-Validation (CSCV) Probability of Backtest Overfitting (PBO) from Bailey et al. (2017, [review](../../docs/literature/probability-of-backtest-overfitting.md)), and control family-wise error with the studentised StepM procedure of Romano and Wolf (2005, [review](../../docs/literature/stepwise-multiple-testing.md)). Standard errors use Lo (2002, [review](../../docs/literature/statistics-of-sharpe-ratios.md)) for Sharpe ratios, De Capitani (2011, [review](../../docs/literature/sortino-omega-intervals.md)) for Sortino ratios, Politis and Romano (1992, [review](../../docs/literature/circular-block-bootstrap.md)) for maximum drawdowns, and Politis and Romano (1994, [review](../../docs/literature/stationary-bootstrap.md)) for pool-score bounds.

## Method

**Terms and definitions.** On trading day $t$, the *excess return* is the strategy's net return minus the daily three-month Treasury bill return $r_{f,t}$ from FRED `DTB3`. The *annualised Sharpe ratio* is $(\bar r / s_r)\sqrt{252}$ and the *annualised excess Sharpe ratio* is $(\bar e / s_e)\sqrt{252}$, with Lo's (2002) i.i.d. standard error $\sqrt{(1 + \mathrm{SR}^2/2)/T}$ scaled by $\sqrt{252}$. The *annualised Sortino ratio* uses a target return of zero and divides mean daily return by the root mean squared downside deviation below zero, scaled by $\sqrt{252}$, with De Capitani's (2011) i.i.d. delta-method standard error. *Maximum drawdown* is the largest peak-to-trough fractional drop in cumulative net equity, paired with circular-block bootstrap standard errors (Politis & Romano, 1992, block length 21 trading days, 300 replicates, seed 0). *Monthly turnover* is the mean sum of absolute weight changes across all instruments per 21-trading-day month. *Look-ahead bias* occurs when a rule reads data not public at the rebalance timestamp. *Survivorship bias* occurs when a universe drops delisted instruments (minimal for index ETFs and macro futures, though ETF inception dates concentrate early history in equities and FX). *Data snooping* occurs when a researcher tests multiple rules on one history without multiple-testing correction. In `open_familyoffice/verdict.py` (protocol version 5), verdicts order strictly as *rejected* (fails look-ahead or DSR below 0.95), *candidate* (DSR at least 0.95, but fails the after-cost, after-tax StepM excess-return gate against its benchmark), and *paper trade* (passes all gates).

**Datasets and venues.** We read daily Yahoo Finance bars (free non-commercial market data, no explicit open licence) for 12 free instruments from a local scratch store up to 2026-12-01 (no raw data committed):

- **Equity ETFs (4):** `SPY` (from 1993-01-29, 8,518 bars), `QQQ` (1999-03-10, 6,976 bars), `IWM` (2000-05-26, 6,668 bars) and `EEM` (2003-04-14, 5,947 bars).
- **Bond ETFs (2):** `TLT` (2002-07-30, 6,125 bars) and `HYG` (2007-04-11, 4,943 bars).
- **Spot FX (2):** `EURUSD` (`EURUSD=X`, 2003-12-01, 5,968 bars) and `USDJPY` (`USDJPY=X`, 1996-10-30, 7,802 bars). Yahoo quotes spot rates without foreign-minus-USD interest carry.
- **Continuous commodity futures (4):** `CL` (`CL=F`, 2000-08-23, 6,597 bars), `GC` (`GC=F`, 2000-08-30, 6,589 bars), `HG` (`HG=F`, 2000-08-30, 6,593 bars) and `SI` (`SI=F`, 2000-08-30, 6,590 bars). Yahoo splices front-month contracts without back-adjustment or disclosed roll dates.

We pair these 12 series with FRED `DTB3` three-month Treasury bill rates (18,255 daily bars, 1954-01-04 to 2026-11-30, public domain Federal Reserve H.15 series, read point-in-time). The default venue is Interactive Brokers US Stocks (`ibkr-us-stocks`, `open_familyoffice/costs.py`): USD 0.005 per share (minimum USD 1.00, maximum 1% of trade value), 1.50% annual margin spread on borrowed cash above 1× net capital, and 0.20% annual borrow fee on short positions. Spreads use registered quotes where available (1 bp for SPY, IWM and TLT, and 2 bps for EEM since April 2001) and lagged monthly close-high-low estimates (`open_familyoffice/spreads.py`) elsewhere. Idle cash earns `DTB3`. The four-futures sleeve runs on `ibkr-us-futures` (USD 0.85 per contract, zero margin spread, estimated contract roll costs charged as two fills per roll via `open_familyoffice/futures.py`) and is cross-checked on `ibkr-us-stocks`. Because short positions put UK capital-gains tax out of scope in `open_familyoffice/harness.py`, UK dividend withholding applies across all runs while capital-gains tax applies only to `tsmom-12-longonly`. For external benchmarking, we compute derived monthly statistics from AQR Capital Management, LLC's published `Time-Series-Momentum-Factors-Monthly.xlsx` (388 overlapping months, February 1994 to May 2026). Raw AQR values stay strictly in scratch storage and are never committed.

**Baseline signal and position sizing.** Following Moskowitz et al. (2012), we estimate each instrument's annualised ex-ante volatility at the start of each calendar month $t$ from strictly past daily total returns $r_{i,s}$. We use an exponentially weighted variance with centre of mass 60 days ($\delta = 60/61$, truncated at 600 days where $\delta^k < 5 \times 10^{-5}$):

$$\sigma_{i,t}^2 = 261 \sum_{k=0}^{599} \tilde w_k \left(r_{i,t-1-k} - \bar r_{i,t}\right)^2, \qquad \tilde w_k = \frac{(1 - \delta)\delta^k}{\sum_{j=0}^{599} (1 - \delta)\delta^j}$$

We compute the trailing 12-month excess return $R_{i,t-12:t}^{\text{ex}}$ by compounding the past 252 daily excess returns (daily total return minus daily `DTB3` for funded ETFs, and raw price return for unfunded spot FX and futures). Each active instrument with at least 252 daily returns receives an equal share of the 40% annual volatility target:

$$w_{i,t} = \frac{1}{N_t} \cdot \mathrm{sign}\!\left(R_{i,t-12:t}^{\text{ex}}\right) \cdot \min\!\left(\frac{0.40}{\sigma_{i,t}},\, 10\right)$$

where $N_t$ is the count of active instruments at month $t$ (expanding from 1 in February 1994 to 12 in May 2008). Whenever summed gross weight $\sum_i |w_{i,t}|$ exceeds a variant's declared cap $C$, weights scale proportionally to $C$.

**Pre-registered 12-trial family.** Before running any backtest, we fixed 12 trials in one ledger family (`scripts/tsmom_model.py`, zero post-hoc parameter sweeps):

1. `tsmom-12-full`: baseline 12-month rule across all 12 instruments ($C = 10$, active from 1994-02-01).
2. `tsmom-8-nofut`: baseline rule excluding Yahoo's four continuous futures (`SPY`, `QQQ`, `IWM`, `EEM`, `TLT`, `HYG`, `EURUSD`, `USDJPY`).
3. `tsmom-6-etfs`: baseline rule on the six US ETFs tradeable natively on `ibkr-us-stocks`.
4. `tsmom-4-futures`: baseline rule on the four Yahoo continuous futures (`CL`, `GC`, `HG`, `SI`) on `ibkr-us-futures` (active from 2001-09-04).
5. `tsmom-12-balanced`: baseline 12-instrument rule restricted to the balanced common window when all 12 instruments are simultaneously live (2008-05-01 to 2026-12-01).
6. `tsmom-12-cap1`: 12-instrument rule capped at 1× gross exposure (unlevered).
7. `tsmom-12-cap2`: 12-instrument rule capped at 2× gross exposure.
8. `tsmom-12-ew`: unscaled equal-weight $1/N_t$ sign of 12-month excess return ($C = 1$, testing volatility scaling directly).
9. `tsmom-12-blend1312`: Hurst et al.'s (2017) equal blend of 1-, 3- and 12-month excess-return signs ($C = 10$).
10. `tsmom-12-longonly`: long leg only ($\max(w_{i,t}, 0)$, holding cash when a trend is negative).
11. `tsmom-12-shortonly`: short leg only ($\min(w_{i,t}, 0)$, holding cash when a trend is positive).
12. `tsh-12-full`: Huang et al.'s (2020) Time-Series History benchmark, holding each of the 12 instruments by the sign of its strictly expanding historical mean excess return since start (252-day burn-in), with identical 40% volatility sizing and IBKR costs.

**Benchmarks and pool score (S2).** We judge every trial under `benchmark: cash` (`DTB3`) in `open_familyoffice/harness.py` (`PROTOCOL_VERSION = 5`). We also compare every trial against SPY buy-and-hold, monthly 60/40 SPY/TLT (genuine 60/40 from 2002-08-01 after TLT started trading), passive $1/N$ long, Moskowitz et al.'s passive equal-volatility long portfolio, and `tsh-12-full`. Because a long-short trend strategy targets low market beta, we also judge portfolio contribution via the repository's S2 pool score (`open_familyoffice/pool_score.py`):

$$A(P) = k\,\mu_P, \qquad k = \min\!\left(\frac{\sigma^*}{\sigma_P},\, \frac{L}{\hat c_P}\right), \qquad \Delta A(s \mid P) = A(P \cup \{s\}) - A(P)$$

Here `pool_score` weights members inversely by volatility, $\mu_P$ and $\sigma_P$ are the pool's mean and standard deviation of excess returns, $\hat c_P$ is peak gross capital use, $\sigma^*$ is the risk target and $L$ is the capital cap. A candidate joins the pool only if the 5th percentile of its 500-replicate stationary-bootstrap $\Delta A$ distribution exceeds zero.

**Harness bugs uncovered and fixed.** Running the four-futures sleeve surfaced two bugs in the harness that we fixed before recording any results. First, `open_familyoffice/fills.py` compared futures fill quantities in underlying units (such as pounds of copper, 25,000 per contract) against Yahoo bar volume in contracts, trapping short copper positions from exiting. Second, `open_familyoffice/harness.py` sized contract rolls from cumulative tax-lot units rather than current capital and target weights, inflating 25-year roll charges whenever prior costs eroded equity. Both fixes carry regression tests in `tests/test_fills.py` and `tests/test_futures_costs.py`.

## Does 12-month time-series momentum pass the harness on free instruments?

Over 32.8 active years (1994-02-01 to 2026-12-01, 8,263 trading days), buy-and-hold SPY earned 10.32% a year net of IBKR costs (18.77% volatility, 0.55 $\pm$ 0.17 excess Sharpe, 0.88 $\pm$ 0.26 Sortino and 55.4% $\pm$ 9.3% maximum drawdown). From 2002-08-01 to 2026-12-01 (6,123 days), a monthly 60/40 SPY/TLT portfolio earned 8.15% a year (10.78% volatility, 0.63 $\pm$ 0.20 excess Sharpe, 1.12 $\pm$ 0.31 Sortino and 31.5% $\pm$ 6.0% maximum drawdown). Table 1 reports IBKR-net performance across all 12 pre-registered variants and passive benchmarks.

**Table 1.** IBKR-net performance of all 12 pre-registered variants and passive benchmarks (`PROTOCOL_VERSION = 5`, `benchmark: cash`), with Lo (2002) i.i.d. SEs for Sharpe, De Capitani (2011) delta-method SEs for Sortino and circular-block bootstrap SEs for maximum drawdown.

| Variant or benchmark | Window | Ann. ret. | Ann. vol. | Excess Sharpe (SE) | Sortino (SE) | Max DD (SE) | Mean gross (L / S) | Seg. SR | DSR (12 / 10) | Verdict (cash) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| SPY buy-and-hold | 1994–2026 | +10.32% | 18.77% | 0.55 (0.17) | 0.88 (0.26) | 55.4% (9.3%) | 1.00 (1.00 / 0.00) | — | — | — |
| 60/40 SPY/TLT | 2002–2026 | +8.15% | 10.78% | 0.63 (0.20) | 1.12 (0.31) | 31.5% (6.0%) | 1.00 (1.00 / 0.00) | — | — | — |
| Passive $1/N$ long (12) | 1994–2026 | +7.43% | 12.48% | 0.55 (0.17) | 0.89 (0.25) | 39.7% (8.0%) | 1.00 (1.00 / 0.00) | — | — | — |
| Passive equal-vol long | 1994–2026 | +10.39% | 26.06% | 0.47 (0.17) | 0.71 (0.25) | 58.0% (10.9%) | 2.78 (2.78 / 0.00) | — | — | — |
| `tsmom-12-full` | 1994–2026 | +10.23% | 23.99% | 0.48 (0.17) | 0.74 (0.25) | 46.9% (11.2%) | 2.77 (1.94 / 0.83) | 0.45 | 0.550 / 0.879 | paper trade |
| `tsmom-8-nofut` | 1994–2026 | +10.77% | 26.39% | 0.48 (0.17) | 0.73 (0.25) | 46.9% (10.7%) | 3.20 (2.24 / 0.96) | 0.44 | 0.712 / 0.870 | paper trade |
| `tsmom-6-etfs` | 1994–2026 | +12.27% | 31.92% | 0.49 (0.17) | 0.74 (0.26) | 46.9% (10.8%) | 2.77 (2.16 / 0.61) | 0.47 | 0.676 / 0.850 | paper trade |
| `tsmom-4-futures` | 2001–2026 | +0.18% | 26.94% | 0.08 (0.20) | 0.20 (0.28) | 79.3% (12.4%) | 1.70 (1.09 / 0.61) | 0.08 | 0.074 / — | rejected |
| `tsmom-12-balanced` | 2008–2026 | +3.66% | 18.20% | 0.21 (0.23) | 0.40 (0.32) | 39.4% (12.0%) | 2.83 (1.88 / 0.96) | 0.15 | 0.513 / — | rejected |
| `tsmom-12-cap1` | 1994–2026 | +4.59% | 9.35% | 0.41 (0.17) | 0.74 (0.26) | 24.1% (7.0%) | 1.00 (0.67 / 0.33) | 0.39 | 0.520 / 0.877 | paper trade |
| `tsmom-12-cap2` | 1994–2026 | +7.61% | 17.61% | 0.44 (0.17) | 0.71 (0.25) | 32.1% (10.5%) | 1.95 (1.33 / 0.62) | 0.41 | 0.520 / 0.854 | paper trade |
| `tsmom-12-ew` | 1994–2026 | +3.74% | 12.15% | 0.27 (0.17) | 0.51 (0.25) | 33.4% (10.1%) | 1.00 (0.67 / 0.33) | 0.26 | 0.172 / 0.583 | paper trade |
| `tsmom-12-blend1312` | 1994–2026 | +3.28% | 19.33% | 0.20 (0.17) | 0.37 (0.25) | 53.3% (12.8%) | 1.94 (1.37 / 0.57) | 0.18 | 0.201 / 0.353 | rejected |
| `tsmom-12-longonly` | 1994–2026 | +12.43% | 21.76% | 0.60 (0.17) | 0.91 (0.26) | 38.4% (9.7%) | 1.94 (1.94 / 0.00) | 0.60 | 0.710 / 0.967 | candidate |
| `tsmom-12-shortonly` | 1994–2026 | −1.95% | 12.07% | −0.20 (0.17) | −0.15 (0.24) | 59.8% (15.0%) | 0.84 (0.00 / 0.84) | −0.23 | 0.056 / 0.006 | rejected |
| `tsh-12-full` | 1994–2026 | +7.01% | 25.33% | 0.35 (0.17) | 0.55 (0.25) | 64.5% (12.4%) | 2.79 (2.59 / 0.20) | 0.34 | 0.327 / 0.665 | paper trade |

Four core conclusions follow from Table 1. First, single-trial cash verdicts overstate the evidence. Over 32.8 years, `tsmom-12-full` (+10.23%, 0.48 $\pm$ 0.17 excess Sharpe), `tsmom-8-nofut` (+10.77%, 0.48) and `tsmom-6-etfs` (+12.27%, 0.49) all reach `paper trade` against Treasury bills. Yet Huang et al.'s zero-predictability `tsh-12-full` (+7.01%, 0.35) also reaches `paper trade` against bills simply by staying mostly long (mean long 2.59×, mean short 0.20×) through a three-decade equity and bond expansion.

Second, full-family deflation over the balanced all-12 window (2008-05-01 to 2026-12-01, 4,674 days) rejects the entire family. On that balanced sample, `tsmom-12-balanced` earns 3.66% a year (0.21 $\pm$ 0.23 excess Sharpe, 0.40 $\pm$ 0.32 Sortino, verdict `rejected`). Across all 12 trials on the balanced window (daily Sharpe variance $1.23 \times 10^{-4}$), 12,870-split CSCV yields a PBO of 39.1% and the highest deflated Sharpe (`DSR(12)`) is 0.712 (`tsmom-8-nofut`, below 0.95). Romano–Wolf StepM rejects zero variants against cash, zero against `tsh-12-full` and zero against SPY. Even across the 10 full-period variants over 1994–2026 (PBO 24.5%), zero long-short variants beat `tsh-12-full` or SPY in StepM. Only `tsmom-12-longonly` beats `tsh-12-full` (and receives `candidate` single-trial because UK capital-gains tax applies to long-only runs).

Third, volatility scaling and long-short asymmetry behave exactly as Huang et al. (2020) predicted. Dropping volatility scaling (`tsmom-12-ew`) cuts excess Sharpe from 0.41 (`tsmom-12-cap1`, identical 1.00× gross cap) to 0.27. Separating the legs shows that `tsmom-12-longonly` earns 12.43% a year (0.60 $\pm$ 0.17 excess Sharpe, 0.91 Sortino) while `tsmom-12-shortonly` loses 1.95% a year (−0.20 $\pm$ 0.17 excess Sharpe, 59.8% maximum drawdown, `rejected`). Meanwhile, Hurst et al.'s (2017) faster 1/3/12-month blend (`tsmom-12-blend1312`) suffers far higher turnover and collapses to 3.28% a year (0.20 Sharpe, `rejected`).

Fourth, `tsmom-12-full` roughly ties Moskowitz et al.'s passive equal-volatility long benchmark on full-sample Sharpe (0.48 vs 0.47) while cutting maximum drawdown from 58.0% to 46.9%, and outperforms passive equal-volatility long on the balanced 2008–2026 window (0.21 vs 0.12, +3.66% vs +1.59%). Yet none of the 12 long-short variants matches the standalone excess Sharpe of buy-and-hold SPY (0.55) or 60/40 SPY/TLT (0.63).

## How much do spreads, futures rolls, margin and segregated collateral cost?

Figure 1 decomposes annualised excess Sharpe across four progressively stricter cost stages: gross returns (bill funding only), trading spreads, commissions and futures rolls, full IBKR financing (150 bps margin and 20 bps borrow), and Reg T segregated short collateral. Under Reg T segregation, short proceeds cannot offset long margin borrowing and earn 150 bps below `DTB3`. Table 2 reports exact annualised return drags.

![Friction waterfall across seven time-series momentum variants](media/waterfall.svg)

**Figure 1.** Annualised excess Sharpe ratio over `DTB3` across four cost stages (1994–2026, or 2001–2026 for `tsmom-4-futures`), animated sequentially from gross returns to Reg T segregated collateral against SPY buy-and-hold (0.55 $\pm$ 0.17).

**Table 2.** Annualised return and excess Sharpe decomposition from gross (bill funding only) to spreads, commissions and futures rolls, IBKR financing (150 bps margin and 20 bps borrow) and Reg T segregated short collateral.

| Variant | Venue | Gross ann. (ex. SR) | Trade & roll drag | After trades (ex. SR) | Fin. drag | Net IBKR (ex. SR) | Seg. drag | Reg T seg. (ex. SR) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `tsmom-12-full` | `ibkr-us-stocks` | +15.51% (0.67) | 3.99% | +11.52% (0.53) | 1.29% | +10.23% (0.48) | 0.82% | +9.41% (0.45) |
| `tsmom-8-nofut` | `ibkr-us-stocks` | +14.81% (0.61) | 2.33% | +12.48% (0.54) | 1.71% | +10.77% (0.48) | 0.99% | +9.77% (0.44) |
| `tsmom-6-etfs` | `ibkr-us-stocks` | +15.35% (0.57) | 1.00% | +14.36% (0.54) | 2.08% | +12.27% (0.49) | 0.59% | +11.68% (0.47) |
| `tsmom-4-futures` | `ibkr-us-futures` | +8.93% (0.40) | 8.75% | +0.18% (0.08) | 0.00% | +0.18% (0.08) | 0.00% | +0.18% (0.08) |
| `tsmom-12-cap1` | `ibkr-us-stocks` | +6.06% (0.56) | 1.40% | +4.66% (0.41) | 0.07% | +4.59% (0.41) | 0.13% | +4.46% (0.39) |
| `tsmom-12-blend1312` | `ibkr-us-stocks` | +8.82% (0.48) | 4.80% | +4.02% (0.24) | 0.75% | +3.28% (0.20) | 0.43% | +2.85% (0.18) |
| `tsh-12-full` | `ibkr-us-stocks` | +12.47% (0.55) | 3.02% | +9.44% (0.44) | 2.43% | +7.01% (0.35) | 0.15% | +6.86% (0.34) |

Table 2 and Figure 1 expose a decisive split between ETFs and Yahoo's continuous futures. On the pure six-ETF sleeve (`tsmom-6-etfs`), trading spreads and commissions cost only 1.00% a year, whereas margin financing (2.08%) and Reg T segregation (0.59%) dominate total friction. On the four-futures sleeve (`tsmom-4-futures`), trading and roll costs strip an extraordinary **8.75% a year** off an 8.93% gross return, slashing excess Sharpe from 0.40 to 0.08 (and turning returns negative at −0.38%, 0.06 Sharpe, on `ibkr-us-stocks`). Two forces drive that collapse. Because Yahoo's continuous series lack quoted spreads in the registry, the close-high-low estimator assigns median spreads of 33 bps on `GC`, 48 bps on `SI`, 53 bps on `HG` and 74 bps on `CL` (90th percentiles up to 137 bps). The futures harness then charges two fills at every contract roll (5 to 12 rolls a year per commodity). Even though real CME front-month ticks are roughly 1 to 3 bps on crude oil and gold, Yahoo's spliced series also introduce unadjusted roll jumps that distort 12-month signals. Removing Yahoo's four futures (`tsmom-8-nofut`) cuts trading and roll drag by 1.66 percentage points (3.99% to 2.33%) and raises net CAGR from 10.23% to 10.77%.

Margin financing and Reg T segregation add another 2.11% a year of drag on `tsmom-12-full` (1.29% IBKR net financing plus 0.82% segregated short collateral) and 2.70% on `tsmom-8-nofut` (1.71% plus 0.99%). In our 0 to 500 bps margin-spread sweep (Appendix Table A1), every 150 bps rise in annual margin spread shaves roughly 1.10 percentage points (0.042 Sharpe) off `tsmom-12-full` and 1.50 percentage points (0.051 Sharpe) off `tsmom-8-nofut`. By contrast, `tsh-12-full` suffers twice as hard (2.39 points per 150 bps, dropping from 0.44 Sharpe at 0 bps to 0.15 at 500 bps) because its near-permanent 2.59× long leverage leaves almost no short leg to net against long borrowing.

## Does time-series momentum add crisis protection or pass the S2 pool score?

Standalone Sharpe ratios miss the main institutional case for trend following: low correlation with equities and positive payoffs during protracted bear markets. Figure 2 pairs IBKR-net returns across six historical market shocks against the repository's S2 pool score ($\Delta A$) when joining a SPY base pool. Tables 3 and 4 report the Hurst et al. (2017) Exhibits 6 and 7 overlays and the full S2 pool-score grid.

![Crisis returns and S2 pool scores on SPY](media/pool-crises.svg)

**Figure 2.** Left: cumulative IBKR-net return (%) across six historical equity crises for SPY, `tsmom-12-full`, `tsmom-8-nofut` and `tsh-12-full`. Right: S2 pool-score achievable-return change $\Delta A$ (%/yr, with 5% lower and +1.645 SE upper bootstrap whiskers) joining SPY at 12% target risk and 4× capital cap.

**Table 3.** Named crisis returns and Hurst et al. (2017) Exhibit 7 80/20 portfolio overlays on genuine 60/40 `SPY`/`TLT` from 2002-08-01 to 2026-12-01 (6,123 days).

| Crisis or 80/20 overlay | Benchmark (SPY / 60/40) | `tsmom-12-full` | `tsmom-8-nofut` | `tsmom-12-cap1` | `tsh-12-full` |
| --- | --- | --- | --- | --- | --- |
| Dot-com bust (2000–2002) | −33.7% / — | +29.4% | +49.1% | +13.3% | −39.8% |
| Global financial crisis (2007–2009) | −46.3% / −22.6% | +23.4% | +37.4% | +16.5% | −18.1% |
| Euro debt shock (2011) | −18.7% / +0.4% | −23.3% | −22.0% | −11.0% | −21.3% |
| COVID crash (Feb–Mar 2020) | −19.5% / −6.9% | +0.9% | −5.7% | +0.6% | −32.1% |
| 2022 rate bear market | −17.9% / −24.4% | +28.9% | +39.6% | +12.9% | −29.5% |
| 2025 tariff shock (Feb–Apr) | −7.6% / −3.5% | −2.3% | −13.6% | +0.1% | −7.8% |
| **80% 60/40 + 20% variant (2002–2026)** | **60/40 alone** | **+20% 12-full** | **+20% 8-nofut** | **+20% cap1** | **+20% TSH** |
| Annualised return / vol. | +8.15% / 10.78% | +7.89% / 9.96% | +8.00% / 10.52% | +7.22% / 8.75% | +7.31% / 11.79% |
| Excess Sharpe / Sortino | 0.63 / 1.12 | 0.65 / 1.15 | 0.63 / 1.11 | 0.66 / 1.20 | 0.52 / 0.92 |
| Max drawdown (bootstrap SE) | 31.5% (6.0%) | 21.1% (5.3%) | 18.8% (5.3%) | 22.1% (4.7%) | 29.4% (7.3%) |
| Daily correlation with 60/40 | +1.00 | +0.16 | +0.21 | −0.01 | +0.64 |

Figure 2 and Table 3 reveal where time-series momentum genuinely separates from Huang et al.'s (2020) Time-Series History benchmark. Because `tsh-12-full` tracks expanding full-sample means, it stays heavily long risk assets (correlation +0.64 with 60/40) and loses heavily in every major crisis: −39.8% in the Dot-com bust, −18.1% in the global financial crisis, −32.1% in COVID and −29.5% in 2022. Adding 20% `tsh-12-full` to 60/40 degrades excess Sharpe from 0.63 to 0.52 and Sortino from 1.12 to 0.92. By contrast, `tsmom-12-full` and `tsmom-8-nofut` maintain low correlation with 60/40 (+0.16 and +0.21) and deliver large gains in all three protracted multi-quarter bear markets. They earn +29.4% and +49.1% in Dot-com, +23.4% and +37.4% in the global financial crisis, and +28.9% and +39.6% in the 2022 simultaneous stock-bond selloff. An 80/20 allocation with `tsmom-8-nofut` cuts 60/40's maximum drawdown by 12.7 percentage points (from 31.5% $\pm$ 6.0% to 18.8% $\pm$ 5.3%), while `tsmom-12-cap1` has −0.01 correlation with 60/40, trims drawdown to 22.1% $\pm$ 4.7% and lifts Sortino from 1.12 to 1.20.

That protection is strictly asymmetric across crisis speeds. Across the 10 worst non-overlapping drawdowns of genuine 60/40 from 2002 to 2026 (Hurst et al.'s Exhibit 6), `tsmom-12-full`, `tsmom-8-nofut` and `tsmom-12-cap1` are positive in only **3 of 10** episodes (compared with Hurst et al.'s 8 of 10 over 1880–2016). Those three wins are the two deepest protracted bear markets (2007–2009 at +26.7% and +43.9%, and 2022 at +34.6% and +48.1%) plus late 2002 (+6.4% and +16.9%). In all seven rapid reversals from calm highs — including February–March 2020 (−9.8% / −19.0%), February 2018 (−19.9% / −23.5%), December 2024–April 2025 (−14.2% / −24.5%) and late 2018 (−4.8% / −3.6%) — the slow 12-month lookback is caught long into the ambush.

**Table 4.** Repository S2 pool score (`open_familyoffice/pool_score.py`, 500 stationary-bootstrap draws, seed 0) for adding one candidate to a SPY base pool (1994–2026, 395 months) or a 60/40 `SPY`/`TLT` base pool (2002–2026, 293 months).

| Base pool (risk, cap) | Base $A$ | Candidate | Monthly $\Delta A$ (SE) | 5% bootstrap bound | Daily $\Delta A$ | Joins pool? |
| --- | --- | --- | --- | --- | --- | --- |
| SPY (10%, 2×) | +6.57% | `tsmom-12-full` | +0.30% (1.42%) | −2.00% | +1.15% | No |
| SPY (10%, 2×) | +6.57% | `tsmom-8-nofut` | +0.60% (1.47%) | −2.19% | +1.10% | No |
| SPY (10%, 2×) | +6.57% | `tsmom-12-cap1` | +0.80% (1.28%) | −1.42% | +1.07% | No |
| SPY (10%, 2×) | +6.57% | `tsmom-12-blend1312` | −2.40% (1.54%) | −4.88% | −1.36% | No |
| SPY (10%, 2×) | +6.57% | `tsh-12-full` | −0.97% (0.99%) | −2.75% | −0.43% | No |
| SPY (12%, 4×) | +7.88% | `tsmom-12-full` | +1.05% (1.52%) | −1.63% | +1.38% | No |
| SPY (12%, 4×) | +7.88% | `tsmom-8-nofut` | +1.20% (1.71%) | −1.79% | +1.32% | No |
| SPY (12%, 4×) | +7.88% | `tsmom-12-cap1` | +0.96% (1.54%) | −1.70% | +1.28% | No |
| SPY (12%, 4×) | +7.88% | `tsmom-12-blend1312` | −0.80% (1.70%) | −3.95% | −0.34% | No |
| SPY (12%, 4×) | +7.88% | `tsh-12-full` | −1.16% (1.18%) | −3.30% | −0.52% | No |
| 60/40 (10%, 2×) | +6.80% | `tsmom-12-full` | −1.74% (1.58%) | −4.44% | −1.06% | No |
| 60/40 (10%, 2×) | +6.80% | `tsmom-8-nofut` | −2.32% (1.76%) | −5.44% | −1.34% | No |
| 60/40 (10%, 2×) | +6.80% | `tsmom-12-cap1` | −0.38% (1.62%) | −3.18% | −0.33% | No |
| 60/40 (10%, 2×) | +6.80% | `tsmom-12-blend1312` | −3.55% (1.72%) | −6.61% | −2.90% | No |
| 60/40 (10%, 2×) | +6.80% | `tsh-12-full` | −2.35% (1.21%) | −4.58% | −1.73% | No |
| 60/40 (12%, 4×) | +8.16% | `tsmom-12-full` | −0.25% (1.81%) | −3.28% | −0.28% | No |
| 60/40 (12%, 4×) | +8.16% | `tsmom-8-nofut` | −0.21% (2.04%) | −3.81% | −0.53% | No |
| 60/40 (12%, 4×) | +8.16% | `tsmom-12-cap1` | −0.46% (1.93%) | −3.81% | −0.39% | No |
| 60/40 (12%, 4×) | +8.16% | `tsmom-12-blend1312` | −2.23% (1.89%) | −5.66% | −1.91% | No |
| 60/40 (12%, 4×) | +8.16% | `tsh-12-full` | −2.50% (1.33%) | −4.92% | −2.07% | No |

Under the repository's formal S2 pool score (Table 4), **zero of 20 cells** pass the 5% stationary-bootstrap admission threshold (`joins_pool = False` everywhere). Against SPY alone (395 months), `tsmom-12-full`, `tsmom-8-nofut` and `tsmom-12-cap1` deliver positive achievable-return point estimates (+0.30% to +1.20% a year monthly, and +1.07% to +1.38% daily), outperforming `tsh-12-full` (−0.97% to −1.16%) by roughly 2 percentage points a year. However, bootstrap standard errors of 1.3% to 1.7% a year leave every 5% lower bound between −1.42% and −2.19%. Against genuine 60/40 `SPY`/`TLT` from 2002 to 2026, every point estimate turns negative (−0.21% to −3.55% a year). Two mechanical forces drive that sign: 60/40 already earned a strong 0.63 excess Sharpe on 1.00× capital over 2002–2026, and levered TSMOM's 6.20× peak gross exposure binds the S2 capital-use cap $L / \hat c_P$.

## How do 12 free instruments compare with AQR's 58-futures factor and Huang et al.'s tests?

Our net free-instrument excess Sharpe (0.48 full-sample, 0.21 balanced) falls far below Moskowitz et al.'s gross Sharpe above 1. Two mechanisms could explain that shortfall: narrow free-data breadth (12 instruments instead of 58 futures, missing FX carry and unadjusted Yahoo rolls) or a genuine post-2010 regime decline in trend following itself. Figure 3 and Tables 5 and 6 separate those two mechanisms directly.

![Free TSMOM vs AQR 58-futures factor and per-asset TSMOM vs TSH](media/aqr-assets.svg)

**Figure 3.** Left: monthly excess Sharpe ratio of free-instrument TSMOM versus AQR Capital Management's 58-futures `TSMOM` factors across 1994–2026, pre/post 2010 and four asset classes. Right: standalone gross Sharpe ratio of 12-month TSMOM versus expanding-mean TSH across all 12 individual instruments.

**Table 5.** Monthly excess Sharpe comparison between free-instrument TSMOM and AQR Capital Management's published 58-futures factors (derived statistics only, with no raw AQR data committed).

| Free series | AQR factor | Overlap | Months | Free ann. ex. | Free Sharpe | AQR Sharpe | Sharpe gap | Corr. |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 12-instrument gross | `TSMOM` | 1994-02–2026-05 | 388 | +16.92% | 0.73 | 0.81 | −0.08 | +0.51 |
| 12-instrument IBKR net | `TSMOM` | 1994-02–2026-05 | 388 | +12.04% | 0.52 | 0.81 | −0.29 | +0.51 |
| 12-instrument net (pre-2010) | `TSMOM` | 1994-02–2009-12 | 191 | +19.03% | 0.68 | 1.27 | −0.59 | +0.47 |
| 12-instrument net (post-2010) | `TSMOM` | 2010-01–2026-05 | 197 | +5.27% | 0.31 | 0.40 | −0.09 | +0.62 |
| 12-instrument balanced net | `TSMOM` | 2008-05–2026-05 | 217 | +4.38% | 0.26 | 0.41 | −0.15 | +0.63 |
| 8 no-futures net | `TSMOM` | 1994-02–2026-05 | 388 | +12.66% | 0.52 | 0.81 | −0.28 | +0.46 |
| Equities sleeve (`EQ`, 4 ETFs) | `TSMOM^EQ` | 1994-02–2026-05 | 388 | +17.32% | 0.58 | 0.48 | +0.09 | +0.63 |
| Fixed income (`FI`, TLT/HYG) | `TSMOM^FI` | 2003-08–2026-05 | 274 | +0.26% | 0.01 | 0.42 | −0.41 | +0.51 |
| Currencies (`FX`, spot EUR/JPY) | `TSMOM^FX` | 1997-11–2026-05 | 342 | −0.64% | −0.02 | 0.40 | −0.42 | +0.38 |
| Commodities (`CM`, 4 Yahoo fut.) | `TSMOM^CM` | 2001-09–2026-05 | 297 | +2.83% | 0.11 | 0.37 | −0.26 | +0.60 |

Table 5 and Figure 3 (left) establish both mechanisms quantitatively. Over the full 388-month overlap (February 1994 to May 2026), our 12-instrument gross portfolio correlates at +0.51 with AQR's 58-futures factor and trails it by only 0.08 Sharpe (0.73 vs 0.81). IBKR trading and financing costs widen the gap to −0.29 (0.52 vs 0.81). Splitting at Moskowitz et al.'s 2009 sample end exposes a steep post-publication decline across **both** universes. From 1994 to 2009 (191 months), AQR's gross 58-futures factor achieved a 1.27 Sharpe ratio (versus 0.68 net on our fewer early instruments). From January 2010 to May 2026 (197 months), AQR's institutional factor fell by two-thirds to 0.40 gross, just 0.09 above our 12-instrument net Sharpe of 0.31 (correlation +0.62). The asset-class breakdown pins down the exact breadth shortfall. Our four equity ETFs match AQR's equity sleeve (0.58 vs 0.48, correlation +0.63). By contrast, having only two bond ETFs (0.01 vs 0.42 across 13 bond futures), two carry-free spot FX pairs (−0.02 vs 0.40 across 12 forwards) and four Yahoo futures (0.11 vs 0.37 across 24 commodities) eliminates non-equity diversification.

**Table 6.** Asset-by-asset 12-month TSMOM versus expanding-mean TSH (gross monthly excess returns, Newey–West 3-lag $t$-statistics) and pooled pairs-bootstrap test (1,000 replicates, seed 0), following Huang et al. (2020).

| Instrument | Class | Months | TSMOM gross SR | TSH gross SR | NW $t$ (raw) | NW $t$ (vol-scaled) | Long mean/mo ($n$) | Short mean/mo ($n$) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `SPY` | EQ | 394 | +0.60 | +0.63 | +1.03 | +1.60 | +2.31% (311) | −0.20% (83) |
| `QQQ` | EQ | 321 | +0.37 | +0.36 | +0.52 | +0.27 | +1.92% (246) | −1.51% (75) |
| `IWM` | EQ | 306 | +0.17 | +0.25 | −0.14 | +0.40 | +1.22% (198) | −0.71% (108) |
| `EEM` | EQ | 272 | +0.37 | +0.29 | +0.55 | +1.42 | +1.52% (177) | +0.33% (95) |
| `TLT` | FI | 280 | +0.02 | +0.21 | +0.34 | +0.03 | +0.71% (152) | −0.66% (128) |
| `HYG` | FI | 224 | +0.11 | +0.14 | −0.42 | +0.40 | +0.42% (162) | +0.41% (62) |
| `EURUSD` | FX | 264 | −0.15 | −0.56 | −1.23 | −0.68 | −0.97% (132) | +0.02% (132) |
| `USDJPY` | FX | 349 | +0.44 | −0.03 | +1.90 | +2.16 | +2.19% (182) | +0.67% (167) |
| `CL` | CM | 303 | +0.16 | +0.08 | −0.44 | +0.61 | +0.94% (173) | −0.01% (130) |
| `GC` | CM | 303 | +0.58 | +0.72 | +0.98 | +1.10 | +3.00% (229) | −1.27% (74) |
| `HG` | CM | 303 | +0.20 | +0.19 | +0.63 | +0.67 | +1.73% (177) | −0.73% (126) |
| `SI` | CM | 303 | +0.18 | +0.29 | +0.07 | +0.34 | +1.87% (189) | −1.37% (114) |

Table 6 and Figure 3 (right) support Huang et al.'s (2020) asset-level critique on free data. Only **1 of 12** instruments (`USDJPY`, $t = +2.16$ volatility-scaled and $+1.90$ raw) reaches two-sided 5% significance individually. The remaining 11 sit between volatility-scaled $t = -0.68$ and $+1.60$ (raw $t$ from $-1.23$ to $+1.03$). Expanding-mean TSH matches or beats 12-month TSMOM on standalone gross Sharpe in **6 of 12** instruments (`SPY`, `IWM`, `TLT`, `HYG`, `GC` and `SI`). In 8 of 12 assets (`SPY`, `QQQ`, `IWM`, `TLT`, `CL`, `GC`, `HG` and `SI`), the short leg loses money on average even before borrow fees. In the pooled predictive regression across 3,622 asset-months (394 calendar months), the unscaled slope is indistinguishable from zero ($t = 0.76$, pairs-bootstrap $p = 0.443$, 5% critical value 1.95). Volatility scaling lifts the month-clustered $t$-statistic to 2.00, barely clearing the 1.95 pairs-bootstrap 5% critical value ($p = 0.044$).

## Discussion

Taken together, our five tests resolve the tension between Moskowitz et al. (2012), Hurst et al. (2017) and Huang et al. (2020) for an investor restricted to free public data. The standalone evidence does not justify deploying 12-month time-series momentum on these 12 instruments. Full-sample 1994–2026 runs pass a single-trial cash gate at 0.48 excess Sharpe, yet that sample trades equities and yen alone for seven years before commodities and bonds arrive. On the balanced all-12 window since 2008, the rule drops to 0.21 excess Sharpe (`rejected`), trails SPY buy-and-hold (0.55) and 60/40 (0.63), and yields zero StepM survivors across 12 pre-registered trials (PBO 39.1%).

Yet dismissing time-series momentum as mere expanding-mean drift (Huang et al., 2020) would miss its real structural difference in a multi-asset portfolio. TSH achieves its 0.35 excess Sharpe by holding 2.59× average long exposure and 0.20× short exposure, correlating +0.64 with 60/40 and losing 18% to 40% in every major bear market. TSMOM switches short during prolonged multi-quarter declines: it gained +23% to +49% during the Dot-com bust, global financial crisis and 2022 rate shock, cutting 60/40's worst drawdown from 31.5% to 18.8%–21.1% in an 80/20 overlay. That asymmetry is why TSMOM beats TSH by roughly 2 percentage points a year on the SPY S2 pool score (+1.05% to +1.20% vs −1.16%).

Two structural constraints prevent that diversification value from clearing our formal S2 admission bar today. First, narrow breadth and post-2010 regime decay shrink the standalone Sharpe ratio from 1.27 (AQR 58 futures, 1994–2009) to 0.40 (AQR post-2010) and 0.31 net on our 12 free instruments. That leaves too little excess return per unit of volatility to survive a 5% stationary-bootstrap lower bound over 24 to 33 years. Second, implementing a 40% per-asset volatility target via cash ETFs forces 2.8× to 3.2× average gross leverage (up to 6.2× peak). That leverage triggers 1.3% to 2.7% a year in IBKR margin and Reg T collateral drag and penalises the S2 capital-use cap. If this repository later adds genuine back-adjusted exchange futures with quoted bid-ask spreads and broader bond, currency-forward and commodity coverage, time-series momentum warrants a fresh test as a low-correlation diversifier rather than a standalone return engine.

## Limitations

- **Narrow instrument breadth and missing FX carry.** Twelve free instruments (four of them correlated US/EM equity ETFs) offer far fewer independent bets than Moskowitz et al.'s 58 futures or Hurst et al.'s 67 markets. Yahoo's `EURUSD=X` and `USDJPY=X` series record spot moves only and omit foreign-minus-USD interest differentials, which explains much of the −0.42 Sharpe gap against AQR's `TSMOM^FX` factor.
- **Unadjusted Yahoo continuous futures and estimated spreads.** `CL=F`, `GC=F`, `HG=F` and `SI=F` splice front-month contracts without back-adjustment or stated roll dates, and lack registered bid-ask quotes. The close-high-low spread estimator therefore assigns 33 to 74 bps median spreads on contracts whose actual CME front-month ticks are 1 to 3 bps, inflating the four-futures sleeve's 8.75% roll-and-trade drag.
- **Expanding early universe.** Starting in 1994 aligns with SPY's history and matches our 33-year repository horizon, but means the first seven years trade only 1 to 3 assets. We address this directly by reporting the balanced all-12 window (2008–2026) alongside the full sample.
- **Small trial-family PBO granularity.** Following Bailey et al. (2017), CSCV PBO is most informative when trial counts are much larger than 10, so our 10- and 12-trial PBO figures (24.5% and 39.1%) are coarse selection diagnostics read alongside DSR and StepM.
- **Mixed-venue approximation and tax scope.** Multi-asset runs (`tsmom-12-full`, `tsmom-8-nofut`) apply `ibkr-us-stocks` commissions, margin spread and short borrow fees across all legs, whereas the four-futures sleeve uses `ibkr-us-futures` (and cross-checks `ibkr-us-stocks`). Whenever a strategy holds short positions, `open_familyoffice/harness.py` omits UK capital-gains tax, so long-short net returns are before UK capital-gains tax.

## Conclusion

Moskowitz et al.'s (2012) 12-month time-series momentum rule does not survive full-family multiple-testing deflation or formal S2 pool admission on the 12 free instruments in this repository. Over 1994–2026, the 12-instrument rule earns 10.23% a year net of IBKR costs (0.48 $\pm$ 0.17 excess Sharpe, falling to 0.45 under Reg T segregated collateral and 0.21 $\pm$ 0.23 over the balanced 2008–2026 window). It trails SPY (0.55) and 60/40 (0.63), and zero of 12 pre-registered trials survive StepM against cash, TSH or SPY (PBO 39.1%). Yahoo's unadjusted continuous futures add an 8.75% annual roll-and-spread drag that destroys the four-futures sleeve (0.08 net Sharpe), and all standalone net return comes from the long leg (+12.43% vs −1.95% on shorts). Time-series momentum beats Huang et al.'s (2020) expanding-mean benchmark during protracted bear markets, gaining +23% to +49% in the Dot-com bust, the 2008 crisis and 2022 and cutting 60/40 maximum drawdown from 31.5% to 18.8%–21.1%. Yet post-2010 trend decay (which cut AQR's 58-futures Sharpe from 1.27 to 0.40) and cash-ETF leverage costs keep every variant below the 5% bootstrap S2 pool-score bar.

## References

- Bailey, D. H., & López de Prado, M. (2014). *The deflated Sharpe ratio: Correcting for selection bias, backtest overfitting, and non-normality*. Journal of Portfolio Management, 40(5), 94–107. [doi.org/10.3905/jpm.2014.40.5.094](https://doi.org/10.3905/jpm.2014.40.5.094).
- Bailey, D. H., Borwein, J. M., López de Prado, M., & Zhu, Q. J. (2017). *The probability of backtest overfitting*. Journal of Computational Finance, 20(4), 39–69. [doi.org/10.21314/JCF.2016.322](https://doi.org/10.21314/JCF.2016.322).
- De Capitani, L. (2011). *Interval estimation for the Sortino ratio and the Omega ratio*. University of Milano-Bicocca working paper, Rapporto n. 222. [BOA repository](https://boa.unimib.it/retrieve/e39773b1-82d2-35a3-e053-3a05fe0aac26/Interval_Estimation_for_the_Sortino_Ratio_and_the_Omega_Ratio.pdf).
- Huang, D., Li, J., Wang, L., & Zhou, G. (2020). *Time series momentum: Is it there?* Journal of Financial Economics, 135(3), 774–794. [doi.org/10.1016/j.jfineco.2019.08.004](https://doi.org/10.1016/j.jfineco.2019.08.004).
- Hurst, B., Ooi, Y. H., & Pedersen, L. H. (2017). *A century of evidence on trend-following investing*. Journal of Portfolio Management, 44(1), 15–29. [doi.org/10.3905/jpm.2017.44.1.015](https://doi.org/10.3905/jpm.2017.44.1.015).
- Lo, A. W. (2002). *The statistics of Sharpe ratios*. Financial Analysts Journal, 58(4), 36–52. [doi.org/10.2469/faj.v58.n4.2453](https://doi.org/10.2469/faj.v58.n4.2453).
- McLean, R. D., & Pontiff, J. (2016). *Does academic research destroy stock return predictability?* The Journal of Finance, 71(1), 5–32. [doi.org/10.1111/jofi.12365](https://doi.org/10.1111/jofi.12365).
- Moskowitz, T. J., Ooi, Y. H., & Pedersen, L. H. (2012). *Time series momentum*. Journal of Financial Economics, 104(2), 228–250. [doi.org/10.1016/j.jfineco.2011.11.003](https://doi.org/10.1016/j.jfineco.2011.11.003).
- Mou, Y. (2010). *Limits to arbitrage and commodity index investment: Front-running the Goldman roll*. Columbia University working paper. [SSRN 1716841](https://papers.ssrn.com/abstract=1716841).
- Newey, W. K., & West, K. D. (1987). *A simple, positive semi-definite, heteroskedasticity and autocorrelation consistent covariance matrix*. Econometrica, 55(3), 703–708. [doi.org/10.2307/1913610](https://doi.org/10.2307/1913610).
- Politis, D. N., & Romano, J. P. (1992). *A circular block-resampling procedure for stationary data*. In R. LePage & L. Billard (Eds.), Exploring the Limits of Bootstrap, Wiley, 263–270. [Purdue Statistics](https://www.stat.purdue.edu/research/technical-reports/1991).
- Politis, D. N., & Romano, J. P. (1994). *The stationary bootstrap*. Journal of the American Statistical Association, 89(428), 1303–1313. [doi.org/10.1080/01621459.1994.10476870](https://doi.org/10.1080/01621459.1994.10476870).
- Romano, J. P., & Wolf, M. (2005). *Stepwise multiple testing as formalized data snooping*. Econometrica, 73(4), 1237–1282. [doi.org/10.1111/j.1468-0262.2005.00615.x](https://doi.org/10.1111/j.1468-0262.2005.00615.x).

## Appendices

### A. Margin-spread sensitivity (0 to 500 bps)

Table A1 shows IBKR-net annualised return, excess Sharpe ratio, Sortino ratio and maximum drawdown as the annual margin spread varies from 0 to 500 bps across five levered variants (1994-02-01 to 2026-12-01). Trading spreads, commissions, futures rolls and the 20 bps short borrow fee remain fixed.

**Table A1.** Margin-spread sensitivity sweep from 0 to 500 bps annual margin spread over `DTB3` (1994–2026, 8,539 FX-inclusive daily returns).

| Variant | 0 bps ret. (ex. SR) | 150 bps ret. (ex. SR) | 300 bps ret. (ex. SR) | 500 bps ret. (ex. SR) | Max DD (0 / 500 bps) |
| --- | --- | --- | --- | --- | --- |
| `tsmom-12-full` | +11.34% (0.52) | +10.23% (0.48) | +9.13% (0.44) | +7.67% (0.38) | 45.4% / 50.4% |
| `tsmom-8-nofut` | +12.27% (0.53) | +10.77% (0.48) | +9.28% (0.43) | +7.33% (0.36) | 45.4% / 50.4% |
| `tsmom-12-cap2` | +8.00% (0.46) | +7.61% (0.44) | +7.22% (0.42) | +6.71% (0.39) | 31.9% / 32.7% |
| `tsmom-12-blend1312` | +3.90% (0.24) | +3.28% (0.20) | +2.65% (0.17) | +1.81% (0.13) | 52.5% / 55.1% |
| `tsh-12-full` | +9.40% (0.44) | +7.01% (0.35) | +4.67% (0.26) | +1.61% (0.15) | 63.2% / 82.4% |

### B. Reproduction commands and attribution

All 129 result rows in `papers/time-series-momentum/results.jsonl` and all three SVG figures in `papers/time-series-momentum/media/` reproduce from public Yahoo Finance, FRED (`DTB3`) and AQR Capital Management, LLC data with fixed random seeds (`seed = 0` for StepM, circular-block bootstrap, pairs bootstrap and stationary-bootstrap pool scores):

```bash
uv run python scripts/tsmom_experiments.py
uv run python scripts/paper_figures.py
uv run pytest tests/test_paper_figures.py tests/test_papers.py tests/test_tsmom.py
```

The maintainer authored the research question, pre-registered design and repository harness. Antigravity (Gemini) agents wrote and audited the experiment scripts (`scripts/tsmom_model.py`, `scripts/tsmom_diagnostics.py`, `scripts/tsmom_aqr.py`, `scripts/tsmom_experiments.py`, `scripts/tsmom_figures.py`), harness fixes and manuscript, with an independent coverage review checking every citation and number against its source.

## Addenda

### 2026-12-27

**The currency pairs now pay a spread in every month from 2010-09 (#1358).** Yahoo's daily bars of a currency pair give no spread estimate after 2010-08-03, and the project's quoted spreads held only from 2024. So the recorded backtest charged no spread on the pairs' fills from 2010-09 to 2023-12. The quoted spreads, 1 to 3 basis points, now hold from 2010-09-01. In the backtest's rerun as of the same time, the net Sharpe ratio is 0.3284, not 0.3286, and the verdict stays "rejected". The figures in this paper keep the runs that they came from.
