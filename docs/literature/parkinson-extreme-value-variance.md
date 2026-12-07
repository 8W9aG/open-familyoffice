# The Extreme Value Method for Estimating the Variance of the Rate of Return

**Citation.** Michael Parkinson (University of Florida and Gulf Research and Development Company). "The Extreme Value Method for Estimating the Variance of the Rate of Return." *The Journal of Business* 53(1), 61–65, January 1980, The University of Chicago Press. [doi.org/10.1086/296071](https://doi.org/10.1086/296071), JSTOR [jstor.org/stable/2352357](https://www.jstor.org/stable/2352357). Copyright 1980 by The University of Chicago, ISSN 0021-9398. Footnote * acknowledges Robert Pisani for comments, the Northeast Florida Regional Data Center for computing support, and Nancy Parkinson for manuscript help. Footnote 5 thanks Robert L. Coldwell for random-generator code. The paper discloses no funding grant and releases no code archive or stock dataset.

**Mismatches.** Crossref lists `page` as `61` rather than `61–65`, leaves `affiliation` empty, and sets `reference-count` to `0`. The PDF spans pages 61–65, lists both affiliations, and prints five references on page 65. The running header on pages 63 and 65 drops "the" and reads "Estimating the Variance of Rate of Return." The reference list prints Abramowitz and Stegun's title as *Handbook of Mathematical Function* in the singular.

**Status.** **Used.** [`scripts/gdelt_volume_model.py`](../../scripts/gdelt_volume_model.py) (`parkinson`) and [`scripts/gdelt_volume_study.py`](../../scripts/gdelt_volume_study.py) compute daily realised variance with Parkinson's range estimator. [`papers/news-count-volatility/README.md`](../../papers/news-count-volatility/README.md) uses it as the variance proxy in #1987 and #2076. Open issue #2092 builds on that same forecast model.

**Read.** Read on 2026-12-07 from the 6-page JSTOR PDF (`michael_parkinson.pdf`, cover page plus pages 61–65) attached by the maintainer to #2073. I also checked Crossref metadata for `10.1086/296071`. I inspected all six PDF pages visually. I read Sections I to V, the margin abstract, all six footnotes, every equation, and all five references verbatim. I checked every analytical constant and simulation calculation in Python. I did not read Feller (1951), MacLaren and Marsaglia (1965), Parkinson (1977), or Garman and Klass (1980).

## Summary

**Claim.** For a stock whose log price follows a continuous, driftless random walk, the high-low price range estimates variance far more accurately than closing prices alone. Matching the variance of the traditional close-to-close estimator requires about one-fifth as many observations, or roughly 80% less data.

**Method.**

- **Process and assumptions (Section II, p. 62).** A particle follows a one-dimensional continuous random walk with constant diffusion constant $D$ and zero drift. Starting at $x_0$ at $t = 0$, its density at time $t$ is $(dx/\sqrt{2\pi D t})\exp[-(x - x_0)^2/(2Dt)]$. Over a unit time interval, $D$ equals the variance of the displacement $x - x_0$.
- **Traditional estimator (Sections II and V, pp. 62, 64).** With $d_i = x(i) - x(i - 1)$ for $i = 1, \dots, n$, Section II writes $D_x = \frac{1}{n-1}\sum_{i=1}^n (d_i - \bar{d})^2$. Section V writes $V = \frac{1}{n}\sum_{i=1}^n r_i^2$ with $r_i = \ln(S_{i+1}/S_i)$, assuming zero mean return.
- **Range distribution and moments (Section III, pp. 62–63).** Citing Feller (1951), Parkinson states the cumulative distribution $P(l, t) = \Pr(x_{\max} - x_{\min} \le l)$ as an alternating series in $\operatorname{erfc}$. From that series he writes the general moment for real $p \ge 1$:

  $$E[l^p] = \frac{4}{\sqrt{\pi}} \Gamma\left(\frac{p+1}{2}\right) \left(1 - \frac{4}{2^p}\right) \zeta(p - 1)(2Dt)^{p/2},$$

  where $\zeta$ is the Riemann zeta function. Setting $p = 1$ and taking $p \to 2$ give $E[l] = \sqrt{8Dt/\pi}$ and $E[l^2] = (4 \ln 2)Dt$. For a unit interval, $D = 0.393(E[l])^2 = 0.361 E[l^2]$ and $E[l^2] = 1.09(E[l])^2$. Given $n$ ranges $(l_1, \dots, l_n)$, the extreme value estimator is $D_l = \frac{0.361}{n}\sum_{i=1}^n l_i^2$.
- **Efficiency comparison and Monte Carlo check (Section IV, pp. 63–64).** Under the model, $E[(D_x - D)^2] = 2D^2 / N_x$ and $E[(D_l - D)^2] = 0.41 D^2 / N_l$. Equal variance requires $N_x \approx 5 N_l$. To check the formulas, Parkinson generates 100 discrete walks of 10,000 steps uniform on $(-1/2, +1/2)$, so $D = 10{,}000 / 12 = 833$. Footnote 5 specifies the MacLaren and Marsaglia (1965) 128-entry shuffling generator using $I_{n+1} = 65549 I_n \pmod{2^{31}}$ and $J_{n+1} = 65539 J_n \pmod{2^{31}}$.
- **Stock market application (Section V, p. 64).** Setting $x = \ln(S)$ and $l = \ln(H/L)$ applies $D_l$ directly to published daily, weekly, or monthly highs and lows. Footnote 6 notes that Parkinson (1977) used this estimator in a put-option study. Parkinson analyzes no stock price series here.

**Findings, as the source reports them.**

| Quantity | Setting (source pages) | Reported value |
| --- | --- | --- |
| $E[l]$ | Continuous driftless walk, interval $t$ (p. 62) | $\sqrt{8Dt/\pi}$ ($\approx 1.596\sqrt{Dt}$) |
| $E[l^2]$ | Continuous driftless walk, interval $t$ (p. 62) | $(4 \ln 2)Dt$ ($\approx 2.773 Dt$) |
| Scale factors for $D$ | Unit interval $t = 1$ (p. 63) | $D = 0.393(E[l])^2 = 0.361 E[l^2]$ |
| Random-walk moment ratio | Unit interval diagnostic (p. 63) | $E[l^2] = 1.09(E[l])^2$ |
| Variance of $D_x$ | $N_x$ observations, zero mean (p. 63) | $2D^2 / N_x$ |
| Variance of $D_l$ | $N_l$ observations (p. 63) | $0.41 D^2 / N_l$ (exact $0.4073 D^2 / N_l$) |
| Sample-size ratio | Equal estimator variance (pp. 61, 63–64) | $N_x \approx 5 N_l$ (about 80% less data, $2\frac{1}{2}$–$5\times$ better) |
| Simulated $\overline{x^2}$ and $\sigma_{x^2}$ | 100 walks, 10,000 uniform steps, true $D = 833$ (pp. 63–64) | $\overline{x^2} = 812.63$, $\sigma_{x^2} = 1164.60$, $\sigma_{\overline{x^2}} = 116.46$ |
| Simulated $\bar{l}$ and $\sigma_l$ | Same 100 walks (pp. 63–64) | $\bar{l} = 45.00$, $\sigma_l = 14.3$, $\sigma_{\bar{l}} = 1.43$ |
| Simulated estimates of $D$ | Same 100 walks (p. 64) | $D_x = 813 \pm 116$, $D_l = 0.393\bar{l}^2 = 795 \pm 51$ |

## Where the claims go beyond the evidence

**Zero empirical stock data.** Parkinson titles Section V "Application to the Stock Market" and concludes that analysts "certainly ought to prefer the extreme value method" (p. 64). Yet the paper tests zero stocks, zero exchanges, and zero historical dates. It never compares $D_l$ against $D_x$ on market data or checks its own $E[l^2] = 1.09(E[l])^2$ diagnostic on real prices.

**Overnight closure, drift, jumps, and time-varying volatility are absent.** Section II assumes a continuous, driftless diffusion with constant $D$ over the full unit interval. Parkinson never mentions overnight market closure, opening price gaps, non-zero drift, price jumps, or intraday volatility variation. Real daily highs and lows span only regular trading hours and miss close-to-open gaps completely. Under nonzero overnight variance, $D_l$ underestimates close-to-close total variance.

**Discrete trading bias goes unexamined.** Observed highs and lows come from a finite number of transactions on discrete price ticks, not a continuous path. Any discrete subset of a continuous path has a range smaller than or equal to the true continuous range. That gap biases $D_l$ downward, more sharply for thinly traded securities. Parkinson never discusses discrete sampling, even though his own simulation uses discrete steps and yields $795 \pm 51$ against $833.33$.

**The simulation switches estimators and skips the paper's own test.** Section III defines $D_l = \frac{0.361}{n}\sum_{i=1}^n l_i^2$, and Section IV derives $0.41 D^2 / N_l$ for that squared-range estimator. On page 64, however, Parkinson evaluates $D_l = 0.393\bar{l}^2$ from the mean range $\bar{l} = 45.00$ instead of $0.361\overline{l^2}$. The simulation runs only 100 walks for one uniform step distribution, omits the random seed, and never reports $\overline{l^2}/\bar{l}^2$.

**Printed typos and small internal inconsistencies.** On page 63, both variance formulas print $E(x^4)/E(x^2)$ and $E(l^4)/E(l^2)$ without squaring the denominators. The numerical coefficients ($2$ and $0.41$) require $(E(x^2))^2$ and $(E(l^2))^2$. Section II subtracts $\bar{d}$ and divides by $n - 1$, whereas Section IV and Section V assume zero mean with divisor $n$. Section I quotes "$2\frac{1}{2}$–$5$ times better," while the exact ratios for $D_l$ are $4.91$ in variance and $\sqrt{4.91} \approx 2.22$ in standard deviation.

**Credit.** Parkinson gives a clean, exact route from Feller (1951) to the $1/(4\ln 2)$ constant and its $4.91\times$ theoretical efficiency gain. He proposes the testable moment identity $E[l^2] = 1.09(E[l])^2$ as a specification check (p. 63). Footnote 5 documents the exact MacLaren–Marsaglia (1965) generator and warns against correlations in simple linear congruential generators.

## Use in this repo

**Point 1: assumptions, overnight closure, and the repo's implementation.** [`scripts/gdelt_volume_model.py`](../../scripts/gdelt_volume_model.py) defines `parkinson(high, low)` as `math.log(high / low) ** 2 / (4 * math.log(2))`, returning `None` unless `high > low > 0`. [`scripts/gdelt_volume_study.py`](../../scripts/gdelt_volume_study.py) (line 138) feeds Yahoo Finance daily `High` and `Low` bars into `parkinson()`. That code matches Parkinson's exact constant $1/(4\ln 2) \approx 0.3607$ rather than his rounded $0.361$. Because Parkinson assumed continuous driftless trading and ignored market closure, Yahoo daily bars measure only open-to-close range variance. [`papers/news-count-volatility/README.md`](../../papers/news-count-volatility/README.md) (lines 26 and 178, updated in #2076) already narrows its claim to open-to-close Parkinson variance and notes Patton's (2011, p. 250) DGP warning.

**Point 2: efficiency against close-to-close variance and HAR proxy noise.** Parkinson's $4.91\times$ variance reduction ($0.4073\sigma^4$ versus $2\sigma^4$) explains why [`papers/news-count-volatility/README.md`](../../papers/news-count-volatility/README.md) uses daily ranges instead of squared returns before 2024. As [`patton-volatility-forecast-comparison.md`](patton-volatility-forecast-comparison.md) (Table 2) shows, adjusted range variance still sits near six intraday intervals rather than tick-by-tick realised variance. That residual noise matches [`corsi-har-rv.md`](corsi-har-rv.md): across 35 walk-forward refits in `papers/news-count-volatility/README.md` (Table 4), daily weight $\beta_d$ stays low (0.159 to 0.206). OLS shifts weight onto weekly $\beta_w$ (0.243 to 0.311) and monthly $\beta_m$ (0.384 to 0.477).

**Point 3: discrete trading downward bias and open issue #2092.** Finite daily transactions bias observed $H - L$ below the continuous-path range. On liquid S&P 100 stocks in #1987 and #2076, that downward bias is smaller than on thin stocks. It also leaves Patton's QLIKE and MSE rankings intact when the forecast target is Parkinson range variance itself. When #2007 finishes and updates `papers/news-count-volatility/README.md`, line 26 can link this review. Line 178 can also note discrete-trading bias beside overnight gaps. For open issue #2092 (volatility-managed equity sizing at the open using the overnight GDELT count), the overnight-gap omission matters directly. A position held from open to open bears close-to-open gap variance that Parkinson's intraday range excludes, especially on earnings and major news days.

**No code change, and follow-up scope.** `parkinson()` in `scripts/gdelt_volume_model.py` stays unchanged because #1987 and #2076 fixed that pre-registered definition. When #2092 runs after #1429, its volatility-managed strategy design should weigh these overnight-gap and discrete-trading caveats directly. Parkinson (1980) proposes a variance estimator, not a trading strategy, so this review opens no strategy issue. Future repo work may need a daily OHLC estimator that handles overnight jumps and drift. In that case, Garman and Klass (1980) or Yang and Zhang (2000) will need separate literature reviews.
