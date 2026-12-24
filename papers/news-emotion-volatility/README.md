# Does the Emotion in a Company's News Predict Its Next-Day Volatility? An Out-of-Sample Test with GDELT

An earlier study found that the number of news articles about a large US company, counted overnight, improves a forecast of the next day's stock volatility. We ask whether the emotions of those articles add to that forecast. For 119 large US companies from 2023 to 2026, we score seven emotions in the news that GDELT's Global Knowledge Graph codes, as words per 1,000 words. We measure each emotion as a jump against the company's own 60 earlier news windows. We then add one jump at a time to a heterogeneous autoregressive (HAR) forecast of the next day's range-based variance, which already holds the abnormal news count. All 16 trials were written to a trial ledger before any emotion was read against a price. Fourteen trials cover the seven emotions in an overnight window and in a close-to-close window. Two cover the whole market's overnight fear, against SPY's next-day variance and against the VIX. Each model is refit every 21 trading days on earlier days only, and scored out of sample over 723 trading days from January 2024 to December 2026. No trial passes Holm's correction at 5%. Across the 14 per-stock trials, an emotion changed the QLIKE loss by −0.012% to +0.076%, against the 1.21% that the overnight count alone gave in the earlier study. Overnight fear came closest among the stocks (0.076%, one-sided $p = 0.035$), and its coefficient was positive at all 35 refits. The market's overnight fear lowered the loss of SPY's variance forecast by 4.2% ($p = 0.020$). However, one day gave 31% of that gain, and the gain fell in each later year. Against the VIX it gave nothing ($p = 0.65$). Once a forecast knows how much news there is, the tone of that news tells it almost nothing more about the size of the next day's moves.

**Status:** Preprint. Work left: #2520 (a review on news sentiment and the VIX), #2521 (a review on sentiment in volatility forecasts).

## Introduction

Fear is the emotion that finance links most often to volatility. So it is natural to ask whether fearful news predicts large moves. A news count measures how much is said about a company. An emotion score measures how it is said. If the tone of the news carries information about risk, then two nights with the same number of articles should forecast different volatility when one night's articles are more fearful.

Two earlier results in this project point to such a test. The first is the project's study of news counts ([paper](../news-count-volatility/README.md)), which found that the overnight count of GDELT articles lowers a HAR forecast's QLIKE loss by 1.21%. That study used the count only. The second is the project's study of emotions and returns ([paper](../market-psychology/README.md)), which rejected all 14 emotion strategies for returns. However, its event study found that fear spikes and sadness spikes follow five-day stock drops. Volatility is persistent, so an emotion that tracks recent moves could still carry information about the size of coming moves, even though it says nothing about their sign. Da et al. (2015) found that a search index of household fear moves with SPY's realised volatility and the VIX on the same day ([review](../../docs/literature/sum-of-all-fears.md)). It is not known whether emotion in company news improves a volatility forecast out of sample, beyond the news count.

This paper tests that question. Its contributions are these:

- an emotion score per company and news window, and a jump against the company's own scored windows, with GDELT's missing batches treated as missing rather than as quiet news.
- one pre-registered family of 16 trials, written to a trial ledger before any emotion was read against a price, with Holm's correction across all of them.
- a baseline that already holds the news count, so that each trial asks what the tone of the news adds to its volume.
- a market-level test of aggregate news fear against SPY's next-day variance and the VIX.

The question is part of the project's research question 15, which emotions each stock brings out in the news ([`docs/research-questions.md`](../../docs/research-questions.md)).

## Related work

Antweiler and Frank (2004) found that the number of message-board posts about a stock predicted its volatility, in sample, whereas the bullishness of the posts predicted no return ([review](../../docs/literature/message-board-talk.md)). Tetlock (2007) found that the pessimism of a daily newspaper column predicted the next day's market return and that unusually high or low pessimism predicted high market volume ([review](../../docs/literature/tetlock-media-sentiment.md)). His Table III also shows that past market returns predict the column's pessimism, so the column partly summarises the day before. Da et al. (2015) built a daily index of household fear from Google searches for terms such as "recession" and "unemployment". In their Table 6, the index moves with SPY's realised volatility and the VIX on the same day, but its first and second lags add nothing. VIX futures returns rise on a high-fear day and reverse over the next two days. Their index measures the fear of households, whereas GDELT measures the words of the news. Both studies find that fear moves with risk on the same day, and neither scores a next-day volatility forecast out of sample.

The project's emotion study ([paper](../market-psychology/README.md)) measured the seven emotions of this paper across 132 stocks. Its event study found that fear spikes (−31.9 basis points over the five days before) and sadness spikes follow stock drops rather than predicting rebounds. Those emotions therefore look backward in returns. This paper asks whether they look forward in volatility.

The forecast design follows the project's news count study ([paper](../news-count-volatility/README.md)) exactly. The baseline is a log-variance variant of the HAR model of Corsi (2009, [review](../../docs/literature/corsi-har-rv.md)), who modelled realised volatility in levels and tested no log form. It runs on the range estimator of Parkinson (1980, [review](../../docs/literature/parkinson-extreme-value-variance.md)). The losses follow Patton (2011, [review](../../docs/literature/patton-volatility-forecast-comparison.md)), who shows that QLIKE ranks two variance forecasts correctly under a noisy but unbiased proxy. The test of two forecasts is that of Diebold and Mariano (1995, [review](../../docs/literature/diebold-mariano-predictive-accuracy.md)), with the long-run variance of Newey and West (1987, [review](../../docs/literature/newey-west-hac.md)). Each augmented model nests its baseline. Clark and West (2007, [review](../../docs/literature/clark-west-nested-models.md)) show that the unadjusted test is then conservative, because the larger model estimates a coefficient that is zero under the null. Holm (1979) gives the step-down correction across the family.

## Method

**Terms.** A *trading day* is a session of the New York Stock Exchange. *In-sample* data is data that a model was fitted on, and *out-of-sample* data is data that it forecasts after the fit. A *walk-forward* test fits a model on the days before a block, forecasts the block, then moves on and fits again. A *trial* is one registered test of a fixed design, and the *trial ledger* records each trial before it runs. *Look-ahead bias* is the use of data that was not public at the time of the forecast.

**News windows.** GDELT's Global Knowledge Graph publishes a batch of coded news articles every 15 minutes. For each company and batch, the project's GDELT dataset records the articles that name the company, their total words, and the words of each emotion dimension of GDELT's content analysis. We use the two windows of the news count study, in New York time. The *overnight window* before day $t+1$ runs from 16:00 on day $t$ to 09:30 on day $t+1$. The *close-to-close window* of day $t$ runs from 16:00 on the trading day before to 16:00 on day $t$. A batch enters a window $(s, e]$ when its time $\tau$ satisfies $s < \tau \le e$. A window in which GDELT served fewer than 90% of its batches has no count and no score.

**Emotion scores.** The project defines seven emotions before any return was read: anger, anticipation, disgust, fear, joy, sadness and surprise (`docs/emotions.md`). Each emotion is a fixed set of dimensions from WordNet-Affect and from LIWC. For example, fear sums the dimensions for negative fear, panic and anxiety. Trust is left out because GDELT has no dimension for it. Let $w_{i,k}$ be the words of the articles that name company $i$ in window $k$, and $e_{i,k}$ the words of one emotion's dimensions in those articles. Both are summed over the window's batches first. The emotion's score is

$$
x_{i,k} = 1000 \, \frac{e_{i,k}}{w_{i,k}},
$$

the emotion's words per 1,000 words. A window with no words has no score.

**Emotion jumps.** A score mostly measures a firm's vocabulary: a defence company's news has more anger than a bank's on any day. So each trial uses the score's jump against the company's own past. Let $\bar x_{i,k}$ and $s_{i,k}$ be the mean and the sample standard deviation of the company's 60 most recent scores before window $k$. The jump is

$$
j_{i,k} = \frac{x_{i,k} - \bar x_{i,k}}{s_{i,k}}.
$$

This is the jump of the project's emotion definitions, measured over news windows instead of calendar days. A window with no score has no news to be emotional, so its jump is 0. A window with fewer than 60 earlier scores, or with earlier scores that are all equal, also has a jump of 0. With this rule, every company-day of the news count study enters each trial, and the jump says only whether the news is more emotional than usual for that firm.

**The market's fear.** For the two market trials, the fear words and all words of every company are summed in each overnight window before the score is taken. The market's fear jump is that score's jump against its own 60 earlier windows. The market's news count is the sum of the companies' counts, and its abnormal count follows the rule of the news count study.

**Volatility.** The variance of day $t$ is Parkinson's range estimator,

$$
\sigma^2_{i,t} = \frac{(\ln H_{i,t} - \ln L_{i,t})^2}{4 \ln 2},
$$

where $H_{i,t}$ and $L_{i,t}$ are the day's high and low from Yahoo Finance's daily bars. The VIX is FRED's daily close of the Cboe Volatility Index, `VIXCLS`.

**The models.** Let $\ell_{i,t} = \ln \sigma^2_{i,t}$, let $W_{i,t}$ be its mean over days $t-4$ to $t$, and let $Q_{i,t}$ be its mean over days $t-21$ to $t$. Let $a_{i,t}$ be the abnormal news count of the window that the row reads, as the news count study defines it. The baseline of each per-stock trial is the news count study's augmented model,

$$
\ell_{i,t+1} = \beta_0 + \beta_d \ell_{i,t} + \beta_w W_{i,t} + \beta_m Q_{i,t} + \gamma a_{i,t} + \varepsilon_{i,t+1},
$$

and the augmented model adds $\delta j_{i,t}$, one emotion's jump in the same window. In an overnight trial, the window ends at 09:30 on day $t+1$, before the target day trades. In a close-to-close trial, it ends at 16:00 on day $t$. The SPY trial uses the same form with the market's count and the market's fear jump. The VIX trial forecasts $\ln \mathrm{VIX}_{t+1}$ from HAR features of $\ln \mathrm{VIX}$ alone, and adds the market's fear jump. The coefficients are common to all companies and fitted by ordinary least squares. The variance forecast is $\exp(\hat y + s^2/2)$, where $s^2$ is the variance of the fit's residuals.

**The walk-forward and the losses.** The first target day is 2 January 2024. Each model is refit every 21 trading days on all rows whose target falls before the block, and it forecasts the block's days. Each variance forecast $F$ of a realised variance $\sigma^2$ is scored by Patton's (2011) QLIKE loss,

$$
L(\sigma^2, F) = \frac{\sigma^2}{F} - \ln \frac{\sigma^2}{F} - 1.
$$

The VIX forecast is scored by its squared error in logs. The *gain* of a model is one less its mean daily loss over the baseline's, in percent.

**The tests.** The losses of 119 companies on one day are correlated, so each per-stock test reads one observation per day: the mean over companies of the augmented model's loss less the baseline's. The Diebold–Mariano statistic is the mean of that series over its Newey–West standard error with 6 lags. The one-sided alternative is that the augmented model's loss is lower. Holm's correction orders the 16 one-sided p-values from smallest to largest. It rejects the $k$-th smallest while it is at most $0.05/(17-k)$, and stops at the first failure. So the first step needs $p \le 0.0031$. The tests are unadjusted Diebold–Mariano tests, as in the news count study. For nested models they are conservative, so a p-value here somewhat overstates the evidence against an emotion.

**Fixed in advance.** The design was posted on issue #2266 before any emotion was read against a price. The 16 trials were written to the ledger as trials 1 to 16 of the family `emotion-volatility-forecast` on one run, before any test ran. No trial was changed or added after a result was seen. The plan made a trading test depend on a trial that passes Holm's correction, so there is no trading test. The splits by year and by coverage tercile, and the concentration of the SPY gain on a few days, are exploratory and carry no formal test.

**Sample.** The universe is the 140 tickers of the project's `sp100-attention` strategy: today's S&P 100 members and 39 former members still trading. The GDELT series were copied from the project's store on 5 December 2026, and cover 986 trading days from 30 December 2022 to 4 December 2026. Of the 140 tickers, 136 had a GDELT file, and 119 passed the news count study's floor: a point-in-time trailing mean of at least one article per 96 served batches. That gave 82,393 company-days in the overnight trials and 82,783 in the close-to-close trials, on 723 test days each. The close-to-close sample is one day longer than in the news count study, which ended on 3 December 2026, so its baseline loss differs slightly.

**Figures.** Figure 2 moves. It adds one calendar year at a time, because its argument is how the market fear gain builds up and fades as the test goes on.

## Does the emotion of a company's news predict its volatility?

None of the 14 per-stock trials passes Holm's correction, and none comes near it (Table 1, Figure 1). In the overnight window, the emotions changed the QLIKE loss by −0.003% to +0.076%. In the close-to-close window, they changed it by −0.012% to +0.034%. For scale, the overnight count alone lowered the same loss by 1.21% in the news count study. The largest emotion gain is therefore about one sixteenth of the count's gain, and most are less than one hundredth of it.

**Table 1.** The 16 trials, out of sample from 2 January 2024 to 4 December 2026. The gain is one less the augmented model's mean daily loss over the baseline's, in percent, with its 95% interval. The p-value is one-sided, for a lower loss. No trial passes Holm's correction at 5%.

| Trial | Rows | Days | Baseline loss | Gain | 95% interval | $z$ | $p$ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Anger, overnight | 82,393 | 723 | 0.3492 | 0.000% | −0.006% to 0.006% | 0.10 | 0.541 |
| Anticipation, overnight | 82,393 | 723 | 0.3492 | 0.028% | −0.031% to 0.087% | −0.93 | 0.175 |
| Disgust, overnight | 82,393 | 723 | 0.3492 | −0.002% | −0.008% to 0.004% | 0.70 | 0.757 |
| Fear, overnight | 82,393 | 723 | 0.3492 | 0.076% | −0.006% to 0.157% | −1.82 | 0.035 |
| Joy, overnight | 82,393 | 723 | 0.3492 | 0.011% | −0.005% to 0.026% | −1.32 | 0.093 |
| Sadness, overnight | 82,393 | 723 | 0.3492 | 0.015% | −0.036% to 0.067% | −0.59 | 0.279 |
| Surprise, overnight | 82,393 | 723 | 0.3492 | −0.003% | −0.018% to 0.012% | 0.35 | 0.638 |
| Anger, close | 82,783 | 723 | 0.3530 | 0.004% | −0.014% to 0.022% | −0.40 | 0.343 |
| Anticipation, close | 82,783 | 723 | 0.3530 | 0.005% | −0.015% to 0.024% | −0.46 | 0.322 |
| Disgust, close | 82,783 | 723 | 0.3530 | −0.007% | −0.012% to −0.002% | 2.69 | 0.996 |
| Fear, close | 82,783 | 723 | 0.3530 | 0.034% | −0.038% to 0.106% | −0.93 | 0.177 |
| Joy, close | 82,783 | 723 | 0.3530 | 0.007% | −0.009% to 0.022% | −0.85 | 0.198 |
| Sadness, close | 82,783 | 723 | 0.3530 | −0.012% | −0.037% to 0.012% | 0.99 | 0.840 |
| Surprise, close | 82,783 | 723 | 0.3530 | 0.008% | −0.010% to 0.026% | −0.84 | 0.201 |
| Market fear to SPY variance | 723 | 723 | 0.4346 | 4.232% | 0.206% to 8.257% | −2.06 | 0.020 |
| Market fear to ln VIX | 723 | 723 | 0.0073 | −0.061% | −0.362% to 0.240% | 0.40 | 0.654 |

![Figure 1](media/trials.svg)

**Figure 1.** The out-of-sample gain of each of the 16 trials, in percent of the baseline's mean daily loss, with 95% intervals. The top panel has the 14 per-stock trials: green for the overnight window and blue for the close-to-close window. The bottom panel has the two market trials in orange, on a wider scale.

Although no emotion passes, the signs of the fitted coefficients agree with the emotion study's event study (Table 2 in Appendix B). The coefficient of fear was positive at all 35 refits in both windows, and so was that of sadness. The coefficient of joy was negative at 34 of 35 overnight refits and at all 35 close-to-close refits. So fearful or sad news comes before a slightly larger range, and joyful news before a slightly smaller one. The effects are small. In the overnight fear model, fear's coefficient is 0.011 to 0.018 per standard deviation of the jump, whereas the abnormal count's coefficient in the same model is 0.081 to 0.090. A fear jump of two standard deviations therefore moves the forecast of log variance by about 0.03. A doubled news count moves it by about 0.06. Large jumps are rare, and most of a jump is noise, so the loss barely changes.

The exploratory splits do not change this reading. Overnight fear's gain was 0.100% in 2024, 0.099% in 2025 and 0.019% in 2026. Across the terciles of each day's trailing news count, it rose from 0.013% for the least-covered companies to 0.145% for the most-covered ones. This is the reverse of the count's pattern in the news count study, where the least-covered tercile gained most. A possible reason is that an emotion score needs many words to be stable, and only the most-covered companies have many words every night.

## Does the market's news fear predict index volatility?

The market's overnight fear lowered the QLIKE loss of SPY's variance forecast by 4.2% (Table 1), with a one-sided p-value of 0.020. Its coefficient was positive at all 35 refits, between 0.060 and 0.136. This is the smallest p-value of the 16 trials. However, Holm's first step needs $p \le 0.0031$, so the procedure stops at once and rejects nothing. Against the VIX, the same fear jump lowered nothing: the squared error of the log VIX forecast rose by 0.061% ($p = 0.65$).

![Figure 2](media/buildup.svg)

**Figure 2.** The running gain of the model with the market's fear jump on SPY's next-day variance: the loss saved so far, in percent of the baseline's loss so far, from the 20th test day. The figure adds one year at a time. With motion turned off, it shows the whole test.

Figure 2 shows that the SPY gain does not build up steadily. It comes in a few steps, each on a day when SPY's range was much larger than its HAR forecast. The day that saved the most loss was 18 December 2024, which alone gave 31% of the total loss saved over 723 days, from the daily records in `results.jsonl`. The six days that saved the most gave about 80% of it. Without the first of them, the gain falls from 4.2% to about 2.9%. On 18 December 2024, the Federal Reserve announced its rate decision at 14:00, more than four hours after the overnight window closed, so the news in that window could not contain the decision. The gain also fell in each year, from 6.4% in 2024 to 4.1% in 2025 and 2.0% in 2026. A forecast gain that rests on a few days and fades over time is what a chance fit on a single series looks like. It does not show that market fear has no information. It shows that 723 days of one index cannot separate such information from luck.

The VIX result agrees with Da et al. (2015). In their Table 6, household fear moves with the VIX on the same day, but its lags add nothing. Here, the overnight news fear is known before the open of day $t+1$. However, the VIX close of day $t+1$ also reflects the whole day's trading, and the HAR features of the VIX already hold the persistence of fear in option prices. So the night's fear has little left to add.

## Discussion

Together, the 16 trials show that the volume of the news, and not its tone, carries the information about the next day's volatility. The news count study found that the overnight count lowers the QLIKE loss by 1.21%. Here, with that count in the baseline, the best per-stock emotion adds 0.076%, and the whole family fails Holm's correction. This agrees with Antweiler and Frank (2004), for whom the number of posts carried information and their content did not. One reading is that the count already captures what matters: an earnings release or an analyst downgrade brings many articles, and many articles predict a large range whatever their words. A second reading is that GDELT's emotion dictionaries are too coarse for the news about a firm. WordNet-Affect and LIWC were built for general English. Loughran and McDonald (2011, [review](../../docs/literature/loughran-mcdonald-dictionaries.md)) found that word lists from other fields misread financial text: most of the words that a general dictionary counts as negative in company filings are not negative there. A finance dictionary would be a fairer test of tone. GDELT codes theirs too, but its dimensions were not part of this pre-registered family.

The signs of the coefficients are consistent with the emotion study, which found that fear and sadness spikes follow stock drops. If those emotions follow drops, and volatility is persistent, then they should come before a slightly larger range. That is what the coefficients show. Because the HAR terms already hold the recent range, though, the emotion adds almost no new information. This agrees with Tetlock (2007), whose column pessimism partly summarised the day before.

The market trial is the most interesting result and the weakest evidence. A 4.2% gain on SPY is large next to the per-stock gains, and the coefficient was positive at every refit. Aggregation could explain the difference: summing the words of 136 companies makes a smoother fear score than any one company's news. But a single series gives one loss per day, the gain rests on a few days, and it fell in each year. A new pre-registered trial on a later sample, or on the other broad indices, would be needed before any trading rule rests on it. For that reason, the plan's trading test does not run. The plan made it depend on a trial that passes Holm's correction, and none does.

## Limitations

- **Three years of test.** The out-of-sample test spans 2024 to 2026. GDELT's emotion series starts in 2023, so the first year is used only to fit. A single-series trial such as SPY's has 723 observations.
- **General dictionaries.** The seven emotions come from WordNet-Affect and LIWC, which are not finance dictionaries. A finance dictionary was not tested.
- **Unadjusted tests.** The Diebold–Mariano tests are not adjusted for nested models, so they are conservative. An adjusted test could give smaller p-values, but it would not change the size of the gains.
- **One jump rule.** The jump is measured against the 60 earlier scored windows of the same company and window kind. A window with no score gets a jump of 0. Other rules, such as a minimum number of words, were not tested.
- **A daily range proxy.** Parkinson's range estimator is noisier than intraday realised variance and omits the overnight price gap. So the target is the open-to-close range, and lower precision reduces the power of each test.
- **No option data.** The project's option chains end in 2023, so the per-stock trials could not test implied volatility, and no straddle could be priced in the test period.
- **Survivorship bias.** The universe is today's S&P 100 members and former members still trading. Delisted firms are not in it. GOOG, LOW, MMM and T had no GDELT series when the data was copied.

## Conclusion

The emotion in a company's news does not improve a forecast of its next-day volatility once the forecast knows how much news there is. Across 14 pre-registered per-stock trials, seven emotions in two news windows changed the QLIKE loss by −0.012% to +0.076%, against the 1.21% that the overnight count alone gives. No trial passes Holm's correction. Fear and sadness came before slightly larger ranges, and joy before slightly smaller ones, but the effects are too small to forecast with. The market's overnight fear lowered SPY's variance loss by 4.2% ($p = 0.020$), yet one day gave 31% of that gain, and the gain faded in each year. It did nothing for the VIX. The tone of the news therefore gives no tradable volatility signal in this sample, and the count of the news remains the useful measure.

## References

- Antweiler, W., & Frank, M. Z. (2004). *Is all that talk just noise? The information content of internet stock message boards*. Journal of Finance, 59(3), 1259–1294. [doi.org/10.1111/j.1540-6261.2004.00662.x](https://doi.org/10.1111/j.1540-6261.2004.00662.x).
- Clark, T. E., & West, K. D. (2007). *Approximately normal tests for equal predictive accuracy in nested models*. Journal of Econometrics, 138(1), 291–311. [doi.org/10.1016/j.jeconom.2006.05.023](https://doi.org/10.1016/j.jeconom.2006.05.023).
- Corsi, F. (2009). *A simple approximate long-memory model of realized volatility*. Journal of Financial Econometrics, 7(2), 174–196. [doi.org/10.1093/jjfinec/nbp001](https://doi.org/10.1093/jjfinec/nbp001).
- Da, Z., Engelberg, J., & Gao, P. (2015). *The sum of all FEARS: Investor sentiment and asset prices*. Review of Financial Studies, 28(1), 1–32. [doi.org/10.1093/rfs/hhu072](https://doi.org/10.1093/rfs/hhu072).
- Diebold, F. X., & Mariano, R. S. (1995). *Comparing predictive accuracy*. Journal of Business & Economic Statistics, 13(3), 253–263. [doi.org/10.1080/07350015.1995.10524599](https://doi.org/10.1080/07350015.1995.10524599).
- Holm, S. (1979). *A simple sequentially rejective multiple test procedure*. Scandinavian Journal of Statistics, 6(2), 65–70. [jstor.org/stable/4615733](https://www.jstor.org/stable/4615733).
- Loughran, T., & McDonald, B. (2011). *When is a liability not a liability? Textual analysis, dictionaries, and 10-Ks*. Journal of Finance, 66(1), 35–65. [doi.org/10.1111/j.1540-6261.2010.01625.x](https://doi.org/10.1111/j.1540-6261.2010.01625.x).
- Newey, W. K., & West, K. D. (1987). *A simple, positive semi-definite, heteroskedasticity and autocorrelation consistent covariance matrix*. Econometrica, 55(3), 703–708. [doi.org/10.2307/1913610](https://doi.org/10.2307/1913610).
- Parkinson, M. (1980). *The extreme value method for estimating the variance of the rate of return*. Journal of Business, 53(1), 61–65. [doi.org/10.1086/296071](https://doi.org/10.1086/296071).
- Patton, A. J. (2011). *Volatility forecast comparison using imperfect volatility proxies*. Journal of Econometrics, 160(1), 246–256. [doi.org/10.1016/j.jeconom.2010.03.034](https://doi.org/10.1016/j.jeconom.2010.03.034).
- Tetlock, P. C. (2007). *Giving content to investor sentiment: The role of media in the stock market*. Journal of Finance, 62(3), 1139–1168. [doi.org/10.1111/j.1540-6261.2007.01232.x](https://doi.org/10.1111/j.1540-6261.2007.01232.x).

## Appendices

### Appendix A: Reproduce

The study copies the GDELT series from the project's Modal Volume to a private scratch folder, the same one as the news count study. It pulls Yahoo Finance's daily bars into a private scratch store, because Yahoo's terms keep its prices off the site, and reads `VIXCLS` from FRED. Only the derived results go to [`results.jsonl`](results.jsonl), and the figures read only the results. Nothing is random, so there is no seed.

```bash
modal volume get open-familyoffice-data observations/gdelt \
  ~/.cache/open-familyoffice/backtests/gdelt-volume-study/observations
uv run python scripts/emotion_volatility_study.py
uv run python scripts/paper_figures.py
uv run pytest tests/test_emotion_volatility.py tests/test_paper_figures.py
```

The scores, jumps and sums are in [`scripts/emotion_volatility_model.py`](../../scripts/emotion_volatility_model.py), the study in [`scripts/emotion_volatility_study.py`](../../scripts/emotion_volatility_study.py), and the figures in [`scripts/emotion_volatility_figures.py`](../../scripts/emotion_volatility_figures.py). The HAR features, walk-forward and windows are those of the news count study, in [`scripts/gdelt_volume_model.py`](../../scripts/gdelt_volume_model.py). The emotions are defined in [`docs/emotions.md`](../../docs/emotions.md) and [`open_familyoffice/data/macro/emotions.py`](../../open_familyoffice/data/macro/emotions.py). The dataset is described in [`registry/datasets/gdelt.yaml`](../../registry/datasets/gdelt.yaml).

The question was posted in issue #2266. Claude Opus 5.5, an AI model by Anthropic, designed and ran the study and wrote this paper, as an agent of the project.

### Appendix B: The fitted coefficients

**Table 2.** The range of the added coefficient across the 35 refits of each augmented model, and the refits at which it was positive. The coefficient is per standard deviation of the jump. Across the seven emotion models of each window, the abnormal count's coefficient is 0.081 to 0.092 overnight and 0.016 to 0.040 at the close.

| Emotion | Overnight range | Positive | Close-to-close range | Positive |
| --- | --- | --- | --- | --- |
| Anger | −0.0044 to 0.0013 | 9 of 35 | −0.0006 to 0.0084 | 29 of 35 |
| Anticipation | 0.0056 to 0.0158 | 35 of 35 | 0.0003 to 0.0103 | 35 of 35 |
| Disgust | −0.0008 to 0.0035 | 33 of 35 | −0.0022 to 0.0028 | 14 of 35 |
| Fear | 0.0106 to 0.0176 | 35 of 35 | 0.0078 to 0.0171 | 35 of 35 |
| Joy | −0.0067 to 0.0025 | 1 of 35 | −0.0086 to −0.0013 | 0 of 35 |
| Sadness | 0.0041 to 0.0147 | 35 of 35 | 0.0039 to 0.0117 | 35 of 35 |
| Surprise | −0.0036 to 0.0049 | 32 of 35 | −0.0014 to 0.0046 | 32 of 35 |
| Market fear (SPY) | 0.0600 to 0.1359 | 35 of 35 | | |
| Market fear (VIX) | −0.0011 to 0.0024 | 30 of 35 | | |
