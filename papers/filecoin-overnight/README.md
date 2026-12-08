# Does Filecoin's Overnight Move Predict the Next US Equity Session?

Watching a volatile cryptocurrency move after the New York close and seeing US equities finish in the same direction creates a striking impression of predictability. We test whether Filecoin's (`FIL-USD`) overnight return from the New York Stock Exchange (NYSE) close to 09:00 New York time predicts the next US regular equity session in `SPY`. Our sample uses Coinbase Exchange hourly bars from December 2020 through December 2026 (1,506 trading nights, with 4 post-cutoff nights held out for paper trading). Before reading any data against equity prices, we fix the primary test at a 5% overnight move gate and evaluate the tradable `SPY` open-to-close return with Newey–West heteroskedasticity and autocorrelation consistent (HAC) standard errors. We test this signal beside equity-futures controls (`SPY` overnight gap and Yahoo Finance hourly `ES=F` and `NQ=F`), major-cryptocurrency controls (`BTC-USD` and `ETH-USD`), and the full survivorship-bias-free family of 118 Coinbase USD products that traded by December 2021. On the 317 gated Filecoin nights (163 up and 154 down), `SPY`'s tradable open-to-close return averages $-4.2$ basis points (bp) in the direction of Filecoin's move ($t = -0.97$, $p = 0.334$, hit rate 48.3%). The sign is negative in both sample halves ($-2.9$ bp and $-5.5$ bp), on both weekday ($-1.3$ bp) and weekend ($-7.4$ bp) nights, and under a volatility-scaled gate ($-2.2$ bp, $t = -0.51$). Continuous regressions show zero incremental explanatory power after controlling for `SPY`'s overnight gap ($t = 0.40$, $p = 0.691$) or E-mini futures ($t = -0.56$, $p = 0.575$). Across the 118-coin Coinbase family, zero coins pass Romano–Wolf stepwise multiple testing, Benjamini–Hochberg false discovery rate control (minimum $q = 0.361$), or Holm's step-down procedure (minimum adjusted $p = 0.368$), and Filecoin ranks 41st by $|t|$. The apparent pattern comes from close-to-close overlap. Filecoin co-moves contemporaneously overnight with equity futures ($r = 0.324$ with `ES=F` and $r = 0.330$ with `NQ=F`). That co-movement generates $+32.1$ bp ($t = 4.92$, $p = 8.9 \times 10^{-7}$) on non-tradable close-to-close `SPY` returns that is already priced into the 09:30 opening print and reverses slightly during regular hours. We therefore find no tradable effect and do not build a Filecoin overnight strategy.

**Status:** Published 2026-12-08. Changes since are in the addenda at the end.

## Introduction

Informal market observation is a fertile source of trading hypotheses and a notorious source of false discoveries. A trader who watches cryptocurrency prices before the New York open and later sees whether US equities finished up or down can easily recall nights when a large cryptocurrency swing lined up with a sharp move in equities. Because human memory selects salient episodes and conflates overnight price discovery with subsequent daytime returns, an anecdotal pattern is a hypothesis rather than evidence. Testing it requires fixing the exact timing, the decision threshold, and the comparison universe before reading returns, and separating what is already reflected in the opening price from what remains tradable after the signal is known.

This paper evaluates one specific maintainer observation: whether large overnight moves in Filecoin (`FIL-USD`) between the NYSE close at 16:00 New York time and the next morning's open at 09:30 predict the direction or magnitude of the next US equity session (`SPY`). Three confounds could explain any apparent link. First, if a test measures `SPY` close-to-close rather than open-to-close, it overlaps the overnight equity gap that occurs while Filecoin is moving. Second, CME equity index futures (`ES` and `NQ`) and major cryptocurrencies (`BTC-USD` and `ETH-USD`) trade throughout the night, so Filecoin may simply reflect shared global risk appetite already embedded in the equity open. Third, Filecoin is one coin noticed out of more than a hundred tokens trading on Coinbase, creating an implicit multiple-testing problem that invalidates standalone significance thresholds.

We test the hypothesis with a pre-registered protocol fixed before any data was aligned with equity returns. Our contributions are these:

- we construct a point-in-time overnight return panel for `FIL-USD`, `BTC-USD`, `ETH-USD`, and all 118 Coinbase Exchange USD products that traded by 31 December 2021 with at least 500 main-sample nights, retaining 28 subsequently delisted coins to avoid survivorship bias.
- we separate the tradable `SPY` open-to-close session from the non-tradable close-to-close return, demonstrating how contemporaneous overnight co-movement creates a $+32.1$ bp close-to-close illusion ($t = 4.92$) that vanishes at the 09:30 open ($-4.2$ bp, $t = -0.97$).
- we test the pre-registered 5% move gate across sample halves, weekday versus weekend nights, decile buckets, large-session tail frequency, a volatility-scaled gate, and controls for `SPY`'s overnight gap and hourly E-mini futures (`ES=F` and `NQ=F`).
- we evaluate `FIL-USD` inside the 118-coin Coinbase family using Benjamini–Hochberg false discovery rate control, Holm's step-down procedure, and two-sided studentized Romano–Wolf StepM, recording all 118 coin trials in [`results.jsonl`](results.jsonl) and stating a clear negative decision.

This study contributes to the project's Research Question 8 on which public market series help predict others out of sample after search adjustments ([`docs/research-questions.md`](../../docs/research-questions.md)).

## Related work

Empirical equity research shows that overnight and intraday returns behave very differently. Lou et al. (2019, [review](../../docs/literature/overnight-intraday-tug-of-war.md)) split US stock returns into overnight (close-to-open) and intraday (open-to-close) components over 1993 to 2013. They document a persistent tug of war: overnight returns and intraday returns each persist across months, yet each component tends to reverse the other. They also note that the US equity market itself earns a larger share of its average return overnight (0.55% per month) than intraday (0.38% per month). Gao et al. (2018, [review](../../docs/literature/market-intraday-momentum.md)) study intraday momentum in `SPY` from 1993 to 2013 and report that the overnight-plus-first-half-hour return predicts the final half-hour of trading (15:30 to 16:00), with most of that predictability originating in the close-to-open gap. Our setting differs from Gao et al. (2018) because we test an external overnight cryptocurrency signal against the full open-to-close session rather than `SPY`'s own opening return against its closing half-hour. Our negative empirical sign is directionally reminiscent of the cross-sectional overnight-versus-intraday reversal documented at monthly horizons by Lou et al. (2019), rather than same-day continuation.

Testing whether any single predictor beats a simple baseline out of sample has a sobering history in equity forecasting. Welch and Goyal (2008, [review](../../docs/literature/welch-goyal-equity-premium.md)) evaluate fifteen popular equity-premium predictors and find that almost all underperform the prevailing historical mean out of sample (46 of 51 annual regressions in their working-paper tables). Even when a signal shows an in-sample slope, relying on unadjusted $t$-statistics ignores both serial dependence and the search across candidate predictors.

Multiple-testing corrections address selection bias directly. White (2000, [review](../../docs/literature/reality-check-and-spa.md)) introduces the Reality Check to test the best of many strategies against a benchmark using a block bootstrap. Hansen (2005, [review](../../docs/literature/reality-check-and-spa.md)) improves its power by studentizing each test statistic and recentering the null on the data so clearly poor models are not shifted up to zero. Romano and Wolf (2005, [review](../../docs/literature/stepwise-multiple-testing.md)) extend this framework into a stepwise procedure (StepM) that controls the family-wise error rate strongly while exploiting cross-sectional dependence among correlated assets, recommending studentized statistics with a block bootstrap on time series. We pair StepM with circular block resampling from Politis and Romano (1992, [review](../../docs/literature/circular-block-bootstrap.md)) and Newey and West (1987, [review](../../docs/literature/newey-west-hac.md)) HAC standard errors. We also report Benjamini and Hochberg (1995, [review](../../docs/literature/false-discovery-rate.md)) false discovery rate control and the step-down family-wise correction of Holm (1979), as reviewed in Harvey and Liu (2015, [review](../../docs/literature/backtesting-haircut-sharpe.md)) and James et al. (2023, [review](../../docs/literature/islp.md)). Novy-Marx (2015, [review](../../docs/literature/novy-marx-multiple-signals.md)) further demonstrates how choosing or signing candidate signals on historical data inflates apparent test statistics dramatically, motivating our decision to fix Filecoin's 5% threshold and directional sign before examining any `SPY` return.

Finally, cryptocurrency price data carries two well-documented empirical hazards: fake volume on unregulated venues and survivorship bias. Cong et al. (2023, [review](../../docs/literature/crypto-wash-trading.md)) estimate that roughly 70% of volume reported by unregulated cryptocurrency exchanges in 2019 was wash trading, whereas regulated exchanges holding a New York BitLicense (including Coinbase) passed all trade-size tests with wash shares under 5%. Ammann et al. (2022, [review](../../docs/literature/crypto-survivorship-bias.md)) show that nearly a third of cryptocurrencies listed between 2014 and 2021 delisted, and that survivor-only samples distort cross-sectional inferences severely. Liu et al. (2022, [review](../../docs/literature/crypto-risk-factors.md), reviewed from their May 2019 NBER working paper) likewise identify a common cryptocurrency market factor alongside size and momentum in weekly crypto returns. That common market component reinforces why Filecoin must be tested alongside `BTC-USD`, `ETH-USD`, and the broader Coinbase cross-section rather than in isolation.

## Method

**Terms.** A *session* is a regular NYSE trading day with a `SPY` daily bar. A *night* $t$ spans the interval from the previous session's NYSE close (16:00 New York time, or 13:00 on an early-close day) to 09:00 New York time on session $t$. *Look-ahead bias* is the use of prices or events not yet public when a trade would execute. *Survivorship bias* arises when a sample keeps only assets that remain listed at the end of the study. *Data snooping* is evaluating a hypothesis selected from many candidates without adjusting for the size of the search. A *trial* is one coin's pre-registered 5%-gate test recorded in the family ledger. A *paper trade* is a forward-only evaluation on data arriving after the design cutoff (`2026-12-02`) with no real capital committed. The *multiple-testing corrections* are Benjamini–Hochberg (BH) $q$-values, Holm's step-down adjusted $p$-values, and studentized Romano–Wolf StepM.

### Data, timing, and point-in-time alignment

All cryptocurrency hourly candles come from the public Coinbase Exchange API (`coinbase-exchange`, [`registry/datasets/coinbase-exchange.yaml`](../../registry/datasets/coinbase-exchange.yaml)), a US-regulated exchange that retains historical bars for delisted products up to their last positive-volume trade. The fetcher drops isolated bad-print spikes exceeding $2\times$ or falling below $0.5\times$ both neighboring closes when neighbors agree within 10%. Coinbase Exchange publishes these bars freely without an API key, and the registry restricts site publication to derived results (`publish: derived`). Daily `SPY` bars and hourly front-month E-mini futures (`ES=F` and `NQ=F`) come from Yahoo Finance (`yahoo-finance`, [`registry/datasets/yahoo-finance.yaml`](../../registry/datasets/yahoo-finance.yaml)). Yahoo's terms prohibit redistributing raw prices, so all inputs stay in a local staging store and only derived results appear in this repository.

Coinbase hourly bars open on the UTC hour and close sixty minutes later, so 09:30 New York time is not a bar boundary. To preserve strict point-in-time causality with zero look-ahead, each night's signal ends at the close of the hourly bar finishing at 09:00 New York time on session $t$, thirty minutes before the 09:30 NYSE open. Daylight saving transitions and NYSE early closes follow the exchange calendar (`open_familyoffice/nyse_calendar.py`). If a coin has no trade in the exact closing bar at either endpoint, we fall back to the most recent closed bar within three hours before that timestamp. Otherwise that night is omitted for that coin.

Let $P_{c}(\tau)$ denote coin $c$'s closing price at timestamp $\tau$. For session $t$ following previous close $\tau_{t-1}^{\text{close}}$ and signal cutoff $\tau_{t}^{\text{09:00}}$, the overnight signal $x_{c,t}$, the tradable open-to-close outcome $y_{t}$, the descriptive close-to-close return $y_{t}^{\text{cc}}$, and `SPY`'s overnight gap $g_{t}$ are defined as:

$$
x_{c,t} = \frac{P_{c}(\tau_{t}^{\text{09:00}})}{P_{c}(\tau_{t-1}^{\text{close}})} - 1, \qquad y_{t} = \frac{C_{t}}{O_{t}} - 1, \qquad g_{t} = \frac{1 + y_{t}^{\text{cc}}}{1 + y_{t}} - 1
$$

where $O_{t}$ and $C_{t}$ are `SPY`'s split-adjusted daily open and close on session $t$, and $y_{t}^{\text{cc}}$ uses Yahoo's dividend-adjusted close so that corporate actions fall into the overnight gap $g_{t}$ as in Lou et al. (2019), using Yahoo's 09:30 opening print rather than a first-half-hour volume-weighted price. The main sample runs from `FIL-USD`'s first full overnight interval (`2020-12-02`) through `2026-12-01` ($N = 1{,}506$ NYSE sessions). Nights from `2026-12-02` onward (4 nights at the time of pull) are untouched and reserved for forward paper-trading observation.

### Pre-registered gate, controls, and family screening

Following the issue's pre-specified design, the primary test applies a 5% magnitude gate ($|x_{c,t}| \ge 0.05$) and measures the directional signed open-to-close return on gated nights:

$$
s_{c,t} = \operatorname{sign}(x_{c,t}) \cdot y_{t} \qquad \text{for } |x_{c,t}| \ge 0.05
$$

We test whether the mean of $s_{c,t}$ differs from zero using a Newey–West HAC standard error with 5 lags across consecutive gated nights (Newey & West, 1987). We also report the up-night mean ($x_{c,t} \ge 0.05$) and down-night mean ($x_{c,t} \le -0.05$) separately against non-gated nights using Welch's two-sample $t$-test. Alongside the primary gate, we compute the hit rate (share of gated nights with $s_{c,t} > 0$), sample splits (first half versus second half, weekday versus weekend or holiday nights), and deciles of $x_{c,t}$. We add Fisher's exact test for large `SPY` sessions ($|y_{t}| > 0.015$) following gated versus other nights, plus a descriptive threshold curve at 3%, 5%, 7%, and 10%.

Because coins differ sharply in volatility, we also report a volatility-scaled gate. For each night $t$, let $\sigma_{c,t}$ be the trailing sample standard deviation of coin $c$'s past overnight returns over up to 252 prior nights (minimum 60 prior nights, strictly past data). We compute Filecoin's median multiple $k = \operatorname{median}_{t}(0.05 / \sigma_{\text{FIL},t}) = 0.9129$ over the main sample and apply the coin-specific dynamic gate $|x_{c,t}| \ge k \cdot \sigma_{c,t}$ across all coins.

Paid hourly Databento CME futures (`ES` and `NQ`) were never pulled in this repository. We therefore use two complementary futures controls fixed in the study plan. First, we include `SPY`'s full-sample overnight gap $g_{t}$ across all 1,506 nights, which captures everything overnight futures price into `SPY` by 09:30. Second, we include Yahoo Finance's hourly `ES=F` and `NQ=F` overnight returns from the NYSE close to 09:00 New York time over Yahoo's available 580-night span (`2024-07-18` to `2026-12-01`).

To define the multiple-testing family before examining any return, we screened all 480 non-pegged Coinbase Exchange `*-USD` products (excluding 18 stablecoins, wrapped tokens, and staked derivatives) for positive daily volume in the 299-day window ending `2021-12-31`. Exactly 129 products passed, including 39 subsequently delisted coins. Requiring at least 500 main-sample nights left a final family of $M = 118$ coins. That filter retains 28 delisted coins and drops 11 early-delisted coins that ceased trading before reaching 500 sessions: `GALA-USD`, `KEEP-USD`, `LOOM-USD`, `MCO2-USD`, `MIR-USD`, `RGT-USD`, `RLY-USD`, `TRIBE-USD`, `VGX-USD`, `WLUNA-USD`, and `YFII-USD`. Across all 118 coins, we compute Benjamini–Hochberg $q$-values (which assume independence or positive dependence), Holm adjusted $p$-values, and two-sided studentized Romano–Wolf StepM ($\alpha = 0.05$, 5-session circular block bootstrap, 2,000 replicates, seed `1542`). Both Holm and StepM remain valid under arbitrary cross-sectional dependence, and StepM applies 5-session HAC lags to the full 1,506-session zero-padded series ($s_{c,t}$ on gated nights and $0$ otherwise).

All scripts, tests, and figures were drafted and verified with AI coding assistance (Claude and Antigravity agents working under the maintainer's pre-registered plan on issue `#1542`). Every empirical number comes deterministically from the executed scripts and recorded results.

## Does Filecoin's overnight move predict SPY's next session?

Over the 1,506 NYSE trading nights from `2020-12-02` through `2026-12-01`, `FIL-USD` passes the pre-registered 5% overnight gate on 317 nights (21.0% of all sessions, averaging 52.8 per full year). Those 317 nights split into 163 positive nights ($x_{\text{FIL},t} \ge 5\%$) and 154 negative nights ($x_{\text{FIL},t} \le -5\%$). On those 317 nights, `SPY`'s tradable open-to-close return in the direction of Filecoin's move averages $-4.2$ bp ($t = -0.97$, $p = 0.334$), with a directional hit rate of 48.3% (Table 1). Neither tail supports the directional hypothesis. After Filecoin rises at least 5% overnight, `SPY` averages $+6.1$ bp from open to close, indistinguishable from the $-0.1$ bp mean on non-gated nights (Welch $t = 1.11$, $p = 0.268$). After Filecoin falls at least 5% overnight, `SPY` averages $+15.0$ bp from open to close (Welch $t = 1.80$, $p = 0.074$), moving *opposite* to Filecoin's drop rather than continuing downward.

By contrast, measuring `SPY` close-to-close reproduces the maintainer's visual impression with high statistical significance (Figure 1 and Table 1). Over the exact same 317 gated nights, `SPY`'s close-to-close signed return averages $+32.1$ bp ($t = 4.92$, $p = 8.9 \times 10^{-7}$, hit rate 57.7%). That average splits cleanly into $+39.8$ bp after large up nights (Welch $t = 3.99$, $p = 9.1 \times 10^{-5}$) and $-24.0$ bp after large down nights (Welch $t = -2.92$, $p = 0.0039$), compared with $+5.0$ bp on non-gated nights. Summed across 2020 to 2026, the non-tradable close-to-close return climbs steadily to $+101.8\%$, whereas the tradable open-to-close return drifts downward to $-13.2\%$ (Figure 1). The entire apparent signal resides inside the overnight gap between the 16:00 close and the 09:30 open, before an open-to-close trade can enter.

![Animated cumulative signed SPY return on 317 gated Filecoin nights from 2020 to 2026, comparing close-to-close against open-to-close](media/buildup.svg)

**Figure 1.** Cumulative signed `SPY` return over the 317 nights with $|x_{\text{FIL},t}| \ge 5\%$ (`2020-12-02` to `2026-12-01`), revealed year by year. The close-to-close curve (which includes `SPY`'s overnight gap) accumulates $+101.8\%$ ($t = 4.92$), whereas the tradable open-to-close curve starting at 09:30 accumulates $-13.2\%$ ($t = -0.97$).

**Table 1.** Primary 5%-gate tests on `SPY` returns (`2020-12-02` to `2026-12-01`, 1,506 nights) for `FIL-USD`, `BTC-USD`, and `ETH-USD`, comparing tradable open-to-close returns against non-tradable close-to-close returns.

| Coin and outcome | Gated ($N$) | Up / Down | Signed mean (bp) | HAC $t$ | $p$-value | Hit rate | Up mean (bp) | Down mean (bp) | Other mean (bp) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `FIL-USD` open-to-close (main) | 317 | 163 / 154 | $-4.2$ | $-0.97$ | 0.3340 | 48.3% | $+6.1$ | $+15.0$ | $-0.1$ |
| `FIL-USD` close-to-close (desc.) | 317 | 163 / 154 | $+32.1$ | $+4.92$ | $8.9 \times 10^{-7}$ | 57.7% | $+39.8$ | $-24.0$ | $+5.0$ |
| `BTC-USD` open-to-close | 118 | 67 / 51 | $-10.3$ | $-1.43$ | 0.1523 | 48.3% | $-3.9$ | $+18.8$ | $+1.8$ |
| `BTC-USD` close-to-close (desc.) | 118 | 67 / 51 | $+43.8$ | $+3.76$ | 0.0002 | 57.6% | $+40.1$ | $-48.6$ | $+6.1$ |
| `ETH-USD` open-to-close | 202 | 109 / 93 | $-8.1$ | $-1.45$ | 0.1483 | 47.0% | $-3.3$ | $+13.7$ | $+1.7$ |
| `ETH-USD` close-to-close (desc.) | 202 | 109 / 93 | $+50.3$ | $+5.03$ | $5.0 \times 10^{-7}$ | 61.4% | $+53.6$ | $-46.5$ | $+5.5$ |

Continuous and indicator regressions over all 1,506 nights tell the same story (Table 2). Regressing `SPY` open-to-close directly on Filecoin's continuous overnight return yields a slope of $-0.0007$ ($t = -0.21$, $p = 0.833$, $R^2 = 0.002\%$). Adding `SPY`'s overnight gap $g_{t}$ flips the slope to $+0.0013$ ($t = 0.40$, $p = 0.691$) while the gap itself carries a mildly negative slope ($-0.0694$, $t = -1.20$), reflecting weak daytime mean reversion of overnight gaps. By contrast, regressing close-to-close `SPY` on Filecoin's overnight return produces a slope of $+0.0275$ ($t = 4.67$, $p = 3.0 \times 10^{-6}$, $R^2 = 2.21\%$).

**Table 2.** Full-sample OLS regressions with 5-lag Newey–West HAC standard errors (`2020-12-02` to `2026-12-01`, $N = 1{,}506$ nights). Indicator coefficients (`Up`, `Down`) are reported in basis points.

| Coin | Dependent variable | Specification | Signal / `Up` | HAC $t$ | `Down` (bp) | `Down` $t$ | Gap slope | Gap $t$ | $R^2$ |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `FIL-USD` | Open-to-close | $x$ | $-0.0007$ | $-0.21$ | — | — | — | — | 0.00% |
| `FIL-USD` | Open-to-close | $x + \text{gap}$ | $+0.0013$ | $+0.40$ | — | — | $-0.0694$ | $-1.20$ | 0.24% |
| `FIL-USD` | Open-to-close | `up + down` | $+6.3$ bp | $+1.09$ | $+15.2$ | $+1.90$ | — | — | 0.30% |
| `FIL-USD` | Open-to-close | `up + down + gap` | $+8.0$ bp | $+1.34$ | $+12.6$ | $+1.64$ | $-0.0594$ | $-1.04$ | 0.47% |
| `FIL-USD` | Close-to-close | $x$ | $+0.0275$ | $+4.67$ | — | — | — | — | 2.21% |
| `BTC-USD` | Open-to-close | $x$ | $-0.0107$ | $-1.43$ | — | — | — | — | 0.13% |
| `BTC-USD` | Open-to-close | $x + \text{gap}$ | $-0.0058$ | $-0.82$ | — | — | $-0.0556$ | $-0.93$ | 0.27% |
| `BTC-USD` | Close-to-close | $x$ | $+0.0780$ | $+6.59$ | — | — | — | — | 4.74% |
| `ETH-USD` | Open-to-close | $x$ | $-0.0118$ | $-1.98$ | — | — | — | — | 0.29% |
| `ETH-USD` | Open-to-close | $x + \text{gap}$ | $-0.0089$ | $-1.56$ | — | — | $-0.0417$ | $-0.70$ | 0.37% |
| `ETH-USD` | Close-to-close | $x$ | $+0.0594$ | $+5.90$ | — | — | — | — | 5.06% |

## Do subsamples, day types, thresholds and volatility scaling change the verdict?

A real effect could hide inside a specific regime, day type, or alternative cutoff. We therefore split the main sample into equal halves and separate weekday nights from multi-day weekend and holiday nights. We also apply the volatility gate $k \cdot \sigma_{c,t}$ and inspect the descriptive threshold curve at 3%, 5%, 7%, and 10% (Figure 2 and Table 3). Every Filecoin subsample produces a negative signed open-to-close mean with a 95% HAC interval spanning zero. In the first half (`2020-12-02` to `2023-11-29`, 753 nights, 165 gated), the signed mean is $-2.9$ bp ($t = -0.50$, $p = 0.620$, hit rate 50.3%). In the second half (`2023-11-30` to `2026-12-01`, 753 nights, 152 gated), it is $-5.5$ bp ($t = -0.88$, $p = 0.380$, hit rate 46.1%).

Cryptocurrency markets trade continuously over weekends and US market holidays, making weekend nights much longer than weekday nights. Consequently, weekend and holiday nights pass the 5% gate more than three times as often: 147 of 328 nights (44.8%) versus 170 of 1,178 weekday nights (14.4%). Annual gated counts for Filecoin vary with crypto volatility: 2 nights in partial 2020 (21 sessions), 76 in 2021 (45 up, 31 down), 62 in 2022 (29 up, 33 down), and 26 in 2023 (17 up, 9 down). Later years show 49 in 2024 (27 up, 22 down), 56 in 2025 (25 up, 31 down), and 46 in 2026 through December 1 (19 up, 27 down). Neither calendar split shows continuation: weekday nights average $-1.3$ bp ($t = -0.20$, $p = 0.838$, hit rate 49.4%) and weekend/holiday nights average $-7.4$ bp ($t = -1.37$, $p = 0.171$, hit rate 46.9%).

![Left panel showing 95% HAC intervals for FIL splits, BTC, and ETH, and right panel showing the descriptive 3% to 10% threshold curve](media/subsamples.svg)

**Figure 2.** Left: signed `SPY` open-to-close mean returns (bp) with 95% HAC confidence intervals across `FIL-USD` subsamples, the volatility-scaled gate, `BTC-USD`, and `ETH-USD` (gated night counts in parentheses). Right: descriptive threshold curve across 3%, 5%, 7%, and 10% gates, with the pre-registered 5% gate marked.

**Table 3.** `FIL-USD` subsample splits, volatility-scaled gate ($k = 0.9129\sigma$), and descriptive threshold curve (3%, 5%, 7%, and 10%) on `SPY` open-to-close returns.

| Test or split | Sample nights | Gated ($N$) | Up / Down | Signed mean (bp) | HAC $t$ | $p$-value | Hit rate | Up mean (bp) | Down mean (bp) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Main 5% gate | 1,506 | 317 | 163 / 154 | $-4.2$ | $-0.97$ | 0.3340 | 48.3% | $+6.1$ | $+15.0$ |
| First half (`2020-12-02` to `2023-11-29`) | 753 | 165 | 92 / 73 | $-2.9$ | $-0.50$ | 0.6204 | 50.3% | $+8.1$ | $+16.9$ |
| Second half (`2023-11-30` to `2026-12-01`) | 753 | 152 | 71 / 81 | $-5.5$ | $-0.88$ | 0.3804 | 46.1% | $+3.5$ | $+13.4$ |
| Weekday nights | 1,178 | 170 | 90 / 80 | $-1.3$ | $-0.20$ | 0.8380 | 49.4% | $+7.8$ | $+11.6$ |
| Weekend and holiday nights | 328 | 147 | 73 / 74 | $-7.4$ | $-1.37$ | 0.1710 | 46.9% | $+4.1$ | $+18.7$ |
| Volatility-scaled gate ($k = 0.913\sigma$) | 1,446 | 283 | 146 / 137 | $-2.2$ | $-0.51$ | 0.6097 | 49.5% | $+6.0$ | $+11.1$ |
| Descriptive threshold: 3% | 1,506 | 569 | 284 / 285 | $-0.8$ | $-0.25$ | 0.8028 | 49.9% | $+7.2$ | $+8.7$ |
| Descriptive threshold: 7% | 1,506 | 173 | 92 / 81 | $-3.0$ | $-0.53$ | 0.5965 | 48.6% | $+11.1$ | $+19.1$ |
| Descriptive threshold: 10% | 1,506 | 90 | 51 / 39 | $+8.8$ | $+0.95$ | 0.3422 | 55.6% | $+16.8$ | $+1.7$ |

The descriptive threshold curve shows that the negative verdict is not an artifact of picking 5% (Figure 2 and Table 3). For Filecoin, the signed open-to-close mean is $-0.8$ bp at 3% ($t = -0.25$), $-4.2$ bp at 5% ($t = -0.97$), $-3.0$ bp at 7% ($t = -0.53$), and $+8.8$ bp at 10% over just 90 nights ($t = 0.95$, $p = 0.342$). For `BTC-USD` and `ETH-USD`, higher thresholds become progressively more negative, reaching $-34.2$ bp ($t = -1.95$, 13 nights) and $-24.3$ bp ($t = -1.34$, 37 nights) at 10%. Scaling the gate to each coin's trailing 252-night volatility ($k = 0.9129$, from Filecoin's median overnight standard deviation of 5.48%) equalizes event frequencies across coins (`FIL-USD` 283 nights, `BTC-USD` 340 nights, `ETH-USD` 324 nights). Under that dynamic gate, Filecoin remains firmly at noise ($-2.2$ bp, $t = -0.51$, $p = 0.610$). Under the volatility-scaled gate, `BTC-USD` reaches $-7.6$ bp ($t = -2.11$, $p = 0.035$) and `ETH-USD` reaches $-6.7$ bp ($t = -1.50$, $p = 0.133$), again in the reversal direction rather than continuation.

Sorting all 1,506 nights into ten deciles of Filecoin's overnight move shows no monotonic relation with `SPY`'s daytime session (Figure 3 and Table 4). After the bottom decile (D1, mean Filecoin return $-9.30\%$), `SPY` posts its *highest* open-to-close average of $+12.9$ bp and rises 57.6% of the time. By comparison, the top decile (D10, mean Filecoin return $+10.53\%$) averages $+6.8$ bp with a 56.0% positive-session rate. Nor does Filecoin forecast large unsigned equity swings: sessions with $|y_{t}| > 1.5\%$ follow 21 of 317 gated Filecoin nights (6.62%) compared with 80 of 1,189 non-gated nights (6.73%, Fisher's exact $p = 1.000$). By contrast, large `SPY` sessions occur significantly more often after 5% nights in `ETH-USD` (12.38% versus 5.83%, $p = 0.0013$) and marginally more often after `BTC-USD` (11.02% versus 6.34%, $p = 0.056$). That difference is mechanical. A 5% move is a rare tail shock for Bitcoin and Ether that clusters during high-volatility macro episodes, whereas Filecoin's higher baseline volatility triggers a 5% move on one night in five even in calm equity regimes.

![Left panel showing SPY open-to-close returns across ten FIL overnight deciles, and right panel showing frequency of large SPY sessions after 5% gated vs other nights for FIL, BTC, and ETH](media/deciles.svg)

**Figure 3.** Left: mean `SPY` open-to-close return (bp) across ten deciles of `FIL-USD`'s overnight return (D1 lowest at $-9.30\%$, D10 highest at $+10.53\%$). Right: share of `SPY` sessions with $|y_{t}| > 1.5\%$ following 5% gated nights against non-gated nights for `FIL-USD`, `BTC-USD`, and `ETH-USD`, with two-sided Fisher's exact $p$-values.

**Table 4.** Ten deciles of `FIL-USD`'s overnight return (`2020-12-02` to `2026-12-01`, 1,506 nights) and the subsequent `SPY` open-to-close session.

| Decile | Nights | Mean `FIL-USD` overnight | Mean `SPY` open-to-close (bp) | Share of `SPY` sessions $> 0$ |
| --- | --- | --- | --- | --- |
| D1 (lowest) | 151 | $-9.30\%$ | $+12.9$ | 57.6% |
| D2 | 151 | $-3.79\%$ | $+4.3$ | 52.3% |
| D3 | 151 | $-2.19\%$ | $-9.9$ | 51.0% |
| D4 | 151 | $-1.25\%$ | $+11.5$ | 55.6% |
| D5 | 151 | $-0.47\%$ | $-10.4$ | 50.3% |
| D6 | 151 | $+0.25\%$ | $+0.4$ | 51.0% |
| D7 | 150 | $+1.10\%$ | $-2.0$ | 50.0% |
| D8 | 150 | $+2.19\%$ | $-1.1$ | 58.7% |
| D9 | 150 | $+3.93\%$ | $+8.3$ | 54.7% |
| D10 (highest) | 150 | $+10.53\%$ | $+6.8$ | 56.0% |

## Do equity futures or major cryptocurrencies explain the pattern?

Comparing Filecoin against overnight equity index futures and against Bitcoin and Ether reveals both why the anecdotal observation arises and why Filecoin adds nothing unique. Over the 580-night span where Yahoo Finance provides hourly `ES=F` and `NQ=F` bars (`2024-07-18` to `2026-12-01`), Filecoin's overnight return correlates strongly with E-mini S&P 500 futures ($r = 0.324$) and E-mini Nasdaq-100 futures ($r = 0.330$). On this overlap, Filecoin's 5% gate (118 nights: 55 up and 63 down) gives $-2.6$ bp ($t = -0.35$, $p = 0.727$, hit rate 50.0%). In linear regressions of `SPY` open-to-close on overnight returns (Table 5), Filecoin alone has a slope of $-0.0075$ ($t = -1.27$, $p = 0.204$, $R^2 = 0.18\%$). When `ES=F` and `NQ=F` are included, Filecoin's coefficient shrinks by half to $-0.0036$ ($t = -0.56$, $p = 0.575$), and adding Filecoin lifts $R^2$ by only 0.04 percentage points (from 2.02% to 2.06%).

**Table 5.** Overnight equity-futures control regressions (`2024-07-18` to `2026-12-01`, $N = 580$ nights, 5-lag Newey–West HAC errors). Dependent variable is `SPY` open-to-close return.

| Model | `FIL-USD` slope | `FIL-USD` $t$ | `ES=F` slope | `ES=F` $t$ | `NQ=F` slope | `NQ=F` $t$ | $R^2$ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `FIL-USD` alone | $-0.0075$ | $-1.27$ | — | — | — | — | 0.18% |
| `ES=F` + `NQ=F` | — | — | $-0.5608$ | $-1.44$ | $+0.3181$ | $+1.30$ | 2.02% |
| `FIL-USD` + `ES=F` + `NQ=F` | $-0.0036$ | $-0.56$ | $-0.5578$ | $-1.43$ | $+0.3225$ | $+1.33$ | 2.06% |

The major-cryptocurrency controls point in the same direction (Tables 1 and 2). Both `BTC-USD` and `ETH-USD` exhibit *stronger* close-to-close co-movement with `SPY` than Filecoin does: `BTC-USD` explains 4.74% of `SPY`'s close-to-close variance ($t = 6.59$) and `ETH-USD` explains 5.06% ($t = 5.90$), more than double Filecoin's 2.21% ($t = 4.67$). On the tradable open-to-close return, `BTC-USD` ($-10.3$ bp, $t = -1.43$) and `ETH-USD` ($-8.1$ bp, $t = -1.45$) are also negative and show no positive continuation. In the continuous open-to-close regression, `ETH-USD`'s standalone slope is marginally negative ($-0.0118$, $t = -1.98$, $p = 0.048$), but controlling for `SPY`'s overnight gap weakens it to $-0.0089$ ($t = -1.56$, $p = 0.118$). Whatever overnight macro information moves cryptocurrency prices is shared across the crypto complex and equity futures and is priced into `SPY` by the 09:30 open.

## Does Filecoin stand out across the 118-coin Coinbase family?

Because Filecoin was noticed by eye from a broad universe of tokens, evaluating it fairly requires testing the entire eligible Coinbase cross-section under identical rules. Across all 118 Coinbase USD products that traded by `2021-12-31` and have at least 500 main-sample nights (including 28 subsequently delisted products), **zero coins survive multiple-testing correction** under any of the three procedures (Figure 4 and Table 6). Studentized two-sided Romano–Wolf StepM ($\alpha = 0.05$, 5-session circular blocks, 2,000 draws, seed `1542`) rejects zero of 236 long and short series. Benjamini–Hochberg false discovery rate control gives a minimum $q$-value of 0.361 across all 118 coins, and Holm's step-down family-wise correction gives a minimum adjusted $p$-value of 0.368.

The cross-sectional distribution is notably shifted below zero rather than centered on positive continuation (Figure 4). Exactly 85 of 118 coins (72.0%) have a negative 5%-gate signed open-to-close mean, with a family median of $-2.6$ bp and a median HAC $t$-statistic of $-0.46$ (mean $t = -0.49$). Not a single coin in the entire 118-coin family reaches a standalone positive $t$-statistic of $1.96$: the highest positive value is `NU-USD` (delisted in February 2023) at $+10.3$ bp ($t = 1.57$, $p = 0.117$, BH $q = 0.906$, Holm $p = 1.000$). Only three coins of 118 (2.5%, fewer than the 5% expected by chance under an independent null) exceed $|t| = 1.96$, and all three are negative: `MDT-USD` ($t = -2.96$, $p = 0.0031$), `KRL-USD` ($t = -2.74$, $p = 0.0061$), and `POLS-USD` ($t = -1.97$, $p = 0.0492$). Filecoin sits quietly in the middle of the distribution at $t = -0.97$, ranking 41st of 118 by $|t|$ and 85th of 118 by signed $t$ (highest to lowest, BH $q = 0.906$, Holm $p = 1.000$).

![Left panel showing sorted 5%-gate HAC t-statistics across 118 Coinbase coins, and right panel comparing 5%-gate and volatility-scaled gate t-statistics](media/family.svg)

**Figure 4.** Left: sorted 5%-gate HAC $t$-statistics across all 118 eligible Coinbase Exchange coins (`2020-12-02` to `2026-12-01`), with reference rules at $\pm 1.96$. Right: each coin's 5%-gate $t$-statistic plotted against its volatility-scaled gate ($k = 0.913\sigma$) $t$-statistic. Zero coins survive StepM, BH, or Holm.

The volatility-scaled gate ($k = 0.9129\sigma$) yields an almost identical cross-sectional picture (Figure 4, right panel). Across the 118 coins, 88 (74.6%) have negative volatility-gated signed returns, with a median $t$-statistic of $-0.55$, a maximum positive $t$-statistic of $+1.37$, and seven coins below $-1.96$. The slight negative tilt across nearly three-quarters of the Coinbase cross-section reflects the common cryptocurrency market factor (Liu et al., 2022) co-moving with `SPY`'s overnight gap. That gap mildly mean-reverts during the regular session in this sample (Table 2, gap slope $-0.0694$, $t = -1.20$). Table 6 reports the top ten coins by $|t|$ alongside `FIL-USD`, `BTC-USD`, and `ETH-USD`, and Appendix B prints the full 118-coin table (Table 7).

**Table 6.** Top ten coins by $|t|$ in the 118-coin Coinbase family under the 5% gate, plus `FIL-USD`, `BTC-USD`, and `ETH-USD` (zero StepM rejections across all 118 coins).

| $\lvert t \rvert$ rank | Coin | Nights | Gated | Mean (bp) | HAC $t$ | $p$-value | BH $q$ | Holm $p$ | Hit rate | Vol-gate $t$ |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | `MDT-USD` | 1,254 | 304 | $-13.1$ | $-2.96$ | 0.0031 | 0.361 | 0.368 | 46.1% | $-2.24$ |
| 2 | `KRL-USD` | 1,275 | 121 | $-20.0$ | $-2.74$ | 0.0061 | 0.361 | 0.716 | 38.0% | $-1.38$ |
| 3 | `POLS-USD` | 1,254 | 252 | $-10.4$ | $-1.97$ | 0.0492 | 0.906 | 1.000 | 46.0% | $-2.15$ |
| 4 | `SUPER-USD` | 1,254 | 363 | $-8.3$ | $-1.89$ | 0.0586 | 0.906 | 1.000 | 46.0% | $-1.62$ |
| 5 | `LTC-USD` | 1,506 | 239 | $-9.6$ | $-1.80$ | 0.0717 | 0.906 | 1.000 | 48.1% | $-0.94$ |
| 6 | `BOND-USD` | 570 | 115 | $-20.0$ | $-1.71$ | 0.0875 | 0.906 | 1.000 | 40.9% | $-0.63$ |
| 7 | `CHZ-USD` | 1,382 | 296 | $-7.9$ | $-1.68$ | 0.0929 | 0.906 | 1.000 | 46.6% | $-1.92$ |
| 8 | `DOGE-USD` | 1,382 | 240 | $-9.5$ | $-1.63$ | 0.1025 | 0.906 | 1.000 | 46.2% | $-1.99$ |
| 9 | `FARM-USD` | 1,360 | 222 | $-8.7$ | $-1.63$ | 0.1040 | 0.906 | 1.000 | 46.4% | $-0.61$ |
| 10 | `NU-USD` | 548 | 177 | $+10.3$ | $+1.57$ | 0.1168 | 0.906 | 1.000 | 59.3% | $+0.28$ |
| 18 | `ETH-USD` | 1,506 | 202 | $-8.1$ | $-1.45$ | 0.1483 | 0.906 | 1.000 | 47.0% | $-1.50$ |
| 19 | `BTC-USD` | 1,506 | 118 | $-10.3$ | $-1.43$ | 0.1523 | 0.906 | 1.000 | 48.3% | $-2.11$ |
| 41 | `FIL-USD` | 1,506 | 317 | $-4.2$ | $-0.97$ | 0.3340 | 0.906 | 1.000 | 48.3% | $-0.51$ |

## Discussion

Taken together, the four experiments resolve the paradox between the maintainer's lived observation and the absence of a tradable edge. When a trader observes Filecoin swinging more than 5% overnight and later sees the S&P 500 closing sharply in the same direction, that co-occurrence is real in the data. On close-to-close `SPY` returns, Filecoin's 5% nights move in the same direction 57.7% of the time with an average signed move of $+32.1$ bp ($t = 4.92$). The mechanism is simultaneous overnight risk-sentiment discovery. Both cryptocurrencies and CME equity index futures react to overnight Asian, European, and macroeconomic news ($r = 0.324$ between `FIL-USD` and `ES=F`, and $r = 0.330$ with `NQ=F`), and `BTC-USD` and `ETH-USD` show an even tighter close-to-close link with `SPY` ($R^2 = 4.74\%$ and $5.06\%$).

Once the NYSE opens at 09:30, however, `SPY`'s opening print has already absorbed that overnight information. Buying or shorting `SPY` at the open in the direction of Filecoin's overnight move loses $4.2$ bp per gated session before spreads, commissions, or taxes, and loses money in both halves of the six-year sample. Even the mild contrarian tendency visible across 85 of 118 coins (and at $t = -2.11$ for volatility-gated `BTC-USD`) fails every family-wise correction. It mirrors the mild daytime reversal of `SPY`'s overnight gap documented in Table 2 (gap slope $-0.0694$, $t = -1.20$), a pattern qualitatively reminiscent of Lou et al.'s (2019) overnight–intraday tension. No coin-specific alpha remains after controlling for `SPY`'s opening gap.

**Stated decision.** Filecoin's overnight move does not predict `SPY`'s tradable open-to-close session, fails in both sample halves, adds nothing over `SPY`'s overnight gap or E-mini futures, and ranks 41st of 118 Coinbase coins with zero family-wise discoveries. We therefore record **no effect** and do not open a follow-up strategy under `choose-next-experiment`. Nor do we promote a contrarian crypto-fade strategy from the negative family tail, because zero of 236 two-sided StepM tests pass at the 5% level and any switch in sign after seeing the data would constitute post-hoc snooping (Novy-Marx, 2015).

## Limitations

- **Thirty-minute signal lag before the open.** Because Coinbase Exchange hourly bars align to UTC hours, our signal ends at 09:00 New York time rather than 09:30. Any Filecoin information arriving between 09:00 and 09:30 is omitted, although `SPY`'s 09:30 opening gap already captures contemporaneous equity repricing over that half-hour.
- **Short hourly futures overlap.** Because paid Databento CME hourly bars were unavailable, direct `ES=F` and `NQ=F` regressions span only 580 nights (`2024-07-18` to `2026-12-01`). Our full-sample gap control covers all 1,506 nights and is strictly stronger for equity information priced by 09:30, but does not separate S&P 500 from Nasdaq-100 futures before July 2024.
- **Single regulated crypto venue.** All cryptocurrency bars come from Coinbase Exchange to avoid unregulated wash-trading venues (Cong et al., 2023). Higher-volume offshore venues might show slightly different overnight prices on thin altcoins, though arbitrage keeps major pairs closely aligned.
- **Early-delisted coins below the 500-night floor.** Our family retains 28 delisted Coinbase coins that met the pre-specified 500-night minimum, but excludes 11 coins delisted earlier (such as `WLUNA-USD`). Because those 11 coins are short-lived distressed tokens, including them would only increase the multiple-testing denominator and further tighten family-wise thresholds.
- **Gross open-to-close returns before costs.** All open-to-close returns are measured gross of commissions, opening and closing spreads, and taxes. Because gross signed returns are already negative across Filecoin, Bitcoin, Ether, and 85 of 118 family coins, deducting trading costs would only deepen the negative outcome.
- **Short post-cutoff holdout.** Only 4 trading nights fell after the `2026-12-02` holdout boundary at the time of data collection, and those nights were left untouched. With a negative six-year main sample ($t = -0.97$) and zero family discoveries, extending the holdout would not justify live or paper trading.
- **Statistical power on rare tail thresholds.** At 5%, 317 gated nights give a tight HAC standard error of $4.3$ bp, which rules out any $+10$ bp continuation effect. Rarer thresholds such as 10% ($N = 90$ nights, standard error $9.3$ bp) have lower power and remain descriptive only.

## Conclusion

Filecoin's overnight move between the NYSE close and 09:00 New York time does not predict the next US regular equity session. Over 1,506 trading nights from December 2020 through December 2026, the pre-registered 5% gate yields a tradable `SPY` open-to-close signed return of $-4.2$ bp ($t = -0.97$, $p = 0.334$, hit rate 48.3%). The sign is negative in both halves and across weekday and weekend nights, with no incremental power beyond `SPY`'s overnight gap or E-mini equity futures. Across the full survivorship-bias-free family of 118 Coinbase coins, zero coins survive Romano–Wolf StepM, Benjamini–Hochberg, or Holm corrections, and Filecoin ranks 41st by $|t|$. The striking anecdotal impression comes entirely from contemporaneous overnight co-movement inside non-tradable close-to-close returns ($+32.1$ bp, $t = 4.92$), which is already priced into the 09:30 open. No Filecoin overnight strategy is warranted.

## References

- Ammann, M., Burdorf, T., Liebi, L. J., & Stöckl, S. (2022). *Survivorship and delisting bias in cryptocurrency markets*. University of St. Gallen working paper. [alexandria.unisg.ch](https://www.alexandria.unisg.ch/handle/20.500.14171/108037).
- Benjamini, Y., & Hochberg, Y. (1995). *Controlling the false discovery rate: A practical and powerful approach to multiple testing*. Journal of the Royal Statistical Society: Series B (Methodological), 57(1), 289–300. [doi.org/10.1111/j.2517-6161.1995.tb02031.x](https://doi.org/10.1111/j.2517-6161.1995.tb02031.x).
- Cong, L. W., Li, X., Tang, K., & Yang, Y. (2023). *Crypto wash trading*. Management Science, 69(11), 6427–6454. [doi.org/10.1287/mnsc.2021.02709](https://doi.org/10.1287/mnsc.2021.02709).
- Gao, L., Han, Y., Li, S. Z., & Zhou, G. (2018). *Market intraday momentum*. Journal of Financial Economics, 129(2), 394–414. [doi.org/10.1016/j.jfineco.2018.05.009](https://doi.org/10.1016/j.jfineco.2018.05.009).
- Hansen, P. R. (2005). *A test for superior predictive ability*. Journal of Business & Economic Statistics, 23(4), 365–380. [doi.org/10.1198/073500105000000063](https://doi.org/10.1198/073500105000000063).
- Harvey, C. R., & Liu, Y. (2015). *Backtesting*. Journal of Portfolio Management, 42(1), 13–28. [doi.org/10.3905/jpm.2015.42.1.013](https://doi.org/10.3905/jpm.2015.42.1.013).
- Holm, S. (1979). *A simple sequentially rejective multiple test procedure*. Scandinavian Journal of Statistics, 6(2), 65–70. [jstor.org/stable/4615733](https://www.jstor.org/stable/4615733).
- James, G., Witten, D., Hastie, T., Tibshirani, R., & Taylor, J. (2023). *An introduction to statistical learning, with applications in Python*. Springer. [statlearning.com](https://www.statlearning.com).
- Liu, Y., Tsyvinski, A., & Wu, X. (2022). *Common risk factors in cryptocurrency*. Journal of Finance, 77(2), 1133–1177. [doi.org/10.1111/jofi.13119](https://doi.org/10.1111/jofi.13119).
- Lou, D., Polk, C., & Skouras, S. (2019). *A tug of war: Overnight versus intraday expected returns*. Journal of Financial Economics, 134(1), 192–213. [doi.org/10.1016/j.jfineco.2019.03.011](https://doi.org/10.1016/j.jfineco.2019.03.011).
- Newey, W. K., & West, K. D. (1987). *A simple, positive semi-definite, heteroskedasticity and autocorrelation consistent covariance matrix*. Econometrica, 55(3), 703–708. [doi.org/10.2307/1913610](https://doi.org/10.2307/1913610).
- Novy-Marx, R. (2015). *Backtesting strategies based on multiple signals*. NBER Working Paper 21329. [nber.org/papers/w21329](https://www.nber.org/papers/w21329).
- Politis, D. N., & Romano, J. P. (1992). *A circular block-resampling procedure for stationary data*. In R. LePage & L. Billard (Eds.), Exploring the limits of bootstrap (pp. 263–270). Wiley. [stat.purdue.edu](https://www.stat.purdue.edu/research/technical-reports/1991).
- Romano, J. P., & Wolf, M. (2005). *Stepwise multiple testing as formalized data snooping*. Econometrica, 73(4), 1237–1282. [doi.org/10.1111/j.1468-0262.2005.00615.x](https://doi.org/10.1111/j.1468-0262.2005.00615.x).
- Welch, I., & Goyal, A. (2008). *A comprehensive look at the empirical performance of equity premium prediction*. Review of Financial Studies, 21(4), 1455–1508. [doi.org/10.1093/rfs/hhm014](https://doi.org/10.1093/rfs/hhm014).
- White, H. (2000). *A reality check for data snooping*. Econometrica, 68(5), 1097–1126. [doi.org/10.1111/1468-0262.00152](https://doi.org/10.1111/1468-0262.00152).

## Appendices

### Appendix A: Reproduce

The study pulls Coinbase Exchange hourly bars (`FIL-USD` and the screened 129-coin family), `SPY` daily bars, and Yahoo Finance hourly `ES=F` and `NQ=F` bars into a local staging store outside the repository (`~/.cache/open-familyoffice/volume-staging/fil-overnight`). It then writes every derived metric to [`results.jsonl`](results.jsonl) and draws all four figures from that file. The Romano–Wolf StepM bootstrap uses fixed seed `1542` (2,000 replicates, block length 5 sessions, 5 Newey–West lags, $\alpha = 0.05$). All data was pulled on `2026-12-08` UTC, and `FIL-USD` daily and hourly histories were uploaded to the project's Modal Volume (`observations/coinbase-exchange/FIL-USD.jsonl` and `FIL-USD@hourly.jsonl`).

```bash
uv run python scripts/fil_overnight_data.py
uv run python scripts/fil_overnight_experiments.py
uv run python scripts/paper_figures.py
uv run pytest tests/test_fil_overnight.py tests/test_paper_figures.py tests/test_papers.py
```

The ticker registration is [`registry/tickers/FIL-USD.yaml`](../../registry/tickers/FIL-USD.yaml), the data puller is [`scripts/fil_overnight_data.py`](../../scripts/fil_overnight_data.py), the statistical measures are in [`scripts/fil_overnight_model.py`](../../scripts/fil_overnight_model.py), the experiment runner is [`scripts/fil_overnight_experiments.py`](../../scripts/fil_overnight_experiments.py), and the figures are generated by [`scripts/fil_overnight_figures.py`](../../scripts/fil_overnight_figures.py) via [`scripts/paper_figures.py`](../../scripts/paper_figures.py).

### Appendix B: Full 118-coin Coinbase family results

**Table 7.** Complete 5%-gate, continuous slope, multiple-testing, and volatility-scaled ($k = 0.9129\sigma$) results for all 118 eligible Coinbase Exchange USD products (`2020-12-02` to `2026-12-01`), ordered by $|t|$ under the 5% gate. Zero coins are rejected by two-sided Romano–Wolf StepM ($\alpha = 0.05$).

| Rank | Coin | Nights | Gated | Mean (bp) | HAC $t$ | $p$ | BH $q$ | Holm $p$ | Hit | Slope ($\beta$) | $\beta$ $t$ | Vol-gated | Vol mean (bp) | Vol $t$ |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | `MDT-USD` | 1,254 | 304 | -13.1 | -2.96 | 0.0031 | 0.361 | 0.368 | 46.1% | -0.0057 | -2.10 | 196 | -11.3 | -2.24 |
| 2 | `KRL-USD` | 1,275 | 121 | -20.0 | -2.74 | 0.0061 | 0.361 | 0.716 | 38.0% | -0.0104 | -1.91 | 177 | -7.4 | -1.38 |
| 3 | `POLS-USD` | 1,254 | 252 | -10.4 | -1.97 | 0.0492 | 0.906 | 1.000 | 46.0% | -0.0031 | -0.81 | 202 | -11.2 | -2.15 |
| 4 | `SUPER-USD` | 1,254 | 363 | -8.3 | -1.89 | 0.0586 | 0.906 | 1.000 | 46.0% | -0.0037 | -1.04 | 238 | -8.6 | -1.62 |
| 5 | `LTC-USD` | 1,506 | 239 | -9.6 | -1.80 | 0.0717 | 0.906 | 1.000 | 48.1% | -0.0108 | -2.05 | 286 | -4.6 | -0.94 |
| 6 | `BOND-USD` | 570 | 115 | -20.0 | -1.71 | 0.0875 | 0.906 | 1.000 | 40.9% | -0.0063 | -1.98 | 54 | -11.5 | -0.63 |
| 7 | `CHZ-USD` | 1,382 | 296 | -7.9 | -1.68 | 0.0929 | 0.906 | 1.000 | 46.6% | -0.0058 | -1.15 | 307 | -8.7 | -1.92 |
| 8 | `DOGE-USD` | 1,382 | 240 | -9.5 | -1.63 | 0.1025 | 0.906 | 1.000 | 46.2% | -0.0064 | -1.40 | 260 | -9.2 | -1.99 |
| 9 | `FARM-USD` | 1,360 | 222 | -8.7 | -1.63 | 0.1040 | 0.906 | 1.000 | 46.4% | -0.0009 | -0.34 | 225 | -2.8 | -0.61 |
| 10 | `NU-USD` | 548 | 177 | +10.3 | +1.57 | 0.1168 | 0.906 | 1.000 | 59.3% | +0.0007 | +0.51 | 37 | +2.8 | +0.28 |
| 11 | `GTC-USD` | 1,382 | 421 | -5.6 | -1.55 | 0.1212 | 0.906 | 1.000 | 48.2% | -0.0038 | -1.22 | 319 | -8.2 | -1.70 |
| 12 | `XLM-USD` | 1,506 | 251 | -6.9 | -1.55 | 0.1223 | 0.906 | 1.000 | 49.8% | -0.0039 | -0.91 | 254 | -6.7 | -1.48 |
| 13 | `OXT-USD` | 1,506 | 319 | -7.0 | -1.54 | 0.1231 | 0.906 | 1.000 | 45.8% | -0.0016 | -0.54 | 271 | -11.4 | -2.55 |
| 14 | `UNI-USD` | 1,506 | 376 | -7.3 | -1.54 | 0.1243 | 0.906 | 1.000 | 47.6% | -0.0062 | -1.62 | 348 | -5.8 | -1.23 |
| 15 | `BCH-USD` | 1,506 | 252 | -7.9 | -1.50 | 0.1326 | 0.906 | 1.000 | 48.0% | -0.0085 | -1.88 | 287 | -3.4 | -0.72 |
| 16 | `RBN-USD` | 894 | 214 | +10.2 | +1.50 | 0.1344 | 0.906 | 1.000 | 52.3% | +0.0010 | +0.22 | 138 | +9.3 | +1.13 |
| 17 | `SKL-USD` | 1,446 | 380 | -6.0 | -1.49 | 0.1363 | 0.906 | 1.000 | 48.4% | -0.0011 | -0.33 | 259 | -6.8 | -1.24 |
| 18 | `ETH-USD` | 1,506 | 202 | -8.1 | -1.45 | 0.1483 | 0.906 | 1.000 | 47.0% | -0.0118 | -1.98 | 324 | -6.7 | -1.50 |
| 19 | `BTC-USD` | 1,506 | 118 | -10.3 | -1.43 | 0.1523 | 0.906 | 1.000 | 48.3% | -0.0107 | -1.43 | 340 | -7.6 | -2.11 |
| 20 | `AAVE-USD` | 1,506 | 376 | -5.5 | -1.38 | 0.1685 | 0.906 | 1.000 | 48.4% | -0.0046 | -1.27 | 320 | -5.8 | -1.37 |
| 21 | `REN-USD` | 736 | 247 | +6.7 | +1.35 | 0.1774 | 0.906 | 1.000 | 55.1% | +0.0035 | +0.79 | 116 | +7.8 | +0.94 |
| 22 | `MANA-USD` | 1,423 | 283 | -6.0 | -1.31 | 0.1886 | 0.906 | 1.000 | 48.4% | -0.0008 | -0.31 | 253 | -2.3 | -0.51 |
| 23 | `QUICK-USD` | 591 | 128 | +12.5 | +1.31 | 0.1889 | 0.906 | 1.000 | 57.8% | +0.0032 | +0.67 | 53 | +13.9 | +0.90 |
| 24 | `FORTH-USD` | 1,418 | 296 | -6.6 | -1.26 | 0.2069 | 0.906 | 1.000 | 46.3% | -0.0011 | -0.38 | 241 | -4.5 | -0.79 |
| 25 | `ETC-USD` | 1,506 | 260 | -7.7 | -1.25 | 0.2095 | 0.906 | 1.000 | 49.2% | -0.0076 | -1.97 | 284 | -4.2 | -0.86 |
| 26 | `MKR-USD` | 1,283 | 285 | -7.4 | -1.24 | 0.2140 | 0.906 | 1.000 | 47.0% | -0.0050 | -1.03 | 270 | -10.1 | -1.72 |
| 27 | `ACH-USD` | 1,339 | 281 | -5.7 | -1.18 | 0.2393 | 0.906 | 1.000 | 47.0% | -0.0048 | -1.18 | 231 | -4.2 | -0.95 |
| 28 | `1INCH-USD` | 1,423 | 264 | -5.1 | -1.17 | 0.2400 | 0.906 | 1.000 | 47.7% | -0.0076 | -1.87 | 278 | -2.2 | -0.56 |
| 29 | `LRC-USD` | 1,426 | 340 | -5.1 | -1.16 | 0.2464 | 0.906 | 1.000 | 47.9% | -0.0043 | -1.35 | 248 | -3.5 | -0.75 |
| 30 | `DOT-USD` | 1,382 | 234 | -7.9 | -1.14 | 0.2545 | 0.906 | 1.000 | 49.1% | -0.0068 | -1.21 | 296 | -7.5 | -1.62 |
| 31 | `YFI-USD` | 1,506 | 240 | -6.0 | -1.12 | 0.2629 | 0.906 | 1.000 | 47.9% | -0.0036 | -0.81 | 261 | -5.8 | -1.27 |
| 32 | `BLZ-USD` | 1,254 | 292 | +5.5 | +1.10 | 0.2702 | 0.906 | 1.000 | 55.8% | +0.0019 | +0.62 | 186 | +2.8 | +0.45 |
| 33 | `SHIB-USD` | 1,317 | 203 | -7.2 | -1.09 | 0.2778 | 0.906 | 1.000 | 45.3% | -0.0064 | -1.44 | 224 | -13.2 | -2.36 |
| 34 | `TRU-USD` | 1,189 | 351 | +5.4 | +1.08 | 0.2782 | 0.906 | 1.000 | 51.9% | -0.0008 | -0.25 | 257 | -1.2 | -0.24 |
| 35 | `SUSHI-USD` | 1,446 | 341 | -4.7 | -1.08 | 0.2804 | 0.906 | 1.000 | 46.9% | -0.0070 | -1.85 | 300 | -2.8 | -0.60 |
| 36 | `GODS-USD` | 1,254 | 291 | +5.1 | +1.07 | 0.2833 | 0.906 | 1.000 | 52.2% | +0.0033 | +0.85 | 212 | +3.9 | +0.86 |
| 37 | `ASM-USD` | 1,296 | 282 | -5.7 | -1.04 | 0.2996 | 0.906 | 1.000 | 47.2% | -0.0047 | -1.44 | 210 | -7.1 | -1.09 |
| 38 | `AGLD-USD` | 1,317 | 351 | -4.7 | -1.03 | 0.3040 | 0.906 | 1.000 | 47.6% | +0.0003 | +0.09 | 249 | -4.7 | -0.93 |
| 39 | `BNT-USD` | 1,506 | 231 | -5.2 | -0.97 | 0.3307 | 0.906 | 1.000 | 46.3% | -0.0067 | -1.15 | 326 | -4.1 | -1.00 |
| 40 | `REQ-USD` | 1,339 | 197 | -8.0 | -0.97 | 0.3320 | 0.906 | 1.000 | 45.2% | -0.0033 | -1.80 | 197 | -1.0 | -0.15 |
| 41 | `FIL-USD` | 1,506 | 317 | -4.2 | -0.97 | 0.3340 | 0.906 | 1.000 | 48.3% | -0.0007 | -0.21 | 283 | -2.2 | -0.51 |
| 42 | `FX-USD` | 971 | 178 | -7.0 | -0.97 | 0.3343 | 0.906 | 1.000 | 49.4% | -0.0048 | -1.00 | 167 | -6.1 | -0.85 |
| 43 | `SPELL-USD` | 1,254 | 249 | +6.1 | +0.96 | 0.3364 | 0.906 | 1.000 | 52.2% | +0.0062 | +1.33 | 197 | +3.1 | +0.47 |
| 44 | `IMX-USD` | 1,254 | 335 | -5.1 | -0.94 | 0.3449 | 0.906 | 1.000 | 49.0% | -0.0043 | -0.90 | 261 | -3.6 | -0.77 |
| 45 | `SOL-USD` | 1,382 | 305 | -4.1 | -0.93 | 0.3509 | 0.906 | 1.000 | 48.9% | -0.0029 | -0.61 | 307 | -2.8 | -0.63 |
| 46 | `AVAX-USD` | 1,317 | 273 | -4.6 | -0.92 | 0.3581 | 0.906 | 1.000 | 46.9% | -0.0027 | -0.48 | 287 | -0.7 | -0.14 |
| 47 | `TRB-USD` | 1,402 | 386 | -4.3 | -0.90 | 0.3698 | 0.906 | 1.000 | 49.7% | -0.0029 | -0.94 | 252 | -3.2 | -0.58 |
| 48 | `ZRX-USD` | 1,506 | 363 | -4.1 | -0.88 | 0.3770 | 0.906 | 1.000 | 46.8% | -0.0027 | -0.85 | 263 | -9.5 | -2.26 |
| 49 | `AXS-USD` | 1,339 | 295 | -4.0 | -0.82 | 0.4113 | 0.906 | 1.000 | 47.1% | -0.0047 | -1.13 | 247 | -2.9 | -0.55 |
| 50 | `ATOM-USD` | 1,506 | 332 | -4.3 | -0.82 | 0.4115 | 0.906 | 1.000 | 49.1% | -0.0028 | -0.58 | 358 | -4.5 | -1.00 |
| 51 | `COTI-USD` | 1,339 | 332 | -3.8 | -0.82 | 0.4130 | 0.906 | 1.000 | 49.4% | -0.0039 | -1.21 | 245 | -5.1 | -1.21 |
| 52 | `RARI-USD` | 1,296 | 255 | -4.2 | -0.81 | 0.4164 | 0.906 | 1.000 | 50.2% | +0.0000 | +0.00 | 183 | -8.1 | -1.23 |
| 53 | `ARPA-USD` | 1,296 | 256 | -4.1 | -0.81 | 0.4187 | 0.906 | 1.000 | 46.9% | -0.0038 | -0.76 | 236 | -7.6 | -1.75 |
| 54 | `SUKU-USD` | 1,275 | 245 | -5.2 | -0.81 | 0.4208 | 0.906 | 1.000 | 46.5% | -0.0047 | -1.07 | 172 | -7.8 | -1.21 |
| 55 | `FET-USD` | 1,360 | 416 | -3.2 | -0.80 | 0.4221 | 0.906 | 1.000 | 48.8% | -0.0008 | -0.22 | 305 | -2.1 | -0.40 |
| 56 | `BADGER-USD` | 1,251 | 239 | +6.0 | +0.79 | 0.4313 | 0.909 | 1.000 | 49.8% | +0.0020 | +0.30 | 202 | -0.3 | -0.03 |
| 57 | `RAD-USD` | 1,319 | 251 | -3.8 | -0.72 | 0.4696 | 0.938 | 1.000 | 45.8% | +0.0004 | +0.12 | 183 | -4.5 | -0.78 |
| 58 | `XTZ-USD` | 1,506 | 295 | -3.5 | -0.72 | 0.4698 | 0.938 | 1.000 | 50.2% | -0.0042 | -1.02 | 312 | -5.8 | -1.35 |
| 59 | `LINK-USD` | 1,506 | 329 | -3.0 | -0.72 | 0.4708 | 0.938 | 1.000 | 49.5% | -0.0077 | -1.75 | 328 | -7.8 | -1.82 |
| 60 | `RLC-USD` | 1,402 | 347 | -2.9 | -0.71 | 0.4769 | 0.938 | 1.000 | 48.7% | -0.0042 | -1.71 | 260 | -1.5 | -0.35 |
| 61 | `TRAC-USD` | 1,275 | 356 | -2.8 | -0.70 | 0.4868 | 0.942 | 1.000 | 48.3% | +0.0025 | +0.76 | 260 | -3.1 | -0.77 |
| 62 | `DASH-USD` | 1,506 | 314 | -2.6 | -0.66 | 0.5084 | 0.965 | 1.000 | 47.1% | -0.0066 | -2.05 | 268 | -4.4 | -0.98 |
| 63 | `EOS-USD` | 1,262 | 220 | -3.7 | -0.64 | 0.5230 | 0.965 | 1.000 | 50.5% | -0.0040 | -0.85 | 250 | -1.3 | -0.26 |
| 64 | `STORJ-USD` | 1,401 | 372 | -2.4 | -0.63 | 0.5271 | 0.965 | 1.000 | 48.4% | +0.0011 | +0.41 | 280 | +0.0 | -0.01 |
| 65 | `WCFG-USD` | 1,043 | 309 | +3.1 | +0.60 | 0.5455 | 0.965 | 1.000 | 52.4% | +0.0010 | +0.22 | 264 | +1.9 | +0.34 |
| 66 | `POLY-USD` | 611 | 152 | +5.3 | +0.59 | 0.5576 | 0.965 | 1.000 | 55.3% | +0.0013 | +0.24 | 109 | -4.1 | -0.36 |
| 67 | `ALCX-USD` | 1,275 | 275 | -3.4 | -0.58 | 0.5626 | 0.965 | 1.000 | 44.7% | -0.0011 | -0.22 | 269 | +0.3 | +0.04 |
| 68 | `JASMY-USD` | 1,296 | 351 | +2.8 | +0.55 | 0.5825 | 0.965 | 1.000 | 51.0% | +0.0004 | +0.15 | 220 | -2.5 | -0.47 |
| 69 | `REP-USD` | 584 | 143 | -4.0 | -0.53 | 0.5946 | 0.965 | 1.000 | 51.7% | +0.0015 | +0.32 | 82 | +1.6 | +0.14 |
| 70 | `BTRST-USD` | 1,317 | 218 | -4.3 | -0.53 | 0.5985 | 0.965 | 1.000 | 50.5% | -0.0002 | -0.04 | 200 | -2.1 | -0.32 |
| 71 | `PLA-USD` | 637 | 160 | +3.7 | +0.51 | 0.6124 | 0.965 | 1.000 | 51.9% | +0.0068 | +1.24 | 91 | +1.1 | +0.12 |
| 72 | `QNT-USD` | 1,382 | 245 | -2.8 | -0.47 | 0.6373 | 0.965 | 1.000 | 46.1% | -0.0016 | -0.59 | 240 | -4.5 | -0.80 |
| 73 | `ZEN-USD` | 1,317 | 306 | -2.3 | -0.45 | 0.6497 | 0.965 | 1.000 | 46.7% | -0.0040 | -0.94 | 267 | -0.5 | -0.09 |
| 74 | `XYO-USD` | 1,317 | 236 | +2.6 | +0.43 | 0.6654 | 0.965 | 1.000 | 50.8% | +0.0032 | +1.02 | 143 | +2.4 | +0.36 |
| 75 | `CRO-USD` | 1,275 | 191 | +2.4 | +0.43 | 0.6692 | 0.965 | 1.000 | 50.3% | -0.0040 | -0.85 | 223 | -1.9 | -0.43 |
| 76 | `IDEX-USD` | 1,174 | 265 | -1.9 | -0.42 | 0.6711 | 0.965 | 1.000 | 49.8% | -0.0007 | -0.26 | 186 | +1.0 | +0.23 |
| 77 | `UMA-USD` | 1,506 | 320 | +1.8 | +0.42 | 0.6763 | 0.965 | 1.000 | 49.7% | -0.0006 | -0.16 | 228 | +0.4 | +0.08 |
| 78 | `LCX-USD` | 1,275 | 335 | -2.0 | -0.41 | 0.6804 | 0.965 | 1.000 | 51.3% | +0.0004 | +0.11 | 231 | +1.3 | +0.29 |
| 79 | `AUCTION-USD` | 1,296 | 302 | +2.0 | +0.41 | 0.6805 | 0.965 | 1.000 | 49.7% | +0.0016 | +0.47 | 196 | -2.7 | -0.47 |
| 80 | `DESO-USD` | 739 | 167 | -3.4 | -0.38 | 0.7034 | 0.965 | 1.000 | 52.1% | +0.0102 | +1.77 | 117 | -9.0 | -1.05 |
| 81 | `MATIC-USD` | 1,162 | 274 | -2.0 | -0.36 | 0.7193 | 0.965 | 1.000 | 52.9% | -0.0029 | -0.59 | 241 | -0.3 | -0.06 |
| 82 | `LPT-USD` | 1,382 | 356 | -1.6 | -0.34 | 0.7319 | 0.965 | 1.000 | 48.9% | -0.0025 | -0.97 | 237 | -6.6 | -1.38 |
| 83 | `MLN-USD` | 1,382 | 230 | +1.5 | +0.34 | 0.7367 | 0.965 | 1.000 | 47.0% | +0.0040 | +1.58 | 184 | -0.1 | -0.02 |
| 84 | `DDX-USD` | 507 | 94 | -2.7 | -0.33 | 0.7435 | 0.965 | 1.000 | 50.0% | -0.0021 | -0.32 | 60 | +5.6 | +0.56 |
| 85 | `CGLD-USD` | 1,506 | 366 | -1.3 | -0.32 | 0.7486 | 0.965 | 1.000 | 51.6% | +0.0000 | +0.01 | 313 | -0.5 | -0.11 |
| 86 | `KNC-USD` | 1,506 | 341 | -1.6 | -0.32 | 0.7499 | 0.965 | 1.000 | 50.4% | -0.0030 | -0.76 | 291 | -1.5 | -0.31 |
| 87 | `CLV-USD` | 1,116 | 234 | -1.7 | -0.31 | 0.7582 | 0.965 | 1.000 | 51.3% | -0.0075 | -1.31 | 196 | +0.8 | +0.12 |
| 88 | `AMP-USD` | 1,382 | 213 | -1.9 | -0.29 | 0.7712 | 0.965 | 1.000 | 51.6% | +0.0002 | +0.05 | 196 | -0.2 | -0.04 |
| 89 | `FOX-USD` | 1,254 | 265 | +1.6 | +0.29 | 0.7717 | 0.965 | 1.000 | 49.4% | -0.0008 | -0.22 | 202 | +0.0 | +0.00 |
| 90 | `ORN-USD` | 952 | 245 | -1.7 | -0.29 | 0.7743 | 0.965 | 1.000 | 48.6% | -0.0013 | -0.30 | 211 | -6.9 | -1.10 |
| 91 | `ENS-USD` | 1,275 | 299 | -1.4 | -0.28 | 0.7759 | 0.965 | 1.000 | 48.5% | -0.0029 | -0.74 | 262 | -1.8 | -0.42 |
| 92 | `CVC-USD` | 1,275 | 272 | -1.9 | -0.28 | 0.7802 | 0.965 | 1.000 | 47.8% | -0.0027 | -0.67 | 236 | +0.7 | +0.11 |
| 93 | `BICO-USD` | 1,256 | 310 | +1.3 | +0.27 | 0.7901 | 0.965 | 1.000 | 49.7% | +0.0023 | +0.65 | 246 | -0.9 | -0.19 |
| 94 | `BAT-USD` | 1,423 | 301 | -1.2 | -0.26 | 0.7980 | 0.965 | 1.000 | 49.5% | -0.0012 | -0.28 | 298 | +0.5 | +0.10 |
| 95 | `OMG-USD` | 584 | 192 | -1.7 | -0.25 | 0.8028 | 0.965 | 1.000 | 49.0% | -0.0021 | -0.42 | 101 | -3.4 | -0.42 |
| 96 | `API3-USD` | 1,254 | 303 | +1.3 | +0.24 | 0.8103 | 0.965 | 1.000 | 49.5% | +0.0012 | +0.28 | 217 | +8.6 | +1.37 |
| 97 | `NKN-USD` | 1,423 | 366 | +1.3 | +0.24 | 0.8134 | 0.965 | 1.000 | 48.9% | -0.0018 | -0.58 | 250 | +3.6 | +0.63 |
| 98 | `ANKR-USD` | 1,446 | 302 | -1.5 | -0.23 | 0.8181 | 0.965 | 1.000 | 48.3% | -0.0040 | -0.84 | 308 | -0.9 | -0.15 |
| 99 | `ICP-USD` | 1,402 | 320 | -0.9 | -0.22 | 0.8226 | 0.965 | 1.000 | 47.5% | -0.0011 | -0.35 | 255 | -1.0 | -0.22 |
| 100 | `IOTX-USD` | 1,291 | 264 | -1.0 | -0.19 | 0.8507 | 0.965 | 1.000 | 50.0% | +0.0006 | +0.14 | 248 | +1.3 | +0.30 |
| 101 | `ALGO-USD` | 1,506 | 351 | +0.8 | +0.19 | 0.8520 | 0.965 | 1.000 | 49.9% | -0.0014 | -0.34 | 340 | -0.1 | -0.03 |
| 102 | `ZEC-USD` | 1,506 | 383 | -0.7 | -0.17 | 0.8643 | 0.965 | 1.000 | 51.7% | -0.0028 | -0.70 | 332 | -3.8 | -0.76 |
| 103 | `COVAL-USD` | 660 | 157 | +1.1 | +0.17 | 0.8649 | 0.965 | 1.000 | 51.6% | -0.0014 | -0.42 | 91 | -9.0 | -1.39 |
| 104 | `BAND-USD` | 1,506 | 382 | -0.7 | -0.17 | 0.8667 | 0.965 | 1.000 | 49.7% | -0.0004 | -0.10 | 306 | -2.8 | -0.65 |
| 105 | `SNX-USD` | 1,506 | 424 | -0.7 | -0.17 | 0.8671 | 0.965 | 1.000 | 49.5% | +0.0001 | +0.02 | 300 | -4.3 | -0.95 |
| 106 | `GRT-USD` | 1,506 | 396 | +0.7 | +0.17 | 0.8674 | 0.965 | 1.000 | 51.8% | +0.0007 | +0.38 | 277 | +1.5 | +0.32 |
| 107 | `MASK-USD` | 1,360 | 330 | -0.9 | -0.16 | 0.8753 | 0.965 | 1.000 | 45.5% | -0.0010 | -0.18 | 288 | +1.5 | +0.25 |
| 108 | `OGN-USD` | 1,423 | 343 | +0.5 | +0.12 | 0.9076 | 0.985 | 1.000 | 50.7% | -0.0023 | -0.81 | 239 | +0.3 | +0.05 |
| 109 | `DNT-USD` | 1,275 | 248 | -0.6 | -0.11 | 0.9124 | 0.985 | 1.000 | 52.8% | +0.0030 | +1.14 | 178 | +3.3 | +0.40 |
| 110 | `CTSI-USD` | 1,402 | 358 | -0.4 | -0.10 | 0.9184 | 0.985 | 1.000 | 49.4% | -0.0046 | -1.09 | 236 | -4.6 | -0.99 |
| 111 | `CRV-USD` | 1,446 | 391 | +0.3 | +0.07 | 0.9422 | 0.986 | 1.000 | 51.9% | +0.0008 | +0.22 | 301 | -3.3 | -0.75 |
| 112 | `ADA-USD` | 1,446 | 256 | +0.3 | +0.06 | 0.9522 | 0.986 | 1.000 | 53.9% | -0.0054 | -1.02 | 308 | +1.8 | +0.42 |
| 113 | `BAL-USD` | 1,491 | 307 | +0.4 | +0.06 | 0.9527 | 0.986 | 1.000 | 47.2% | -0.0019 | -0.34 | 284 | +6.0 | +0.88 |
| 114 | `COMP-USD` | 1,506 | 342 | +0.2 | +0.05 | 0.9613 | 0.986 | 1.000 | 50.0% | -0.0013 | -0.36 | 302 | -1.9 | -0.46 |
| 115 | `POWR-USD` | 1,275 | 259 | +0.2 | +0.03 | 0.9762 | 0.986 | 1.000 | 50.6% | +0.0000 | -0.01 | 241 | +1.7 | +0.28 |
| 116 | `PERP-USD` | 1,296 | 333 | +0.1 | +0.03 | 0.9773 | 0.986 | 1.000 | 47.4% | +0.0015 | +0.42 | 232 | -3.4 | -0.56 |
| 117 | `NMR-USD` | 1,506 | 313 | -0.1 | -0.03 | 0.9773 | 0.986 | 1.000 | 48.9% | -0.0015 | -0.52 | 240 | -6.2 | -1.19 |
| 118 | `ENJ-USD` | 806 | 216 | +0.1 | +0.01 | 0.9914 | 0.991 | 1.000 | 53.7% | -0.0017 | -0.29 | 157 | -4.7 | -0.82 |
