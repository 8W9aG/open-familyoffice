# Does News Volume Predict a Stock's Next-Day Volatility and Trading Volume? An Out-of-Sample Test with GDELT

Antweiler and Frank (2004) found that the number of message-board posts about a stock predicted its volatility and its trading volume, but only in sample. We ask whether the number of news articles that name a company does the same, out of sample, on large US stocks. We count the articles in GDELT's Global Knowledge Graph that name each of 119 large US companies, from 2023 to 2026. Each day's count is known by the close and divided by the company's own trailing mean. We add this abnormal count to a heterogeneous autoregressive (HAR) forecast of the next day's range-based variance and of its log volume. Each model is refit every 21 trading days on the earlier days only, and scored on 722 trading days from January 2024 to December 2026. Four trials were fixed before any count was read against a price. The count lowered the mean QLIKE loss of the variance forecast by 0.11%, its squared error by 0.14%, and the squared error of the volume forecast by 0.07%. Its coefficient was positive at all 35 refits, but no forward trial passes Holm's correction at 5%, because the smallest one-sided p-value is 0.020. The reverse link is much stronger. Past variance and abnormal volume lowered the loss of a forecast of the next day's count by 0.99% (p < $10^{-6}$). Most of what the day's news says about tomorrow is already in the day's own range and volume, and trading predicts the news better than the news predicts trading.

**Status:** Preprint. Work left: #2076 (the overnight count), #2007 (the back-fill of JNJ, PG, MCD, LOW and MMM).

## Introduction

Investors read the news, and news days are busy days. A firm in the headlines trades more, and its price moves more, on the same day. The question for a forecaster is whether today's news says anything about tomorrow that today's prices do not already say. Volatility is persistent, so a day with a large range is likely to be followed by another. A count of news that only repeats that persistence adds nothing to a model that already reads the range.

Antweiler and Frank (2004) found such a link for message boards ([review](../../docs/literature/message-board-talk.md)). Over the year 2000, the number of posts about 45 US stocks predicted volatility and, at a daily frequency, volume. Their evidence is in-sample Granger tests on one year, the year that the internet bubble burst, with no forecast scored out of sample. The boards that they read no longer exist. Da et al. (2011) used Google search volume as a direct measure of retail investor attention, and found that it predicted higher returns over the next two weeks ([review](../../docs/literature/in-search-of-attention.md)). The later reversal that they report is not significant over their full sample. Tetlock (2007) found that a newspaper column's pessimism predicted the market's return, and that unusually high or low pessimism predicted high market volume ([review](../../docs/literature/tetlock-media-sentiment.md)). These studies leave open whether a public, free count of news articles improves a standard volatility forecast out of sample.

This paper tests that question on GDELT's news counts. Its contributions are these:

- a count of news articles per company per trading day, known by the close, with GDELT's missing batches treated as missing and not as days with no news.
- four trials, fixed and written to a trial ledger before any count was read against a price, with Holm's correction across the three forward trials.
- an out-of-sample test of the count against a HAR baseline, scored on one cross-sectional mean loss per day, so that 119 correlated stocks do not count as 119 independent tests.
- the reverse test, which asks whether the count follows trading.

The question is part of the project's research question 8, which series help to predict which ([`docs/research-questions.md`](../../docs/research-questions.md)).

## Related work

Antweiler and Frank (2004) are the source of the hypothesis. They classified 1.6 million posts on Yahoo! Finance and Raging Bull as buy, hold or sell, and ran pooled panel Granger tests at 15 minutes and at one day. The numbers here come from the 2001 working paper, which the project's review read, and the journal text may differ. At one day, the $\chi^2$ statistic for messages predicting volume was 268, against 14.9 for volume predicting messages. For volatility the two were 26.5 and 3.89. In the working paper's daily tests, the content of the posts predicted no return. The review of the paper notes that its $\chi^2$ tests assume independent errors across firms and time, so the significance is overstated, and that no forecast is scored. This paper keeps the count and drops the content. It scores a forecast out of sample, and its test reads one observation per day.

The baseline is the HAR model of Corsi (2009). It regresses the next day's realised variance on the day's, the mean of the last week's and the mean of the last month's. The model is simple, and it reproduces the slow decay of volatility's autocorrelation. It is the standard benchmark for a realised-volatility forecast, as the review of a later neural forecaster notes ([review](../../docs/literature/neural-sde-volatility-forecasting.md)). The losses follow Patton (2011), who shows that the squared error and the QLIKE loss rank two variance forecasts correctly when the realised variance is a noisy but unbiased proxy, while other losses can rank them wrongly. The variance proxy is the range estimator of Parkinson (1980), because the project has no intraday prices before 2024.

The test of two forecasts is that of Diebold and Mariano (1995), with the long-run variance of Newey and West (1987, [review](../../docs/literature/newey-west-hac.md)). When one model nests the other, Clark and West (2007) show that the larger model's expected squared error is the larger under the null, because it estimates a coefficient that is zero. The Diebold–Mariano test then rejects too rarely. So a rejection in this paper is strong evidence, and a non-rejection may lack power. Holm (1979) gives the step-down correction across the three forward trials.

Da et al. (2011) come closest to this paper's forward test. In a weekly vector autoregression, search volume predicted the next week's turnover and absolute abnormal return (their Table III). Their search measure was nearly uncorrelated with a count of news stories, at 0.050 (their Table II), so attention and news coverage are different measures. Tetlock's (2007) volume result is for the whole market. His Table III also shows that past Dow returns predicted the next day's pessimism: the column summarised the market of the day before. That is the reverse link that this paper tests for each stock. Mandal (2026) ran a walk-forward test of news sentiment against returns on two stocks, with Diebold–Mariano tests, and found no gain ([review](../../docs/literature/news-sentiment-walk-forward.md)). His sessions, like this paper's windows, end at 16:00 New York time. The project's own registered tests of news are also return tests. Fourteen tests of news emotions wait in issue #1986, and a weekly strategy on abnormal Wikipedia views, `sp100-attention`, was rejected by the project's evaluation protocol. This paper is the project's first test of news against volatility and volume.

## Method

**Terms.** A *trading day* is a session of the New York Stock Exchange. *In-sample* data is data that a model was fitted on, and *out-of-sample* data is data that it forecasts after the fit. A *walk-forward* test fits a model on the days before a block, forecasts the block, then moves on and fits again. *Look-ahead bias* is the use of data that was not public at the time of the forecast. *Survivorship bias* is a sample that keeps only the firms that still exist. A *trial* is one registered test of a fixed design. The *multiple-testing correction* is Holm's step-down procedure, defined below.

**News counts.** GDELT's Global Knowledge Graph publishes a batch of coded news articles every 15 minutes. The project's GDELT dataset records, for each company and batch, the number of articles that name the company as an organisation. An article names a company when one of its organisations, cleaned of punctuation and legal suffixes, equals the company's cleaned name or one of its aliases. The dataset also records each batch that GDELT served. GDELT returned no file for some batches, for example most of 16 days in June 2025. The data runs from 1 January 2023. A day's *news window* runs from 16:00 New York time on the trading day before to 16:00 on the day itself, so nights and weekends fall in the next trading day. Let $n_{i,t}$ be the articles that name company $i$ in the window of day $t$, and $b_t$ the batches in that window that GDELT served. The count is

$$
c_{i,t} = 96 \, \frac{n_{i,t}}{b_t},
$$

the articles per 96 served batches, which is one day of batches. This scale puts a weekend's window on the scale of one day's, and a missing batch counts as missing, not as a batch with no news. A window with fewer than 90% of its batches served has no count. Every count is known by the close of its day.

**The abnormal count.** Let $m_{i,t}$ be the mean of $c_{i,s}$ over the previous 60 trading days $s$ that have a count, with at least 40 of them. The abnormal count is

$$
a_{i,t} = \ln(1 + c_{i,t}) - \ln(1 + m_{i,t}).
$$

This is the ratio to a firm's own trailing mean that `sp100-attention` uses for Wikipedia views, in logs, with the 60-day window of the project's emotion definitions. A company with a trailing mean below one article a day has too few articles for a ratio to mean anything. So a company-day enters a test only when $m_{i,t} \ge 1$, which is read at the time and not over the whole sample.

**Volatility and volume.** The variance of day $t$ is Parkinson's range estimator,

$$
\sigma^2_{i,t} = \frac{(\ln H_{i,t} - \ln L_{i,t})^2}{4 \ln 2},
$$

where $H_{i,t}$ and $L_{i,t}$ are the day's high and low. The volume $v_{i,t}$ is the log of the day's share volume. Both come from Yahoo Finance's daily bars. A day with no range or no volume has no value.

**The models.** For a series $x_{i,t}$, the HAR features at day $t$ are the day's value, the mean over days $t-4$ to $t$, and the mean over days $t-21$ to $t$. A company-day has features only when all 22 days have a value. Let $\ell_{i,t} = \ln \sigma^2_{i,t}$, let $W_{i,t}$ be the mean of $\ell$ over days $t-4$ to $t$, and let $Q_{i,t}$ be its mean over days $t-21$ to $t$. The volatility baseline is

$$
\ell_{i,t+1} = \beta_0 + \beta_d \ell_{i,t} + \beta_w W_{i,t} + \beta_m Q_{i,t} + \varepsilon_{i,t+1},
$$

and the volume baseline has the same form in $v_{i,t}$. Each augmented model adds $\gamma \, a_{i,t}$. The coefficients are common to all companies and fitted by ordinary least squares. The variance forecast is $\exp(\hat y + s^2/2)$, where $\hat y$ is the fitted log variance and $s^2$ is the variance of the fit's residuals, so that the forecast is unbiased for a log-normal error. The baseline and the augmented model use the same company-days, those where $a_{i,t}$ exists.

**The reverse model.** The reverse test forecasts $a_{i,t+1}$ from its own HAR features, against the same model plus $\ln \sigma^2_{i,t}$ and the abnormal volume. The abnormal volume is $v_{i,t}$ less its mean over the previous 60 trading days. A count that only follows trading would show up here and not in the forward tests.

**The walk-forward.** The first forecast is for 2 January 2024. Each model is refit every 21 trading days on all company-days before the block, an expanding window, and it forecasts the block's days. No forecast reads its own target day or a later one. The first fit reads the company-days of 2023 from the first day with a trailing mean, 23,626 for the volatility models.

**The losses.** The variance forecast $F$ of a realised variance $\sigma^2$ is scored by QLIKE,

$$
L(\sigma^2, F) = \frac{\sigma^2}{F} - \ln \frac{\sigma^2}{F} - 1,
$$

and by the squared error $(\sigma^2 - F)^2$. The volume forecast and the reverse forecast are scored by their squared errors. The *gain* of a model is one less its mean loss over the baseline's, in percent.

**The test.** The losses of 119 companies on one day are correlated, because the market moves them together. So the test reads one observation per day: $d_t$, the mean over companies of the augmented model's loss less the baseline's. The Diebold–Mariano statistic is the mean of $d_t$ over its standard error, with Newey–West weights at the default lag, $\lfloor 4 (T/100)^{2/9} \rfloor$, which is 6 here. The one-sided alternative is that the augmented model's loss is lower. Holm's correction orders the three forward p-values from the smallest, and rejects the $k$-th smallest while it is at most $0.05/(4-k)$. It stops at the first that fails. The reverse trial is read alone at 5%.

**Fixed in advance.** The design, the four trials and the correction were posted on issue #1987 before any count was read against a price or a volume. They are in the code, in `scripts/gdelt_volume_model.py` and `scripts/gdelt_volume_study.py`. The trials were written to a trial ledger before each run's tests. The first run wrote trials 1 to 4, then stopped on a wrong data path before it read any series. The second run wrote trials 5 to 8 and gave the results reported here. A third run, after a fix to the labels of the fitted coefficients in the results file, wrote trials 9 to 12 and gave the same numbers. So the ledger holds three runs of one design. No trial was changed or added after a result was seen. Exploratory splits by year and by the tercile of the trailing count were named in the registration, and they carry no test.

**Sample.** The universe is the 140 tickers of the project's `sp100-attention` strategy: today's members of the S&P 100 and 39 former members still trading. It is survivor-biased, because members that were delisted are not in it. GDELT has no series for CPB, GOOG, LOW, MMM and T. GOOG's news is GOOGL's, and the others' names have characters that the matcher dropped until issue #2007 fixed it. JNJ, MCD and PG have series only from December 2026, because their back-fill is not yet done. Of the 135 companies with a series, 119 pass the floor of one article a day at some point in the test. The 985 trading days from 30 December 2022 to 3 December 2026 give 984 news windows. Under the 90% rule, 15 of them are missing: 10 in June 2025, two in March 2023, two in July 2025 and the first window, which starts before GDELT's data does. The forward tests have 82,673 company-days on 722 trading days. The reverse test has 79,663 on 700, because its features need 22 days of counts in a row.

**Figures.** Figure 2 moves. It adds one year at a time, because its argument is about whether the two gains hold as the test goes on.

## Does the news count predict volatility and volume?

The count improves the forecasts by about a tenth of a percent, and no forward trial passes the correction (Table 1). The QLIKE loss of the variance forecast falls from 0.3536 to 0.3532, a gain of 0.11%, with a one-sided p-value of 0.027. The squared error of the variance forecast falls by 0.14% (p = 0.020), and that of the volume forecast by 0.07% (p = 0.037). Holm's first step needs a p-value of at most 0.0167, and the smallest is 0.020, so the procedure stops there and rejects nothing. Each of the three p-values is below 0.05 alone, and each gain has the hypothesis's sign. So the data suggest a small effect, but they do not show one at the registered level.

**Table 1.** The four trials, out of sample from 2 January 2024 to 3 December 2026. The gain is one less the augmented model's mean daily loss over the baseline's, in percent, with its 95% interval. The p-value is one-sided, for a lower loss.

| Trial | Company-days | Days | Baseline loss | Gain | 95% interval | z | p | Holm at 5% |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Count to volatility, QLIKE (primary) | 82,673 | 722 | 0.3536 | 0.11% | −0.002% to 0.217% | −1.93 | 0.027 | no |
| Count to volatility, squared error | 82,673 | 722 | $3.27 \times 10^{-7}$ | 0.14% | 0.007% to 0.281% | −2.06 | 0.020 | no |
| Count to volume, squared error | 82,673 | 722 | 0.1052 | 0.07% | −0.007% to 0.144% | −1.79 | 0.037 | no |
| Trading to count, squared error (reverse) | 79,663 | 700 | 0.3509 | 0.99% | 0.587% to 1.395% | −4.81 | $7.6 \times 10^{-7}$ | (alone) yes |

![Figure 1](media/trials.svg)

**Figure 1.** The gain of each trial, in percent of the baseline's mean daily loss, with its 95% interval. Blue marks the three forward trials, which add the count, and orange the reverse trial, which adds past variance and volume to a forecast of the count.

The gain is small next to the baseline's own accuracy. The augmented variance model beat the baseline on 424 of the 722 days under QLIKE, and the volume model on only 350. In the volatility model, a rise of one in the abnormal count, about 2.7 times the usual number of articles, raises the forecast variance by about 4% at the last refit. In the augmented model at the last refit, the coefficient on the day's own log variance is 0.18, and those on the week and the month are 0.27 and 0.46. A large news day is already a large-range day, and the HAR terms carry that range forward.

## Is the effect stable across refits?

The count's coefficient has the expected sign at every refit, which suggests that the small gain is not noise in one period (Figure 3). In the volatility model it rises from 0.018 at the first refit, fitted on 2023 alone, to 0.039 at the last, and it never falls below 0.018. In the volume model it starts at 0.0001 and settles near 0.013 from the 13th refit on. A coefficient that is positive in every fit, with a gain that is not significant, is what a small, real effect in a noisy target looks like. It is also what a small bias of the baseline would look like, so the sign alone does not separate the two.

![Figure 3](media/coefficients.svg)

**Figure 3.** The coefficient of the abnormal count in the augmented volatility model (blue) and volume model (green), at each of the 35 refits of the walk-forward. Each fit reads all the company-days before its block.

The exploratory splits give the same small gain in each part of the sample, with no part that carries the result (Table 2). The QLIKE gain was 0.10% in 2024, 0.15% in 2025 and 0.07% in 2026. Across the terciles of the trailing count, it was 0.11% for the least-covered companies, 0.09% for the middle and 0.12% for the most covered. So the gain is neither confined to one year nor to the firms with the most news. The volume gain turned negative in 2026, at −0.03%.

**Table 2.** The gain of each trial by calendar year of the target day and by each day's tercile of the companies' trailing mean count, in percent. These splits are exploratory and carry no test.

| Trial | 2024 | 2025 | 2026 | Low tercile | Middle tercile | High tercile |
| --- | --- | --- | --- | --- | --- | --- |
| Count to volatility, QLIKE | 0.10% | 0.15% | 0.07% | 0.11% | 0.09% | 0.12% |
| Count to volatility, squared error | 0.18% | −0.05% | 0.34% | 0.10% | 0.25% | 0.07% |
| Count to volume, squared error | 0.07% | 0.15% | −0.03% | 0.07% | 0.05% | 0.08% |
| Trading to count, squared error | 0.98% | 1.11% | 0.90% | 1.16% | 1.08% | 0.60% |

## Does the count follow trading?

Trading predicts the next day's news count far better than the count predicts trading. Adding the day's log variance and abnormal volume lowered the squared error of the count forecast by 0.99%, with a z-statistic of −4.81 (Table 1). The augmented model beat the baseline on 495 of 700 days. Figure 2 shows that this gain held through each year of the test, near 1%, while the forward gain stayed near 0.1%. The reverse gain was smallest for the most-covered companies, 0.60%, whose news flow is steady enough that a day of heavy trading changes it less.

![Figure 2](media/buildup.svg)

**Figure 2.** The running gain of the primary forward trial (blue) and of the reverse trial (orange): the loss that the augmented model saved so far, in percent of the baseline's loss so far, from the 20th test day. The animation adds one year at a time.

Volume, not the range, carries the reverse link. The coefficient of the abnormal volume in the reverse model lies between 0.118 and 0.150 across the refits, and that of the log variance between 0.004 and 0.018. A day of unusual trading in a stock is followed by more articles that name the company. Reporters write about stocks that moved, and an event that moves a stock draws follow-up stories over the next day. So the count partly records trading after the fact, as the review of Antweiler and Frank (2004) warned that a count might.

## Discussion

The results together say that a free daily count of news adds almost nothing to a standard volatility forecast for large US stocks. The count's gain has the right sign in every refit, every year and every tercile, but it is a tenth of a percent of the loss, and it does not pass the registered correction. The reverse gain is nine times as large and highly significant. Antweiler and Frank (2004) found the opposite order at one day, with messages predicting volume more than volume predicted messages. For volume, they found at 15 minutes the order that this paper finds at one day. Tetlock (2007) found this order for the whole market, where past returns predicted the next day's tone.

Three explanations fit the difference. The first is timing. This paper's window ends at the close, so news after the close of day $t$ falls in day $t+1$'s window, and the forecast never reads it. Earnings and other announcements after the close are known before the next open, and they are the news most likely to move the next day. Issue #2076 tests an overnight count that ends at the open. The second is the medium. Posts on a message board are written by traders as they trade, whereas news articles are written by reporters, often about a move that has already happened. The third is the baseline. Antweiler and Frank (2004) controlled for the past with at most four lags, whereas the HAR terms here reach back a month. Much of an in-sample Granger effect can be persistence that a short lag misses. The review of their paper notes both the persistence of volume and volatility and the short lags.

The test is conservative in one known way. The augmented models nest the baselines, so under the null the augmented model's loss is expected to be the larger, because it fits one coefficient that is zero (Clark & West, 2007). That works against a rejection. Their result is for the squared error. For QLIKE the same direction is plausible, but it is not their result. We did not run their adjusted statistic, which might have rejected the forward trials. But the gains it would test are still about 0.1%, which is too small to matter for a forecast of a stock's risk.

For the project, the result closes one route and points to another. A volatility-managed strategy, such as one that scales a position by its forecast variance, would gain almost nothing from the count as tested here, so this paper opens no strategy. The reverse link suggests that GDELT's count is better treated as a record of attention that follows trading than as a signal that leads it. The emotion tests of issue #1986 read the content of the same articles, and their paper should state this limit of the count.

## Limitations

- **The window ends at the close.** News between the close and the next open is not in the forecast. Issue #2076 holds a test of the overnight count.
- **Missing companies.** Five companies have no GDELT series, and three have one only from December 2026, because issue #2007's back-fill is not done. The 119 tested companies are large and well covered by news, so the result does not cover small firms. Da et al. (2011) found their attention effect on prices only in the smaller half of their stocks.
- **Survivorship bias.** The universe is today's S&P 100 members and former members still trading. Delisted firms are not in it.
- **A daily variance proxy.** The range estimator is noisier than intraday realised variance. It also ignores the overnight gap, so it is biased low for the day's total variance. Patton (2011) shows that the two losses rank forecasts correctly with a noisy proxy that is unbiased. So this paper's test is of the forecast of the range variance itself, and the noise lowers its power.
- **One baseline.** The baseline is HAR alone. A GARCH or an exponentially weighted forecast could leave more or less room for the count.
- **One count, no content.** The count does not separate good news from bad, or a company's own news from an article that only names it. Some names, such as Meta, may also match articles that are not about the company. The tested firm with the most articles, Meta, averaged 3,407 a day.
- **The nested test.** The Diebold–Mariano test of nested models rejects too rarely under the null, so the forward non-rejections may lack power.
- **Three years.** The test spans 2024 to 2026, which includes no crisis as large as 2008 or 2020.

## Conclusion

A daily count of news articles that name a large US company, known by the close and divided by its own trailing mean, does not improve a HAR forecast of the next day's volatility or volume at the registered level. Out of sample from 2024 to 2026, it lowered the forecasts' losses by 0.07% to 0.14%. Its coefficient had the expected sign at every refit, but no forward trial passed Holm's correction. In the other direction, past variance and abnormal volume lowered the loss of a forecast of the next day's count by 0.99%, a highly significant gain. The count follows trading more than it leads it.

## References

- Antweiler, W., & Frank, M. Z. (2004). *Is all that talk just noise? The information content of internet stock message boards*. Journal of Finance, 59(3), 1259–1294. [doi.org/10.1111/j.1540-6261.2004.00662.x](https://doi.org/10.1111/j.1540-6261.2004.00662.x).
- Clark, T. E., & West, K. D. (2007). *Approximately normal tests for equal predictive accuracy in nested models*. Journal of Econometrics, 138(1), 291–311. [doi.org/10.1016/j.jeconom.2006.05.023](https://doi.org/10.1016/j.jeconom.2006.05.023).
- Corsi, F. (2009). *A simple approximate long-memory model of realized volatility*. Journal of Financial Econometrics, 7(2), 174–196. [doi.org/10.1093/jjfinec/nbp001](https://doi.org/10.1093/jjfinec/nbp001).
- Da, Z., Engelberg, J., & Gao, P. (2011). *In search of attention*. Journal of Finance, 66(5), 1461–1499. [doi.org/10.1111/j.1540-6261.2011.01679.x](https://doi.org/10.1111/j.1540-6261.2011.01679.x).
- Diebold, F. X., & Mariano, R. S. (1995). *Comparing predictive accuracy*. Journal of Business & Economic Statistics, 13(3), 253–263. [doi.org/10.1080/07350015.1995.10524599](https://doi.org/10.1080/07350015.1995.10524599).
- Holm, S. (1979). *A simple sequentially rejective multiple test procedure*. Scandinavian Journal of Statistics, 6(2), 65–70. [jstor.org/stable/4615733](https://www.jstor.org/stable/4615733).
- Mandal, S. (2026). *Does news sentiment add to return forecasts? A leakage-controlled walk-forward evaluation with market-aligned labels*. arXiv preprint. [arXiv:2611.40394](https://arxiv.org/abs/2611.40394).
- Newey, W. K., & West, K. D. (1987). *A simple, positive semi-definite, heteroskedasticity and autocorrelation consistent covariance matrix*. Econometrica, 55(3), 703–708. [doi.org/10.2307/1913610](https://doi.org/10.2307/1913610).
- Parkinson, M. (1980). *The extreme value method for estimating the variance of the rate of return*. Journal of Business, 53(1), 61–65. [doi.org/10.1086/296071](https://doi.org/10.1086/296071).
- Patton, A. J. (2011). *Volatility forecast comparison using imperfect volatility proxies*. Journal of Econometrics, 160(1), 246–256. [doi.org/10.1016/j.jeconom.2010.03.034](https://doi.org/10.1016/j.jeconom.2010.03.034).
- Tetlock, P. C. (2007). *Giving content to investor sentiment: The role of media in the stock market*. Journal of Finance, 62(3), 1139–1168. [doi.org/10.1111/j.1540-6261.2007.01232.x](https://doi.org/10.1111/j.1540-6261.2007.01232.x).

## Appendices

### Appendix A: Reproduce

The study copies the GDELT series from the project's Modal Volume to a private scratch folder, and pulls Yahoo Finance's daily bars into a private scratch store, because Yahoo's terms keep its prices off the site. GDELT's data is free to use. The series were copied on 5 December 2026. Only the derived results go to [`results.jsonl`](results.jsonl), and the figures read only the results. Nothing is random, so there is no seed.

```bash
modal volume get open-familyoffice-data observations/gdelt \
  ~/.cache/open-familyoffice/backtests/gdelt-volume-study/observations
uv run python scripts/gdelt_volume_study.py
uv run python scripts/paper_figures.py
uv run pytest tests/test_gdelt_volume_model.py tests/test_paper_figures.py
```

The counts, the HAR features, the walk-forward and the scoring are in [`scripts/gdelt_volume_model.py`](../../scripts/gdelt_volume_model.py), the study in [`scripts/gdelt_volume_study.py`](../../scripts/gdelt_volume_study.py) and the figures in [`scripts/news_count_figures.py`](../../scripts/news_count_figures.py). The Diebold–Mariano test is `compare` in [`open_familyoffice/scoring.py`](../../open_familyoffice/scoring.py), and the ledger is [`open_familyoffice/trials.py`](../../open_familyoffice/trials.py). The dataset is described in [`registry/datasets/gdelt.yaml`](../../registry/datasets/gdelt.yaml).

### Appendix B: The fitted coefficients

**Table 3.** The range of each coefficient of the augmented models across the 35 refits.

| Model | Day | Week | Month | Added |
| --- | --- | --- | --- | --- |
| Log variance | 0.164 to 0.206 | 0.249 to 0.311 | 0.384 to 0.469 | count: 0.018 to 0.040 |
| Log volume | 0.426 to 0.463 | 0.165 to 0.226 | 0.330 to 0.367 | count: 0.0001 to 0.015 |
| Abnormal count (reverse) | 0.210 to 0.238 | 0.238 to 0.286 | 0.097 to 0.171 | log variance: 0.004 to 0.018, and abnormal volume: 0.118 to 0.150 |

### Appendix C: Who did the work

Issue #1987 proposed the question, after the review of Antweiler and Frank (2004) in issue #921. Claude Opus 5.5, a model of Anthropic, fixed the design, wrote the code, ran the study and wrote this paper. The maintainer set the evaluation protocol and the GDELT dataset.
