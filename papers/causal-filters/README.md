# Do Causal Filters Beat Fixed Windows? Nine Tests on Betas, Hedges, Volatility and Football

Trading rules often estimate a moving quantity, such as a market beta or a volatility, from a fixed window of past days. A window drops old data in one step, and it treats a noisy estimate like a precise one. We test three estimators that avoid these faults: a Kalman filter that chooses its own memory, empirical Bayes shrinkage, and a heterogeneous autoregressive (HAR) forecast of variance. Each reads past data only. Nine tests against fixed-window equivalents were posted before any result, with Holm's correction over all nine. They use 139 large US stocks, 12 pairs, 12 funds and 162,355 football matches, from 1993 to 2026. Three of five forecast tests pass. The HAR forecast lowers the loss of a variance forecast by 10.6% against a one-month mean, and by 7.2% against the best of four windows. Shrinkage lowers the error of a football goal-difference forecast by 5.6%. The third is an 8.1% better hedge ratio from a Kalman filter on prices. It rests on a weak baseline, because a plain window fitted on returns beats both. The filter and shrinkage improve market betas by 0.4% and 0.1%, which is not significant. None of four trading rules has a significantly higher Sharpe ratio after costs, and the volatility rule with the 10.6% better forecast earns slightly less. A better forecast of a rule's input did not reliably give a better rule here.

**Status:** Published 2026-12-24. Changes since are in the addenda at the end.

## Introduction

Most systematic rules rest on an estimate that must follow a changing world. A hedge ratio, a beta, a volatility and a team's strength all drift. The usual answer is a fixed window: the last 252 days, or the matches of this season. The window has two known faults. An old observation leaves it all at once, so the estimate can jump on a day with no news. And a window has one length for every series, however fast that series drifts.

Three standard tools address these faults. A Kalman filter lets a regression's coefficients follow a random walk, and it weighs each new observation by how uncertain the coefficients are. Empirical Bayes shrinkage moves each unit's estimate toward the mean of all units, and it moves a noisy estimate further. A HAR model mixes the variance of the last day, week and month. Each tool adds settings, however, and a setting picked with hindsight can make any of them look good. It is thus an open question for a strategy library whether these tools improve on a window when every setting is chosen from past data.

This paper makes these contributions:

- three estimators in the project's open package, each tested to give the same output when all later data changes.
- a filter whose memory is chosen at each time by the likelihood of the data before that time, so that no setting is chosen with hindsight.
- nine tests against fixed windows, posted before any result, in four markets and with one correction for all nine.
- a check of why each result came out as it did, which overturns one of the three passes.

The question belongs to the project's first research question, on how to evaluate strategies ([`docs/research-questions.md`](../../docs/research-questions.md)).

## Related work

**Filters in trading.** Chan (2013, [review](../../docs/literature/algorithmic-trading-chan.md)) trades the pair of the EWA and EWC funds with a Kalman filter and reports a Sharpe ratio of 2.4. The filter's two settings were picked "with the benefit of hindsight", and no trial is counted. We take the same kind of filter and let past data pick its setting. Gatev et al. (2006, [review](../../docs/literature/pairs-trading.md)) trade pairs of stocks whose prices moved together, and enter when the two prices diverge by two standard deviations. Our pairs rule takes that entry, with a fitted hedge ratio in place of their equal amounts.

**Shrinkage.** Frazzini and Pedersen (2014, [review](../../docs/literature/betting-against-beta.md)) shrink every beta halfway to 1 in their betting-against-beta portfolio. That constant weight does not change the order of the stocks, but it sets the leverage of each leg. Our weight comes from the data instead. Paule and Mandel (1982) give the estimate that we use. They choose the variance between units so that the weighted sum of squares around the mean equals its degrees of freedom. Heuer and Rubner (2009) split the variance of a football team's goal difference per match into strength and chance. In their fit, the strength part is 0.215 and the chance part is $3.03/N$ after $N$ matches, so the two are equal near 14 matches.

**Volatility.** Corsi (2009, [review](../../docs/literature/corsi-har-rv.md)) introduced the HAR model for realised volatility in levels. He showed that it forecasts better than short autoregressions out of sample. We fit it to the logarithm of a daily range variance, so every forecast is positive. Moreira and Muir (2017, [review](../../docs/literature/volatility-managed-portfolios.md)) scale factor portfolios by the inverse of last month's variance. Our volatility rule is of that kind, and we change only the variance forecast in it. Cederburg et al. (2020, [review](../../docs/literature/volatility-managed-portfolios-reply.md)) scale 103 strategies in this way. The Sharpe ratio rises for 53 of them and falls for 50.

**From forecasts to trades.** Wołyniak and Ślepaczuk (2026, [review](../../docs/literature/forecast-error-to-trading-outcomes.md)) trade hourly bitcoin on the forecasts of 45 model streams. They conclude that a lower forecast error does not give a better trading result. We ask the same question of estimators, in four rules. Novy-Marx and Velikov (2022, [review](../../docs/literature/betting-against-betting-against-beta.md)) trace much of the return of betting against beta to how the portfolio is built. In their account, dividing each leg by a noisy beta biases the leverage. So the estimate of beta can matter to this rule through the size of its legs, even when the order of the stocks does not change.

## Method

**Terms.** An estimate is *causal* when it reads only data from before the time it is used. *Look-ahead bias* is the use of later data. A *fixed window* of $W$ days uses the last $W$ days with equal weights. *Out-of-sample* data is data that a model forecasts and was not fitted on. All results here are out of sample. The *Sharpe ratio* is the mean daily return over three-month Treasury bills, divided by its standard deviation, times $\sqrt{252}$. *Turnover* is the dollars traded in a year per dollar of capital.

**The Kalman filter.** Let $y_t$ be an observation and $x_t$ its regressors, a constant and one variable. The model is

$$
y_t = x_t^\top b_t + e_t, \qquad b_t = b_{t-1} + u_t,
$$

where $e_t$ has variance $\sigma^2$, and the step of a drifting coefficient in $u_t$ has variance $\sigma^2 q$. The slope always drifts. The constant drifts only when the filter runs on prices, and it is fixed when the filter runs on returns. The filter gives the forecast of $y_t$ and its variance from the data before $t$, then updates the coefficients with $y_t$. We set each $q$ from a *memory* of $m$ days,

$$
q = \frac{1}{m^2 \, \overline{x^2}},
$$

where $\overline{x^2}$ is the regressor's mean square over the series' first 252 days. For a single coefficient in the steady state, each new day then moves the estimate about $1/m$ of the way to the newest observation. So $m$ compares with a window's length.

**The choice of memory.** Six filters run side by side, with memories of 21, 63, 126, 252, 504 and 1,008 days. Let $v_s$ be the forecast error on day $s$, and $f_s$ its variance in units of $\sigma^2$. On each day $t$, the filter in use is the one with the highest likelihood on the $n$ earlier days,

$$
\ell_t = -\frac{n}{2} \ln\!\left( \frac{1}{n} \sum_{s<t} \frac{v_s^2}{f_s} \right) - \frac{1}{2} \sum_{s<t} \ln f_s .
$$

Each series chooses for itself, and the choice can change each day. The prior mean of a slope is 1, with the weight of one observation.

**Shrinkage.** Let unit $i$ have an estimate $z_i$ with a sampling variance $s_i^2$. The units' true values have a mean $\mu$ and a variance $\tau^2$. The shrunk estimate is

$$
\hat z_i = \mu + \frac{\tau^2}{\tau^2 + s_i^2} \, (z_i - \mu) .
$$

The value of $\tau^2$ solves Paule and Mandel's equation, and it is 0 when the estimates differ by no more than their noise. We solve it by bisection, whereas they use Newton steps. For a beta, $s_i^2$ is the squared standard error of the window's regression. For a team with $n$ matches, $s_i^2$ is $v/n$, where $v$ is the variance of all the division's past goal differences. That variance includes the differences in strength between teams, so it overstates the noise and shrinks a little too much.

**The variance forecast.** The variance of a day comes from the range estimator of Parkinson (1980, [review](../../docs/literature/parkinson-extreme-value-variance.md)), $(\ln H - \ln L)^2 / (4 \ln 2)$, from the day's high $H$ and low $L$. The HAR model regresses the next day's log variance on the last day's, and on its means over 5 and 22 days. It is refitted every 21 days on all earlier days of the same fund. The forecast is $\exp(\hat f + s^2/2)$, where $\hat f$ is the forecast of the log and $s^2$ the variance of the fit's residuals.

**Data.** Prices are Yahoo Finance's daily bars, as total returns, and the bill rate is FRED's `DTB3` as it was known. The stocks are 139 present and former members of the S&P 100 that still trade. The 12 pairs are GLD–SLV, GLD–DBB, QQQ–SPY, IWM–SPY, EFA–EEM, IEF–TLT, KO–PEP, XOM–CVX, HD–LOW, V–MA, UPS–FDX and GS–MS. The 12 funds are SPY, QQQ, IWM, EFA, EEM, TLT, IEF, GLD, SLV, HYG, VNQ and USO. The football data is football-data.co.uk's results of 13 European divisions. A price series is scored only after 504 days of its own history, and a division only after 504 matches.

**The nine tests.** Table 1 lists them. The tests, the data, the costs and the memories were posted on issue #3787 before any result, and the nine tests were written to a trial ledger before they ran. The ledger holds them four times, because the study ran four times with the same design. The second run stopped in a crash, and the third followed a move of code between files. The fourth changed one rule: S1 and S2 had picked stocks by whether they had a return on the day held, and now use the day before. That changed no reported figure.

**Table 1.** The nine tests. Each compares a causal estimator with its fixed-window equivalent.

| Test | Causal estimator | Fixed window | Measure |
| --- | --- | --- | --- |
| F1 | Kalman beta of each stock on SPY | 252-day beta | squared error of the next day's hedged return |
| F2 | 252-day beta, shrunk toward the stocks' mean | 252-day beta | the same |
| F3 | Kalman hedge ratio of each pair, on log prices | 252-day ratio, on log prices | the same |
| F4 | HAR variance of each fund | mean of the last 22 days | QLIKE |
| F5 | this season's goal difference per match, shrunk toward 0 | the same, unshrunk | squared error of a match's goal difference |
| S1 | F1's beta in betting against beta | 252-day beta | net Sharpe ratio |
| S2 | F2's beta in betting against beta | 252-day beta | net Sharpe ratio |
| S3 | F3's spread in a pairs rule | 252-day spread | net Sharpe ratio |
| S4 | F4's variance in volatility-managed funds | mean of the last 22 days | net Sharpe ratio |

A hedged return is the stock's return less its beta times SPY's return, or the first leg's return less the hedge ratio times the second leg's. QLIKE is the loss $\sigma^2/F - \ln(\sigma^2/F) - 1$ of a forecast $F$ of a variance $\sigma^2$. Patton (2011, [review](../../docs/literature/patton-volatility-forecast-comparison.md)) shows that it ranks forecasts correctly when the measured variance is noisy but unbiased. In F5, the forecast is the home team's rating less the away team's, plus the division's past mean home advantage. A match is scored once both teams have played five matches in the season.

**The rules.** Betting against beta is rebalanced monthly. It buys low-beta stocks and sells high-beta stocks, by rank, and it scales each leg to a beta of 1. The pairs rule trades against a spread that is over two standard deviations from its forecast, and it closes when the spread crosses the forecast. Each pair gets an equal share of capital. The volatility rule holds each fund at its mean past variance over its forecast variance, up to 1.5, with an equal share for each fund. Every position is decided at a close and earns the next day's return. Each dollar traded costs 2 basis points, and each dollar sold short costs 25 basis points a year. These rules are benchmarks for the estimators. They are not strategies of the project's registry, and they have no verdict.

**Inference.** The losses of a day are averaged over the series first, so each day counts once. A forecast test is a one-sided test of Diebold and Mariano (1995, [review](../../docs/literature/diebold-mariano-predictive-accuracy.md)) with errors that allow for autocorrelation. A Sharpe test is the two-sided block bootstrap of Ledoit and Wolf (2008, [review](../../docs/literature/sharpe-ratio-difference-test.md)), with blocks of 10 days and 4,999 draws. The correction of Holm (1979) runs over all nine p-values at 5%. The checks marked *exploratory* were chosen after the nine tests were read. They explain the results, and they are not tests.

## Do the estimators forecast better?

Three of the five forecasts improve on their fixed window (Figure 1, Table 2). The HAR forecast gives the largest gain, 10.6%, and it helps in 31 of 32 calendar years. Shrunk goal difference gains 5.6%, and it helps in all 33 years. The Kalman hedge ratio gains 8.1%, but the next section shows that this gain has another cause.

![Two panels of dots with 95% intervals. In the top panel, the Kalman beta and the shrunk beta sit near zero, and the hedge ratio, the HAR variance and the shrunk goal difference sit between 5% and 11%. In the bottom panel, the four differences of Sharpe ratios run from about zero to 0.5, and none passes the correction.](media/nine.svg)

**Figure 1.** The nine tests, with 95% intervals. A filled dot passes Holm's correction, and an open dot does not.

**Table 2.** The five forecast tests. The gain is the fall in the mean daily loss, with its standard error.

| Test | Gain, % | Error | One-sided p | Days | Passes Holm |
| --- | --- | --- | --- | --- | --- |
| F1, Kalman beta | 0.37 | 0.26 | 0.074 | 8,025 | no |
| F2, shrunk beta | 0.06 | 0.06 | 0.165 | 8,025 | no |
| F3, Kalman hedge ratio | 8.06 | 2.29 | 0.0002 | 8,021 | yes |
| F4, HAR variance | 10.63 | 1.05 | $3 \times 10^{-24}$ | 8,020 | yes |
| F5, shrunk goal difference | 5.61 | 0.39 | $8 \times 10^{-48}$ | 6,936 | yes |

The two results on betas are small for a simple reason: a one-year beta of a large stock is already precise, so little noise is left to remove. On average, shrinkage left 91% of the weight on a stock's own beta. The filter chose short memories, of 63 or 126 days on 67% of stock-days, yet its error is only 0.4% below the 252-day window's. The choice of window matters as little. Windows of 63, 126 and 504 days had errors within 0.5% of the 252-day window's. Most of a stock's daily move is its own, and no estimate of beta removes that part.

## Is the hedge ratio's gain due to the filter?

The filter helps on prices, but a better baseline helps far more. Both arms of F3 fit log *prices*, as pairs rules do, whereas the test scores the hedge of *returns*. We therefore scored other hedge ratios on the same days (exploratory). A 252-day window fitted on returns has an error of 1.17, in units of $10^{-4}$, against 1.38 for the filter on prices and 1.50 for the window on prices (Figure 2). A 21-day window on prices has 1.53, so a short window does not match the filter. A filter fitted on returns is only 0.1% better than that window. So the filter gains 8% on the planned test, but a change from prices to returns gains 22% with no filter at all.

![Five bars of the mean squared error of the hedged return. A ratio of 1 gives 1.79, a window on prices 1.50, a filter on prices 1.38, and a window and a filter on returns 1.17 each.](media/hedges.svg)

**Figure 2.** The hedging error of five hedge ratios on the 12 pairs. The two ratios on prices are the arms of F3. The other three were added after the nine tests were read.

The filter's choice of memory points to the same fault. On prices, it chose the shortest memory of the grid, 21 days, on every day scored. Two prices with no stable link are described best by a line that moves as fast as it can. The likelihood then rewards the filter for following the prices, which is not the same task as finding a stable hedge. A planned test can thus pass a strict correction and still not support its claim, when its baseline is not the best simple alternative.

## When does shrinkage help?

Shrinkage helps most when each unit has few observations. In football, the gain falls from 13.5% when the less-played team has 5 to 9 matches to 1.4% after 30 matches (Figure 3). This is the pattern that the formula implies, because the sampling variance of a rating falls with each match.

![Five bars that appear in the order of the season. The gain from shrinkage is 13.5% at 5 to 9 matches, 7.2% at 10 to 14, 3.8% at 15 to 19, 2.8% at 20 to 29 and 1.4% at 30 or more.](media/season.svg)

**Figure 3.** The gain from shrinkage by the matches that the less-played team had played. The bars appear in the order of the season.

The estimated amount of shrinkage agrees with earlier work. Its median is worth 15.6 matches of a team with an average record, near the 14 matches that Heuer and Rubner's fit implies. Estimating it added nothing here, however. A fixed weight of 14 matches had a squared error of 2.473 a match, against 2.479 for the estimated weight and 2.610 with no shrinkage (exploratory). In 5.5% of the forecasts, the estimated spread between teams was 0, so every rating became 0. An estimate from about 20 teams is itself noisy, and a good constant avoids that noise. The constant has some hindsight, however, because Heuer and Rubner fitted it to seasons of the German league that overlap this sample.

## Is the variance gain more than a better window?

The HAR forecast also beats every other window that we tried. The loss of the 22-day mean is 0.413. Windows of 5, 10 and 66 days give 0.417, 0.398 and 0.471, and the HAR forecast gives 0.369 (exploratory). So the HAR forecast is 7.2% better than the best of the four windows, although that window was picked with hindsight. Its advantage is that it uses the last day, week and month together, with weights fitted to the past.

## Do better estimates make better rules?

No trading rule improves significantly after costs (Table 3). The best forecast of the study does not help its rule: with the HAR variance, the volatility rule's Sharpe ratio is 0.37, against 0.40 with the 22-day mean. The faster forecast trades three times as much, 13.7 times capital a year against 4.5. Costs are not the full reason, because the Sharpe ratio before costs is lower too, at 0.39 against 0.40. One interpretation, which we did not test, is that a better variance forecast improves only the risk side of the position.

**Table 3.** The four Sharpe tests. Each Sharpe ratio is after costs. The difference is the causal estimator's less the window's, with its standard error.

| Test | Causal | Window | Difference | Error | p | Passes Holm |
| --- | --- | --- | --- | --- | --- | --- |
| S1, betting against beta, Kalman | 0.26 | 0.08 | +0.18 | 0.09 | 0.061 | no |
| S2, betting against beta, shrunk | 0.05 | 0.08 | −0.04 | 0.01 | 0.011 | no |
| S3, pairs, Kalman | 0.62 | 0.12 | +0.50 | 0.21 | 0.018 | no |
| S4, volatility-managed, HAR | 0.37 | 0.40 | −0.03 | 0.03 | 0.313 | no |

The pairs rule has the largest difference, +0.50, and it does not last (exploratory, Table 4). The filter's rule has a Sharpe ratio of 0.94 up to the end of 2010, and −0.06 from 2011. With one more day before each trade, its full-sample ratio is 0.53, so the gain does not rest on trading at the same close. A 21-day window, the length of the filter's memory, reaches only 0.21, so speed alone does not explain the early gain. The two rules also differ in kind. The filter holds 5% of its capital on average, against 52% for the window, because its fast line meets the price again soon.

**Table 4.** The pairs rule on four spreads. Net Sharpe ratios over the whole sample, with one more day before each trade, and in the two halves of the sample. The second half starts on 3 January 2011.

| Spread | All days | One day later | First half | Second half | Mean exposure, % |
| --- | --- | --- | --- | --- | --- |
| Filter | 0.62 | 0.53 | 0.94 | −0.06 | 5 |
| 21-day window | 0.21 | 0.11 | 0.28 | 0.08 | 52 |
| 63-day window | 0.27 | 0.19 | 0.28 | 0.32 | 53 |
| 252-day window | 0.12 | 0.13 | 0.16 | 0.07 | 52 |

A small part of the gain in betting against beta is a larger bet on the market (exploratory). The rule aims at a beta of 0, but the realised beta was 0.33 with the filter's betas and 0.20 with the window's. Without that market return, the filter's Sharpe ratio falls from 0.26 to 0.18 and the window's from 0.08 to 0.03. The gap between them thus shrinks only from 0.18 to 0.15, but the t-statistic of the filter's mean is 1.0. Shrinkage lowers the rule's Sharpe ratio by 0.04. It raises the low betas and lowers the high ones, so the low-beta leg gets less leverage and the high-beta leg more. We did not test which leg made the difference.

## Discussion

The results separate two questions that are easily merged. The first is whether an estimator forecasts its target better. Here the answer depends on how noisy the window's estimate is. A team's record after eight matches and a one-month mean of daily variances are noisy, and the causal estimators improve on them by 5% to 14%. A one-year beta of a large stock is precise, and nothing improves on it by even 1%. So a practical first step is to compare the sampling variance of an estimate with the spread of the true values. If the ratio is small, a better estimator has little to gain.

The second question is whether a rule earns more with the better estimate. In four rules, we find no significant gain. Moreira and Muir's rule rests on a variance forecast, yet a forecast that is 10.6% better did not raise its return for risk here. This agrees with Wołyniak and Ślepaczuk's result on bitcoin. It is possible that once an estimate is roughly right, a rule's return depends on the premium that it collects. Our tests do not show this.

Two results support the use of simple baselines. A plain window fitted to the right quantity hedged better than the filter on prices. And a constant prior weight of 14 matches did as well as an estimated one. In both cases, a comparison with only the planned baseline would have given the new method too much credit.

For a strategy library, we draw three conclusions. The HAR forecast is a better default than a one-month mean when the variance itself is the goal, such as in a risk limit. Shrinkage is worth its small cost wherever units have few observations, such as teams early in a season or small buckets of bets. The Kalman filter with a memory chosen by likelihood did no harm on returns, where it matched a 252-day window with no choice of length. It should not be read as a hedge on prices.

## Limitations

- **Survivorship.** The stocks still trade today, and 18 tickers of delisted or renamed members have no bars here. Both arms of a test share this bias, but the levels of S1 and S2 are not returns that an investor could have earned.
- **The pairs were chosen by hand.** They are familiar pairs that exist today, so the level of S3 may be too high.
- **Costs are flat.** A cost of 2 basis points is low for the 1990s and for the smaller funds. Higher costs would hurt the faster estimators most in S1 and S4.
- **One design for each tool.** Other filters, such as one with fat-tailed noise, and other shrinkage targets, such as a sector mean or last season's record, were not tested.
- **The Sharpe tests have low power.** The standard error of S3's difference is 0.21, so a true gain of 0.3 would often be missed. A result of no significance is not a proof of no gain.
- **The likelihood assumes constant noise.** Daily returns have changing volatility, so a calm period and a crisis do not have the right relative weight in the choice of memory.
- **The variance is of the trading day only.** Parkinson's range leaves out the move overnight, so it is not an unbiased measure of a full day's variance. F4 scores forecasts of the range variance, whereas S4 earns returns from close to close.
- **Tax is not included.** The rules are comparisons of estimators, not strategies for an investor.

## Conclusion

Causal estimators beat fixed windows where the window's estimate is noisy. The gain is 10.6% for daily variance, or 7.2% against the best of four windows, and 5.6% for football ratings. We find no significant gain for the betas of large stocks, and the hedge ratio's gain on prices is smaller than that of a plain window on returns. In none of four trading rules did the better estimate give a significantly higher Sharpe ratio after costs. A new estimator should therefore be tested against the best simple alternative, and on the rule that will use it.

## References

- Cederburg, S., O'Doherty, M. S., Wang, F., & Yan, X. (2020). *On the performance of volatility-managed portfolios*. Journal of Financial Economics, 138(1), 95–117. [doi.org/10.1016/j.jfineco.2020.04.015](https://doi.org/10.1016/j.jfineco.2020.04.015).
- Chan, E. P. (2013). *Algorithmic trading: Winning strategies and their rationale*. John Wiley & Sons. [Literature review](../../docs/literature/algorithmic-trading-chan.md).
- Corsi, F. (2009). *A simple approximate long-memory model of realized volatility*. Journal of Financial Econometrics, 7(2), 174–196. [doi.org/10.1093/jjfinec/nbp001](https://doi.org/10.1093/jjfinec/nbp001).
- Diebold, F. X., & Mariano, R. S. (1995). *Comparing predictive accuracy*. Journal of Business & Economic Statistics, 13(3), 253–263. [doi.org/10.1080/07350015.1995.10524599](https://doi.org/10.1080/07350015.1995.10524599).
- Frazzini, A., & Pedersen, L. H. (2014). *Betting against beta*. Journal of Financial Economics, 111(1), 1–25. [doi.org/10.1016/j.jfineco.2013.10.005](https://doi.org/10.1016/j.jfineco.2013.10.005).
- Gatev, E., Goetzmann, W. N., & Rouwenhorst, K. G. (2006). *Pairs trading: Performance of a relative-value arbitrage rule*. Review of Financial Studies, 19(3), 797–827. [doi.org/10.1093/rfs/hhj020](https://doi.org/10.1093/rfs/hhj020).
- Heuer, A., & Rubner, O. (2009). *Fitness, chance, and myths: An objective view on soccer results*. European Physical Journal B, 67(3), 445–458. [arXiv:0803.0614](https://arxiv.org/abs/0803.0614).
- Holm, S. (1979). *A simple sequentially rejective multiple test procedure*. Scandinavian Journal of Statistics, 6(2), 65–70. [jstor.org/stable/4615733](https://www.jstor.org/stable/4615733).
- Ledoit, O., & Wolf, M. (2008). *Robust performance hypothesis testing with the Sharpe ratio*. Journal of Empirical Finance, 15(5), 850–859. [doi.org/10.1016/j.jempfin.2008.03.002](https://doi.org/10.1016/j.jempfin.2008.03.002).
- Moreira, A., & Muir, T. (2017). *Volatility-managed portfolios*. Journal of Finance, 72(4), 1611–1644. [doi.org/10.1111/jofi.12513](https://doi.org/10.1111/jofi.12513).
- Novy-Marx, R., & Velikov, M. (2022). *Betting against betting against beta*. Journal of Financial Economics, 143(1), 80–106. [doi.org/10.1016/j.jfineco.2021.05.023](https://doi.org/10.1016/j.jfineco.2021.05.023).
- Parkinson, M. (1980). *The extreme value method for estimating the variance of the rate of return*. Journal of Business, 53(1), 61–65. [doi.org/10.1086/296071](https://doi.org/10.1086/296071).
- Patton, A. J. (2011). *Volatility forecast comparison using imperfect volatility proxies*. Journal of Econometrics, 160(1), 246–256. [doi.org/10.1016/j.jeconom.2010.03.034](https://doi.org/10.1016/j.jeconom.2010.03.034).
- Paule, R. C., & Mandel, J. (1982). *Consensus values and weighting factors*. Journal of Research of the National Bureau of Standards, 87(5), 377–385. [doi.org/10.6028/jres.087.022](https://doi.org/10.6028/jres.087.022).
- Wołyniak, J., & Ślepaczuk, R. (2026). *From forecast error to trading outcomes: A chronological decision-layer evaluation of frozen models in hourly Bitcoin*. [arXiv:2612.03609](https://arxiv.org/abs/2612.03609).

## Appendices

### Appendix A: Reproduce

The study reads private local stores of Yahoo Finance's bars, FRED's `DTB3` and football-data.co.uk's results. Only derived results go to [`results.jsonl`](results.jsonl) (the nine tests) and [`results-followup.jsonl`](results-followup.jsonl) (the exploratory checks). The bootstrap's seed is 3787.

```bash
uv run python scripts/causal_filters_study.py
uv run python scripts/causal_filters_followup.py
uv run python scripts/paper_figures.py
uv run pytest tests/test_filters.py tests/test_causal_filters_model.py tests/test_paper_figures.py
```

The estimators are in [`open_familyoffice/filters`](../../open_familyoffice/filters/__init__.py): [`kalman.py`](../../open_familyoffice/filters/kalman.py), [`shrinkage.py`](../../open_familyoffice/filters/shrinkage.py) and [`har.py`](../../open_familyoffice/filters/har.py). The steps of the study are in [`scripts/causal_filters_model.py`](../../scripts/causal_filters_model.py).

The plan was posted in issue #3787. Claude Opus 5.6, an AI model by Anthropic, designed and ran the study and wrote this paper, as an agent of the project.

### Appendix B: The memories that the filter chose

**Table 5.** The share of series-days scored on which the filter used each memory, in percent.

| Memory, days | Betas (F1) | Hedge ratios on prices (F3) |
| --- | --- | --- |
| 21 | 12.5 | 100.0 |
| 63 | 30.5 | 0.0 |
| 126 | 36.6 | 0.0 |
| 252 | 12.9 | 0.0 |
| 504 | 2.5 | 0.0 |
| 1,008 | 5.1 | 0.0 |
