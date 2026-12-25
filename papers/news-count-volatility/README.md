# Does News Volume Predict a Stock's Next-Day Volatility and Trading Volume? An Out-of-Sample Test with GDELT

Antweiler and Frank (2004) found that the number of message-board posts about a stock predicted its volatility and its trading volume, but only in sample. We ask whether the number of news articles that name a company does the same, out of sample, on large US stocks, and whether the timing of the news window decides the answer. We count the articles in GDELT's Global Knowledge Graph that name each of 119 large US companies, from 2023 to 2026, and divide each count by the company's own trailing mean. We add this abnormal count to a heterogeneous autoregressive (HAR) forecast of the next day's range-based variance and of its log volume. Each model is refit every 21 trading days on earlier days only, and scored out of sample from January 2024 to December 2026. When the count window ends at the close of day $t$ (722 trading days, four pre-registered trials), the count lowered the mean QLIKE loss of the variance forecast by 0.11%. It lowered variance squared error by 0.14% and volume squared error by 0.07%. Its coefficient was positive at all 35 refits, but no close-to-close forward trial passes Holm's correction at 5% (smallest one-sided $p = 0.020$). The reverse link is much stronger: past variance and abnormal volume lowered the loss of a forecast of the next day's close-to-close count by 0.99% ($p < 10^{-6}$). We then test an overnight window from the close of day $t$ at 16:00 to the open of day $t+1$ at 09:30 New York time (723 trading days, three new pre-registered trials). All three overnight forward trials pass Holm's correction at 5%. The overnight count lowered the variance forecast's QLIKE loss by 1.21% ($p = 1.8 \times 10^{-9}$), its squared error by 0.78% ($p = 0.0017$), and the volume forecast's squared error by 1.01% ($p = 1.8 \times 10^{-7}$). Gains appear in every calendar year and every coverage tercile. News that arrives during the trading day is mostly absorbed into that day's range and volume. Fresh overnight news known before the open predicts the coming session's volatility and trading volume.

**Status:** Published 2026-12-08. Changes since are in the addenda at the end.

## Introduction

Investors read the news, and news days are busy days. A firm in the headlines trades more, and its price moves more, on the same day. The question for a forecaster is whether news says anything about the next session that prior prices and volume do not already say. Volatility is persistent, so a day with a large range is likely to be followed by another. A news count measured at the close may only repeat that persistence. News arriving between the close and the next open, such as after-hours earnings releases, is known before trading starts and cannot yet appear in the prior session's range or volume.

Antweiler and Frank (2004) found a link between message counts and trading activity on message boards ([review](../../docs/literature/message-board-talk.md)). Over the year 2000, the number of posts about 45 US stocks predicted volatility and, at a daily frequency, volume. Their evidence is in-sample Granger tests on one year, the year that the internet bubble burst, with no forecast scored out of sample. The boards that they read no longer exist. Da et al. (2011) used Google search volume as a direct measure of retail investor attention, and found that it predicted higher returns over the next two weeks ([review](../../docs/literature/in-search-of-attention.md)). The later reversal that they report is not significant over their full sample. Tetlock (2007) found that a newspaper column's pessimism predicted the market's return, and that unusually high or low pessimism predicted high market volume ([review](../../docs/literature/tetlock-media-sentiment.md)). These studies leave open whether a public, free count of news articles improves a standard volatility forecast out of sample, and how sharply that improvement depends on whether the window stops at the close or runs to the open.

This paper tests both windows on GDELT's news counts. Its contributions are these:

- a close-to-close news count per company per trading day (16:00 to 16:00 New York time) and an overnight news count (16:00 to 09:30 New York time), with GDELT's missing batches treated as missing rather than as days with no news.
- two pre-registered families written to a trial ledger before any count was read against a price: four close-to-close trials (three forward with Holm's correction and one reverse) and three overnight forward trials with Holm's correction.
- an out-of-sample walk-forward evaluation against a HAR baseline, scored on one cross-sectional mean loss per day so that 119 correlated stocks do not count as 119 independent tests.
- a direct contrast between close-to-close news, overnight news, and the reverse link from trading to future news coverage.

The question is part of the project's research question 8, which series help to predict which ([`docs/research-questions.md`](../../docs/research-questions.md)).

## Related work

Antweiler and Frank (2004) are the source of the hypothesis. They classified 1.6 million posts on Yahoo! Finance and Raging Bull as buy, hold or sell, and ran pooled panel Granger tests at 15 minutes and at one day. The numbers here come from the 2001 working paper, which the project's review read, and the journal text may differ. In their Yahoo! Finance daily tests, the $\chi^2$ statistic for messages predicting volume was 268, against 14.9 for volume predicting messages. For volatility the two were 26.5 and 3.89. In the working paper's daily tests, the content of the posts predicted no return. The review of the paper notes that its $\chi^2$ tests assume independent errors across firms and time, so the significance is overstated, and that no forecast is scored. Kolari and Pynnönen (2010, [review](../../docs/literature/event-study-cross-correlation.md)) show that even small cross-sectional correlation across firms on a common date makes unadjusted tests reject far too often. This paper keeps the count and drops the content. It scores a forecast out of sample, collapses each day's 119 stocks into one cross-sectional observation, and tests whether fresh overnight news behaves more like their 15-minute link than close-to-close news does.

The baseline builds on the HAR model of Corsi (2009, [review](../../docs/literature/corsi-har-rv.md)). Corsi's published model regresses the next day's realised volatility (standard deviation) on the day's value, the five-day mean, and the 22-day mean, and mentions variance and logarithmic forms only as extensions (p. 179 and Footnote 9) without estimating either. Here we use that log-variance extension on a daily range proxy rather than Corsi's standard-deviation level form on tick-by-tick realised volatility. The model is simple, reproduces the slow decay of volatility's autocorrelation, and serves as a standard benchmark for one-day volatility forecasts. The variance losses follow Patton (2011, [review](../../docs/literature/patton-volatility-forecast-comparison.md)), who proves that squared error and QLIKE rank two variance forecasts correctly under any conditionally unbiased noisy proxy, while other common losses can rank them wrongly. The variance proxy is the range estimator of Parkinson (1980), because the project has no intraday prices before 2024. Patton (2011) notes that Parkinson's $4 \ln 2$ scaling is conditionally unbiased only under a zero-mean, constant-volatility, no-jump Brownian motion (p. 250).

The test of two forecasts is that of Diebold and Mariano (1995, [review](../../docs/literature/diebold-mariano-predictive-accuracy.md)), using the long-run variance estimator of Newey and West (1987, [review](../../docs/literature/newey-west-hac.md)). Diebold and Mariano (1995) propose a rectangular lag window and note Bartlett (Newey–West) weights as an alternative that enforces non-negativity. Our sample sizes ($T = 700$ to $723$ days) lie far above their small-sample oversizing regime ($T \le 64$). When one model nests the other, Clark and West (2007, [review](../../docs/literature/clark-west-nested-models.md)) show that the larger model's expected squared error is larger under the null because it estimates a zero coefficient. Across their 48 one-step simulations at a nominal 5% level, the unadjusted test had a median empirical size of 0.003 (0.001 to 0.004 in recursive cells at comparable evaluation-to-initial ratios), versus a median of 0.041 for `MSPE-adjusted`. Their adjustment applies strictly to squared error (Footnote 2, p. 293) and not to QLIKE. We therefore keep unadjusted Diebold–Mariano tests for all registered Holm decisions and report `MSPE-adjusted` beside them as a diagnostic on the overnight squared-error trials. Holm (1979) gives the step-down correction within each family of three forward trials.

Da et al. (2011) come closest to this paper's forward test. In a weekly vector autoregression, search volume predicted the next week's turnover and absolute abnormal return (their Table III). Their search measure was nearly uncorrelated with a count of news stories, at 0.050 (their Table II), so attention and news coverage are different measures. Tetlock's (2007) volume result is for the whole market. His Table III also shows that past Dow returns predicted the next day's pessimism: the column summarised the market of the day before. That is the reverse link that this paper tests for each stock. Mandal (2026) ran a walk-forward test of news sentiment against returns on two stocks, with Diebold–Mariano tests, and found no gain ([review](../../docs/literature/news-sentiment-walk-forward.md)). His sessions, like our close-to-close windows, end at 16:00 New York time. The project's own registered tests of news are return tests. Fourteen tests of news emotions wait in issue #1986, and a weekly strategy on abnormal Wikipedia views, `sp100-attention`, was rejected by the project's evaluation protocol. This paper is the project's first test of news against volatility and volume.

## Method

**Terms.** A *trading day* is a session of the New York Stock Exchange. *In-sample* data is data that a model was fitted on, and *out-of-sample* data is data that it forecasts after the fit. A *walk-forward* test fits a model on the days before a block, forecasts the block, then moves on and fits again. *Look-ahead bias* is the use of data that was not public at the time of the forecast. *Survivorship bias* is a sample that keeps only the firms that still exist. A *trial* is one registered test of a fixed design. The *multiple-testing correction* is Holm's step-down procedure, defined below.

**News counts.** GDELT's Global Knowledge Graph publishes a batch of coded news articles every 15 minutes. The project's GDELT dataset records, for each company and batch, the number of articles that name the company as an organisation. An article names a company when one of its organisations, cleaned of punctuation and legal suffixes, equals the company's cleaned name or one of its aliases. The dataset also records each batch that GDELT served. GDELT returned no file for some batches, for example most of 16 days in June 2025. The data runs from 1 January 2023.

We define two news windows in New York time. A day's *close-to-close news window* runs from 16:00 on the trading day before to 16:00 on day $t$ itself, so nights and weekends fall in the next trading day. The *overnight news window* before day $t+1$ runs from 16:00 on day $t$ to 09:30 on day $t+1$, so after-hours releases, overnight reports, and weekends fall in the window known just before day $t+1$ opens. A batch enters a window $(s, e]$ when its timestamp satisfies $s < \tau \le e$. Let $n_{i,t}$ be the articles that name company $i$ in a window and $b_t$ the batches in that window that GDELT served. Both windows use the same daily-rate scale:

$$
c_{i,t} = 96 \, \frac{n_{i,t}}{b_t},
$$

the articles per 96 served batches (24 hours of batches). This scale puts a weekend window and a 17.5-hour weekday overnight window on the same rate scale as one full day, and treats a missing batch as missing rather than as a batch with no news. A window with fewer than 90% of its expected 15-minute batches served has no count. Every close-to-close count for day $t$ is known by 16:00 on day $t$, and every overnight count for day $t+1$ is known by 09:30 on day $t+1$, before day $t+1$ trades.

**The abnormal count.** For either window definition, let $m_{i,t}$ be the mean of $c_{i,s}$ over the previous 60 trading days $s$ that have a count, with at least 40 of them. The abnormal count is

$$
a_{i,t} = \ln(1 + c_{i,t}) - \ln(1 + m_{i,t}).
$$

This is the ratio to a firm's own trailing mean that `sp100-attention` uses for Wikipedia views, in logs, with the 60-day window of the project's emotion definitions. A company with a trailing mean below one article per 96 served batches has too few articles for a ratio to mean anything. So a company-day enters a test only when $m_{i,t} \ge 1$, read point-in-time and never over the whole sample. Keeping the 96-batch rate scale ensures that the overnight test uses the exact same floor ($m \ge 1$) and shrinkage scale as the close-to-close test.

**Volatility and volume.** The variance of day $t$ is Parkinson's range estimator,

$$
\sigma^2_{i,t} = \frac{(\ln H_{i,t} - \ln L_{i,t})^2}{4 \ln 2},
$$

where $H_{i,t}$ and $L_{i,t}$ are the day's high and low. The volume $v_{i,t}$ is the log of the day's share volume. Both come from Yahoo Finance's daily bars. A day with no range ($H_{i,t} \le L_{i,t}$) or no volume has no value.

**The models.** For a series $x_{i,t}$, the HAR features at day $t$ are the day's value, the mean over days $t-4$ to $t$, and the mean over days $t-21$ to $t$. A company-day has features only when all 22 days have a value. Let $\ell_{i,t} = \ln \sigma^2_{i,t}$, let $W_{i,t}$ be the mean of $\ell$ over days $t-4$ to $t$, and let $Q_{i,t}$ be its mean over days $t-21$ to $t$. The volatility baseline is

$$
\ell_{i,t+1} = \beta_0 + \beta_d \ell_{i,t} + \beta_w W_{i,t} + \beta_m Q_{i,t} + \varepsilon_{i,t+1},
$$

and the volume baseline has the same form in $v_{i,t}$. In the close-to-close experiment, each augmented model adds $\gamma \, a_{i,t}$, known at 16:00 on day $t$. In the overnight experiment, each augmented model adds $\gamma \, a^{\text{on}}_{i,t+1}$, the abnormal overnight count over $(16\text{:}00\text{ on }t,\, 09\text{:}30\text{ on }t+1]$, known before day $t+1$ opens. The coefficients are common to all companies and fitted by ordinary least squares. The variance forecast is $\exp(\hat y + s^2/2)$, where $\hat y$ is the fitted log variance and $s^2$ is the variance of the fit's residuals, which is unbiased under log-normal errors. In each experiment, the baseline and the augmented model use the same company-days, those where the added count exists.

**The reverse model.** The reverse test forecasts the close-to-close abnormal count $a_{i,t+1}$ from its own HAR features, against the same model plus $\ln \sigma^2_{i,t}$ and the abnormal volume. The abnormal volume is $v_{i,t}$ less its mean over the previous 60 trading days. A count that only follows trading would show up here and not in the forward tests.

**The walk-forward.** The first target day is 2 January 2024. Each model is refit every 21 trading days on all company-days whose target falls strictly before the block, an expanding window, and it forecasts the block's days. No forecast reads its own target day or a later one. In the overnight experiment, the latest training target in any block closes at 16:00 on the day before the block's first forecast is made at 09:30, so there is no look-ahead bias. The first close-to-close volatility fit reads 23,626 company-days of 2023. The first overnight volatility fit reads 23,699.

**The losses.** The variance forecast $F$ of a realised variance $\sigma^2$ is scored by Patton's (2011) normalised QLIKE loss,

$$
L(\sigma^2, F) = \frac{\sigma^2}{F} - \ln \frac{\sigma^2}{F} - 1,
$$

and by the squared error $(\sigma^2 - F)^2$. The volume forecast and the reverse forecast are scored by their squared errors. Because Parkinson's estimator requires $H > L > 0$, every scored variance is strictly positive, avoiding the zero-proxy divergence of normalised QLIKE. The *gain* of a model is one less its mean daily loss over the baseline's, in percent.

**The tests.** The losses of 119 companies on one day are correlated because the market moves them together. So each test reads one observation per day: $d_t$, the mean over companies of the augmented model's loss less the baseline's. The Diebold–Mariano statistic is the mean of $d_t$ over its Newey–West standard error using the project's plug-in lag rule $\lfloor 4 (T/100)^{2/9} \rfloor$, which equals 6 here. The one-sided alternative is that the augmented model's loss is lower. Within each family of three forward trials (close-to-close, then overnight), Holm's correction orders the three one-sided p-values from smallest to largest and rejects the $k$-th smallest while it is at most $0.05/(4-k)$, stopping at the first failure. The reverse trial is read alone at 5%. For the two overnight squared-error trials, we also compute Clark and West's (2007) `MSPE-adjusted` series,

$$
\hat f_{i,t+1} = (y_{i,t+1} - \hat y_{1,i,t+1})^2 - \left[(y_{i,t+1} - \hat y_{2,i,t+1})^2 - (\hat y_{1,i,t+1} - \hat y_{2,i,t+1})^2\right],
$$

averaged across companies on each day and divided by its Newey–West standard error at lag 6. Clark and West (2007) derive this adjustment for single-series linear regressions, whereas our volatility MSE model pools stocks, refits every 21 days, and exponentiates log-variance fits through $\exp(\hat y + s^2/2)$. Because $(\hat y_1 - \hat y_2)^2 \ge 0$ still biases every company-day's raw squared-error difference downward, we report `MSPE-adjusted` as a secondary diagnostic beside the registered unadjusted Diebold–Mariano test.

**Fixed in advance.** Both experiments were fixed before any count was read against a price or a volume. The close-to-close design and its four trials were posted on issue #1987 (`scripts/gdelt_volume_model.py` and `scripts/gdelt_volume_study.py`) and written to the trial ledger under `gdelt-count-forecast`. Its first run wrote trials 1 to 4 and stopped on a wrong data path before reading any series. The second run wrote trials 5 to 8 and produced the reported numbers. A third run after fixing feature-name labels in the fit records wrote trials 9 to 12 with identical numbers. The overnight design and its three trials were posted on issue #2076 (`scripts/gdelt_overnight_study.py`) and written to the ledger as trials 1 to 3 of `gdelt-overnight-forecast` on a single run before any overnight test ran. No trial was changed or added after a result was seen. Exploratory splits by calendar year and by each day's tercile of the trailing count were fixed in advance and carry no formal test.

**Sample.** The universe is the 140 tickers of the project's `sp100-attention` strategy: today's members of the S&P 100 and 39 former members still trading. It is survivor-biased because delisted members are absent. When the runs were copied on 5 December 2026, GDELT had no series for GOOG, LOW, MMM and T (GOOG shares Alphabet's news with GOOGL, and the others' names had characters dropped by the matcher until issue #2007 fixed it). JNJ, MCD, PG and CPB had series only from the forward tick of December 2026 because issue #2007's 2023 to 2026 back-fill landed later, on 8 December 2026. The close-to-close run was copied on 5 December 2026 and covers 985 trading days from 30 December 2022 to 3 December 2026. In that run, 135 companies had a GDELT file and 119 passed the floor of one article per 96 batches. That gave 82,673 company-days on 722 test days, and 79,663 across 118 companies on 700 days for the reverse test (which needs 22 consecutive days of counts). The overnight run was copied on 5 December 2026 (6 December UTC) and covers 986 trading days to 4 December 2026. In that run, 136 companies had a GDELT file (CPB gained one forward-tick bar) and 119 companies again passed the floor, giving 82,393 company-days on 723 test days. Under the 90% rule, the same 15 windows are missing in both runs: 10 in June 2025, two in March 2023, two in July 2025, and the first window (3 January 2023), which starts before GDELT's back-fill.

**Figures.** Figure 2 moves. It adds one calendar year at a time because its argument is whether the overnight, close-to-close, and reverse gains hold as the out-of-sample test progresses.

## Does the close-to-close news count predict volatility and volume?

Measured at the close of day $t$, the news count improves next-day forecasts by about a tenth of a percent, and no forward trial passes Holm's correction (Table 1). The QLIKE loss of the variance forecast falls from 0.3536 to 0.3532, a gain of 0.11%, with a one-sided p-value of 0.027. The squared error of the variance forecast falls by 0.14% ($p = 0.020$), and that of the volume forecast by 0.07% ($p = 0.037$). Holm's first step requires $p \le 0.0167$, and the smallest forward p-value is 0.020, so the procedure stops there and rejects nothing. Each of the three p-values is below 0.05 alone, and each gain has the hypothesis's sign. The close-to-close data therefore suggest a tiny residual effect, but they do not clear the registered threshold.

**Table 1.** The four close-to-close trials (#1987), out of sample from 2 January 2024 to 3 December 2026. The gain is one less the augmented model's mean daily loss over the baseline's, in percent, with its 95% interval. The p-value is one-sided, for a lower loss.

| Trial | Company-days | Days | Baseline loss | Gain | 95% interval | $z$ | $p$ | Holm at 5% |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Close count to volatility, QLIKE (primary) | 82,673 | 722 | 0.3536 | 0.11% | −0.002% to 0.217% | −1.93 | 0.027 | no |
| Close count to volatility, squared error | 82,673 | 722 | $3.27 \times 10^{-7}$ | 0.14% | 0.007% to 0.281% | −2.06 | 0.020 | no |
| Close count to volume, squared error | 82,673 | 722 | 0.1052 | 0.07% | −0.007% to 0.144% | −1.79 | 0.037 | no |
| Trading to close count, squared error (reverse) | 79,663 | 700 | 0.3509 | 0.99% | 0.587% to 1.395% | −4.81 | $7.6 \times 10^{-7}$ | (alone) yes |

![Figure 1](media/trials.svg)

**Figure 1.** The out-of-sample gain of all seven trials, in percent of each baseline's mean daily loss, with 95% intervals. Blue marks the three close-to-close forward trials, green the three overnight forward trials, and orange the reverse trial from trading to the next day's close-to-close count.

The close-to-close gain is small beside the baseline's own accuracy. The augmented variance model beat the baseline on 424 of the 722 days under QLIKE, and the volume model beat it on 350. At the last refit of the close-to-close volatility model, a rise of one in the abnormal count (about 2.7 times the usual daily rate) raises forecast variance by about 4%. In that same fit, the HAR weights on the day, week, and month are 0.18, 0.27, and 0.46. A large daytime news day is already a large-range day, and the HAR terms carry most of that range forward.

## Does the overnight news count predict the day's volatility and volume?

Moving the news window to the overnight hours between the close at 16:00 and the open at 09:30 changes the result sharply: all three pre-registered forward trials pass Holm's correction at 5% by wide margins (Table 2 and Figure 1). The primary variance forecast's QLIKE loss falls from 0.3535 to 0.3492, a gain of 1.21% (95% interval 0.81% to 1.61%, $z = -5.90$, one-sided $p = 1.8 \times 10^{-9}$). That QLIKE gain is more than eleven times the close-to-close gain. The squared error of the variance forecast falls by 0.78% ($z = -2.92$, $p = 0.0017$), more than five times the close-to-close gain. The squared error of the log-volume forecast falls by 1.01% ($z = -5.09$, $p = 1.8 \times 10^{-7}$), nearly fifteen times the close-to-close gain. Even the largest of the three overnight p-values (0.0017) lies well below Holm's strictest first-step cutoff of 0.0167.

**Table 2.** The three overnight trials (#2076), out of sample from 2 January 2024 to 4 December 2026. The gain is one less the augmented model's mean daily loss over the baseline's, in percent, with its 95% interval. The registered test is the one-sided Diebold–Mariano (DM) test. Clark and West's (2007) `MSPE-adjusted` $t$-statistic and one-sided $p$-value appear beside it for the two squared-error trials.

| Trial | Company-days | Days | Baseline loss | Gain | 95% interval | DM $z$ | DM $p$ | Holm at 5% | CW $t$ ($p$) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Overnight count to volatility, QLIKE (primary) | 82,393 | 723 | 0.3535 | 1.21% | 0.805% to 1.607% | −5.90 | $1.8 \times 10^{-9}$ | yes | — |
| Overnight count to volatility, squared error | 82,393 | 723 | $3.27 \times 10^{-7}$ | 0.78% | 0.257% to 1.306% | −2.92 | 0.0017 | yes | 3.58 ($1.7 \times 10^{-4}$) |
| Overnight count to volume, squared error | 82,393 | 723 | 0.1056 | 1.01% | 0.623% to 1.404% | −5.09 | $1.8 \times 10^{-7}$ | yes | 10.87 ($7.9 \times 10^{-28}$) |

The overnight improvement is broad across trading days and economically larger than the close-to-close effect. The augmented overnight model beat the HAR baseline on 488 of the 723 test days (67.5%) under QLIKE, on 427 days under variance squared error, and on 424 days under volume squared error. At the last refit, the coefficient of the overnight abnormal count is 0.0883 in the log-variance model and 0.0495 in the log-volume model. A one-unit rise in the abnormal overnight count, roughly 2.7 times a firm's usual overnight rate, therefore raises forecast variance by about 9.2% and forecast trading volume by about 5.1%. Clark and West's (2007) `MSPE-adjusted` diagnostic confirms the nested-model conservatism noted in Related work. Removing the finite-sample estimation-noise penalty lifts the volatility MSE statistic from $|z| = 2.92$ to $t = 3.58$ ($p = 1.7 \times 10^{-4}$), and lifts the volume MSE statistic from $|z| = 5.09$ to $t = 10.87$ ($p = 7.9 \times 10^{-28}$).

## Is the effect stable across refits?

Both counts have positive coefficients at every one of the 35 refits, and the overnight coefficient is more than twice the close-to-close coefficient in every refit (Figure 3). In the log-variance model, the close-to-close coefficient rises from 0.018 at the first refit to 0.039 at the last. By contrast, the overnight coefficient stays tightly bounded between 0.082 and 0.092 from the first refit on 2023 data through the end of 2026. In the log-volume model, the close-to-close coefficient starts at 0.0001 and settles near 0.013, whereas the overnight coefficient stays between 0.049 and 0.054 at every refit. That stability from the very first out-of-sample fit shows that the overnight relationship is not an artefact of a single regime or late-sample drift.

![Figure 3](media/coefficients.svg)

**Figure 3.** The coefficient of the abnormal news count in the augmented log-variance model (left) and log-volume model (right) across all 35 refits of the walk-forward, every 21 trading days from January 2024. Blue shows the close-to-close count and green shows the overnight count.

The exploratory splits by calendar year and by trailing-count tercile show that the overnight gain holds across every slice of the sample (Table 3). Under QLIKE, the overnight count cut forecast loss by 1.38% in 2024, 1.25% in 2025, and 0.95% in 2026. Across terciles of each day's trailing overnight count, the QLIKE gain is largest for the least-covered third of companies (1.45%), next largest for the middle third (1.33%), and smallest for the most-covered third (0.83%). The same gradient appears in overnight variance squared error (1.18% in the low tercile against 0.40% in the high tercile). Firms with lower routine overnight coverage experience sharper relative bursts when genuine overnight news arrives, whereas firms with steady round-the-clock media flow show smaller surprises. By contrast, the close-to-close count delivered 0.07% to 0.15% QLIKE gains across years and turned negative for volume in 2026 (−0.03%).

**Table 3.** The gain of each trial by calendar year of the target day and by each day's tercile of the companies' trailing mean count, in percent. These splits are exploratory and carry no formal test.

| Trial | 2024 | 2025 | 2026 | Low tercile | Middle tercile | High tercile |
| --- | --- | --- | --- | --- | --- | --- |
| Close count to volatility, QLIKE | 0.10% | 0.15% | 0.07% | 0.11% | 0.09% | 0.12% |
| Close count to volatility, squared error | 0.18% | −0.05% | 0.34% | 0.10% | 0.25% | 0.07% |
| Close count to volume, squared error | 0.07% | 0.15% | −0.03% | 0.07% | 0.05% | 0.08% |
| Overnight count to volatility, QLIKE | 1.38% | 1.25% | 0.95% | 1.45% | 1.33% | 0.83% |
| Overnight count to volatility, squared error | 0.78% | 0.42% | 1.16% | 1.18% | 0.49% | 0.40% |
| Overnight count to volume, squared error | 1.24% | 1.26% | 0.46% | 1.00% | 1.11% | 0.94% |
| Trading to close count, squared error | 0.98% | 1.11% | 0.90% | 1.16% | 1.08% | 0.60% |

## Does the count follow trading?

Trading predicts the next day's close-to-close news count far better than the close-to-close count predicts trading, and at a scale comparable to the overnight forward link. Adding day $t$'s log variance and abnormal volume lowered the squared error of the forecast of $a_{i,t+1}$ by 0.99%, with a z-statistic of −4.81 (Table 1). The augmented model beat the baseline on 495 of 700 days. Figure 2 tracks the running out-of-sample gain of all three headline relationships year by year. The overnight QLIKE gain stays highest throughout all three years (ending at 1.21%), the reverse gain stays near 1% (ending at 0.99%), and the close-to-close QLIKE gain stays flat near 0.1% (ending at 0.11%). The reverse gain was smallest for the most-covered companies, 0.60%, whose news flow is steady enough that a day of heavy trading changes it less.

![Figure 2](media/buildup.svg)

**Figure 2.** The running gain of the overnight primary trial (green), the reverse trial (orange), and the close-to-close primary trial (blue): the loss saved so far, in percent of the baseline's loss so far, from the 20th test day. The animation adds one year at a time.

Volume, not the range, carries the reverse link. The coefficient of abnormal volume in the reverse model lies between 0.118 and 0.150 across the refits, whereas that of log variance lies between 0.003 and 0.018. A day of unusual trading in a stock is followed by more articles that name the company. Reporters write about stocks that moved, and an event that moves a stock draws follow-up stories over the next day.

## Discussion

Together, the two experiments resolve the timing question left open by the first study. Measured at the 16:00 close, a free daily count of GDELT news articles adds almost nothing (0.07% to 0.14%) to a HAR forecast of tomorrow's volatility and volume. It fails Holm's correction, while past trading predicts tomorrow's close-to-close count nine times as strongly (0.99%). By contrast, an overnight count measured from 16:00 to 09:30 uses the same dataset, cleaning, normalisation, HAR baselines, and walk-forward test. Yet it cuts next-day QLIKE variance loss by 1.21%, variance squared error by 0.78%, and log-volume squared error by 1.01%, passing Holm's correction on all three trials.

The contrast separates two mechanisms that daily news studies often conflate. During market hours, trading and news react simultaneously: by 16:00, any news that mattered during day $t$ is already embedded in day $t$'s high-low range and share volume. The HAR terms absorb that persistence and leave little for the close-to-close count to add. Between 16:00 and 09:30, however, the exchange is closed while earnings releases, regulatory filings, analyst notes, and global events keep generating GDELT articles. Because day $t$'s range and volume cannot reflect overnight news, the overnight count brings genuinely fresh information before day $t+1$ opens. That reconciles our findings with Antweiler and Frank (2004), who saw message activity predict volatility at 15 minutes, and with Tetlock (2007), who saw lagged market moves predict next-day column pessimism. It also matches Wang et al. (2026, [review](../../docs/literature/accounting-for-news.md)), who find that US 8-K filings explain far more close-to-open than open-to-close return variance.

The tercile pattern reinforces this interpretation. In the overnight experiment, the lowest-coverage tercile delivers a 1.45% QLIKE gain against 0.83% in the highest-coverage tercile, and the reverse link likewise shows a smaller gain (0.60%) for the most-covered firms. Large media fixtures generate constant background coverage that dilutes the signal-to-noise ratio of a raw article count, whereas an overnight spike in articles for a quieter S&P 100 company more cleanly flags a concrete catalyst.

Our HAR weights also align with the proxy-noise finding of Corsi (2009). Across all 35 refits in both the close-to-close and overnight volatility models (Table 4), the daily weight $\beta_d$ (0.16 to 0.21) is smaller than the weekly weight $\beta_w$ (0.24 to 0.31) and the monthly weight $\beta_m$ (0.38 to 0.48). Corsi (2009, Section 3.2 and Footnote 10) observed the same attenuation of $\beta^{(d)}$ when moving from cleaner tick-by-tick series to noisier daily realised volatility in T-Bond futures ($\beta^{(d)} = 0.039$, $\beta^{(w)} = 0.412$, $\beta^{(m)} = 0.361$). Parkinson's daily range estimator is noisier than intraday realised variance, so OLS shifts weight from the single lagged day onto the five-day and 22-day averages.

For the project, the overnight result opens a concrete downstream test while keeping expectations proportionate. Because all three overnight trials passed Holm's correction, we opened issue #2092 to test a volatility-managed equity strategy (Moreira & Muir, 2017, [review](../../docs/literature/volatility-managed-portfolios.md)) that sizes positions at the open using the overnight GDELT count against a HAR-only baseline. A 1.21% reduction in out-of-sample QLIKE loss is statistically decisive ($z = -5.90$) and consistent across years, yet it remains a modest increment on top of HAR's own accuracy. The project's own volatility-managed SPY test ([paper](../volatility-managed-spy/README.md)) found that financing spreads and turnover can erase risk-scaling gains. Whether the overnight count survives opening-auction spreads, turnover, financing costs, and multiple-testing deflation is therefore an empirical question for #2092, not something a forecast-loss test can assume. Meanwhile, the close-to-close null and the strong reverse link continue to caution that end-of-day news counts mostly trail trading rather than lead it.

## Limitations

- **Window boundaries and half-days.** The overnight window stops at 09:30 New York time and does not read intraday news arriving after the open. Both experiments also treat every NYSE trading day as closing at 16:00, including the handful of 13:00 early-close days each year.
- **Missing companies.** When the pre-registered runs were copied on 5 December 2026, four companies had no GDELT series (GOOG, LOW, MMM and T), and four others (JNJ, MCD, PG and CPB) had series only from December 2026. Issue #2007 completed the 2023 to 2026 back-fill of the six fixable names on 8 December 2026, and any rerun on the expanded universe would be a new trial. The 119 tested companies are large and well covered by news, so the result does not cover small firms. Da et al. (2011) found their attention effect on prices only in the smaller half of their stocks.
- **Survivorship bias.** The universe is today's S&P 100 members and former members still trading. Delisted firms are not in it.
- **A daily range proxy.** Parkinson's range estimator is noisier than intraday realised variance and omits the overnight price gap, so it measures open-to-close range variance rather than close-to-close total variance. Furthermore, Patton (2011, p. 250) shows that Parkinson's $4 \ln 2$ scaling is conditionally unbiased only under a zero-mean, constant-intraday-volatility, no-jump Brownian motion, and warns that this scaling depends critically on the assumed data-generating process even for open-to-close variance. This paper therefore tests forecasts of the Parkinson range proxy itself, which satisfies Patton's unbiasedness condition for its own conditional mean, while lower proxy precision reduces test power.
- **One baseline.** The baseline is a log-variance HAR model alone. A GARCH model, an exponentially weighted variance forecast, or an option-implied volatility benchmark (such as VIX or single-stock implied volatility) could leave more or less room for the overnight count.
- **One count, no content.** The count does not separate earnings announcements from other news, good news from bad, or a company's own news from an article that only names it. Some names, such as Meta, may match articles that are not about the company.
- **Opening execution.** Although the overnight count is known at 09:30 before the regular session trades, acting on it at the open faces wider spreads and higher price impact than trading later in the day.
- **Three years.** The out-of-sample test spans 2024 to 2026, which includes no crisis as large as 2008 or 2020.

## Conclusion

Whether a free GDELT news count improves out-of-sample forecasts of a large US stock's volatility and trading volume depends on timing. Measured over the 24-hour window ending at the 16:00 close, the abnormal count lowered next-day HAR forecast losses by only 0.07% to 0.14% over 2024 to 2026. It failed Holm's correction on all three forward trials, while past trading predicted the next day's count with a 0.99% gain ($p < 10^{-6}$). Measured over the overnight window from 16:00 to 09:30 before the next open, the abnormal count lowered the variance forecast's QLIKE loss by 1.21% ($p = 1.8 \times 10^{-9}$). It also lowered variance squared error by 0.78% ($p = 0.0017$) and log-volume squared error by 1.01% ($p = 1.8 \times 10^{-7}$). All three pre-registered overnight trials pass Holm's correction, and the gains hold across every year and coverage tercile. Daytime news is largely absorbed into daytime trading by the close, whereas fresh overnight news predicts the coming day's volatility and volume and warrants a cost-adjusted strategy test at the open (#2092).

## References

- Antweiler, W., & Frank, M. Z. (2004). *Is all that talk just noise? The information content of internet stock message boards*. Journal of Finance, 59(3), 1259–1294. [doi.org/10.1111/j.1540-6261.2004.00662.x](https://doi.org/10.1111/j.1540-6261.2004.00662.x).
- Clark, T. E., & West, K. D. (2007). *Approximately normal tests for equal predictive accuracy in nested models*. Journal of Econometrics, 138(1), 291–311. [doi.org/10.1016/j.jeconom.2006.05.023](https://doi.org/10.1016/j.jeconom.2006.05.023).
- Corsi, F. (2009). *A simple approximate long-memory model of realized volatility*. Journal of Financial Econometrics, 7(2), 174–196. [doi.org/10.1093/jjfinec/nbp001](https://doi.org/10.1093/jjfinec/nbp001).
- Da, Z., Engelberg, J., & Gao, P. (2011). *In search of attention*. Journal of Finance, 66(5), 1461–1499. [doi.org/10.1111/j.1540-6261.2011.01679.x](https://doi.org/10.1111/j.1540-6261.2011.01679.x).
- Diebold, F. X., & Mariano, R. S. (1995). *Comparing predictive accuracy*. Journal of Business & Economic Statistics, 13(3), 253–263. [doi.org/10.1080/07350015.1995.10524599](https://doi.org/10.1080/07350015.1995.10524599).
- Holm, S. (1979). *A simple sequentially rejective multiple test procedure*. Scandinavian Journal of Statistics, 6(2), 65–70. [jstor.org/stable/4615733](https://www.jstor.org/stable/4615733).
- Kolari, J. W., & Pynnönen, S. (2010). *Event study testing with cross-sectional correlation of abnormal returns*. Review of Financial Studies, 23(11), 3996–4025. [doi.org/10.1093/rfs/hhq072](https://doi.org/10.1093/rfs/hhq072).
- Mandal, S. (2026). *Does news sentiment add to return forecasts? A leakage-controlled walk-forward evaluation with market-aligned labels*. arXiv preprint. [arXiv:2611.40394](https://arxiv.org/abs/2611.40394).
- Moreira, A., & Muir, T. (2017). *Volatility-managed portfolios*. Journal of Finance, 72(4), 1611–1644. [doi.org/10.1111/jofi.12513](https://doi.org/10.1111/jofi.12513).
- Newey, W. K., & West, K. D. (1987). *A simple, positive semi-definite, heteroskedasticity and autocorrelation consistent covariance matrix*. Econometrica, 55(3), 703–708. [doi.org/10.2307/1913610](https://doi.org/10.2307/1913610).
- Parkinson, M. (1980). *The extreme value method for estimating the variance of the rate of return*. Journal of Business, 53(1), 61–65. [doi.org/10.1086/296071](https://doi.org/10.1086/296071).
- Patton, A. J. (2011). *Volatility forecast comparison using imperfect volatility proxies*. Journal of Econometrics, 160(1), 246–256. [doi.org/10.1016/j.jeconom.2010.03.034](https://doi.org/10.1016/j.jeconom.2010.03.034).
- Tetlock, P. C. (2007). *Giving content to investor sentiment: The role of media in the stock market*. Journal of Finance, 62(3), 1139–1168. [doi.org/10.1111/j.1540-6261.2007.01232.x](https://doi.org/10.1111/j.1540-6261.2007.01232.x).
- Wang, Z., Rachev, S. T., & Fabozzi, F. J. (2026). *Accounting for news*. arXiv preprint. [arXiv:2611.36771](https://arxiv.org/abs/2611.36771).

## Appendices

### Appendix A: Reproduce

Both studies copy the GDELT series from the project's Modal Volume to a private scratch folder and pull Yahoo Finance's daily bars into a private scratch store, because Yahoo's terms keep its prices off the site. GDELT's data is free to use. The close-to-close series were copied on 5 December 2026, and the overnight series were copied later on 5 December 2026 (6 December UTC). Only the derived results go to [`results.jsonl`](results.jsonl), and the figures read only the results. Nothing is random, so there is no seed.

```bash
modal volume get open-familyoffice-data observations/gdelt \
  ~/.cache/open-familyoffice/backtests/gdelt-volume-study/observations
uv run python scripts/gdelt_volume_study.py
uv run python scripts/gdelt_overnight_study.py
uv run python scripts/paper_figures.py
uv run pytest tests/test_gdelt_volume_model.py tests/test_paper_figures.py
```

The counts, overnight windows, HAR features, walk-forward, Clark–West adjustment, and scoring are in [`scripts/gdelt_volume_model.py`](../../scripts/gdelt_volume_model.py), the close-to-close study in [`scripts/gdelt_volume_study.py`](../../scripts/gdelt_volume_study.py), the overnight study in [`scripts/gdelt_overnight_study.py`](../../scripts/gdelt_overnight_study.py), and the figures in [`scripts/news_count_figures.py`](../../scripts/news_count_figures.py). The Diebold–Mariano test is `compare` in [`open_familyoffice/scoring.py`](../../open_familyoffice/scoring.py), and the ledger is [`open_familyoffice/trials.py`](../../open_familyoffice/trials.py). The dataset is described in [`registry/datasets/gdelt.yaml`](../../registry/datasets/gdelt.yaml).

### Appendix B: The fitted coefficients

**Table 4.** The range of each coefficient of the augmented models across the 35 refits.

| Model | Day | Week | Month | Added |
| --- | --- | --- | --- | --- |
| Log variance (close count) | 0.164 to 0.206 | 0.249 to 0.311 | 0.384 to 0.469 | close count: 0.018 to 0.040 |
| Log volume (close count) | 0.426 to 0.463 | 0.165 to 0.226 | 0.330 to 0.367 | close count: 0.0001 to 0.015 |
| Log variance (overnight count) | 0.159 to 0.201 | 0.243 to 0.303 | 0.391 to 0.477 | overnight count: 0.082 to 0.092 |
| Log volume (overnight count) | 0.412 to 0.451 | 0.161 to 0.230 | 0.340 to 0.381 | overnight count: 0.049 to 0.054 |
| Abnormal count (reverse) | 0.210 to 0.238 | 0.238 to 0.286 | 0.097 to 0.171 | log variance: 0.003 to 0.018, and abnormal volume: 0.118 to 0.150 |

## Addenda

### 2026-12-24

**The trial ledger's code moved (#2155).** Appendix A links to `open_familyoffice/trials.py`. That file is now [`open_familyoffice/evaluation/trials.py`](../../open_familyoffice/evaluation/trials.py). The paper's results don't change.

**The scoring rules' code moved (#2156).** Appendix A links to `open_familyoffice/scoring.py`. That file is now [`open_familyoffice/evaluation/stats/scoring.py`](../../open_familyoffice/evaluation/stats/scoring.py). The paper's results don't change.
