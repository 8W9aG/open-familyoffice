# Fourier Analysis and Stock Volatility

**Citation.** `m-earl`. "Fourier Analysis and Stock Volatility: A Detailed Investigation into the Use of the Fourier Transform to Measure Volatility on the US Stock Market". A GitHub Pages site, [m-earl.github.io](https://m-earl.github.io/index.html), with no date, no version and no author's name. It has a page on the Fourier transform, a page on trading applications, and one page each for AAPL, VOO, SSO, TSLA and KO. There is no paper and no code.

**Status.** **Not applicable.** The site's "Fourier magnitude" ranks the five securities by volatility, but it is the standard deviation in another form. Parseval's theorem ties the two together, and a simulation of mine shows a correlation of 0.9999 between them. So the measure adds nothing that the project's metrics lack. Spectral methods that could help are tests of known calendar effects, not a search of the spectrum.

**Read.** Read on 2026-11-28 with `curl`. I read all eight pages, about 1,400 words of text, and the site's one script, which only loads its header and footer. The charts are images, and I read only the axis labels of `StdDevVsMeanFFT.svg`, a matplotlib chart titled "Standard Deviation versus Mean Fourier Magnitude". The summary table is an image, `freqContent.PNG`, so I report none of its numbers. The simulation is mine, in NumPy.

## Summary

**Claim.** "With today's capitalization on volatility, it becomes crucial to quantify this aspect of securities", and the Fourier transform can measure it. Each ticker's page ranks it. For example, "$AAPL stock is middle of the pack when it comes to volatility".

**Method, as the site gives it.**

- **The idea.** The page on the transform uses sound: a 440 Hz note, and a signal made of 440 Hz and 1,760 Hz. The trading page adds a linear trend plus two cosines, which "is starting to look more like an actual stock progression".
- **Its own caveat.** "The issue is that real stock returns do not have underlying frequencies, like sound does." It argues that there "should still be higher amplitudes in the Fourier Transform to account for the increasing oscillatory behavior of volatile stocks".
- **The data.** For each ticker, "The data is normalized to ensure that higher numbers do not show greater volatility artificially." The site doesn't say how, or over which dates, or from which source.
- **The comparison.** A chart of each security's standard deviation against its mean Fourier magnitude.

**The simulation, mine.** I drew 300 return series of 1,000 points each. Their volatilities ran from 0.5% to 5% a period. A third were normal, a third were t-distributed with 3 degrees of freedom, and a third followed a GARCH(1,1) process. For each, I took the mean absolute value of its discrete Fourier transform, leaving out the zero frequency. The correlation with the standard deviation was 0.9999. The ratio between them was 28.0, which is √(πN)/2 at N = 1,000.

## Where the claims go beyond the evidence

**The measure is the standard deviation.** Parseval's theorem says that the energy in the spectrum equals the variance of the series, times its length. For returns with no structure, each frequency carries about the same share, so the mean magnitude is close to σ√(πN)/2. That holds for fat tails and for clustered volatility too, as the simulation shows. A ranking by mean Fourier magnitude is then a ranking by standard deviation. So the site's chart of one against the other must be close to a straight line.

**Normalisation could undo it.** If "normalized" means each series is scaled to unit variance, every security has the same spectral energy, and the measure can't rank them at all. The site doesn't say which normalisation it used.

**The leveraged ETF.** SSO aims at twice the daily return of the S&P 500, reset each day. Its volatility is about twice VOO's, but its long-run return isn't twice VOO's. The SSO page calls it "moderate in volatility" and doesn't discuss the daily reset.

**A slip in the example.** The low-pass example says it would allow "the 1760 Hz to shine through, while removing the undesirable 440 Hz signal". A low-pass filter does the reverse: it keeps the lower 440 Hz tone.

**No test, no dates, no data source.** The rankings come from five securities, with no intervals and no stated period.

**Credit.** The site says plainly that stock returns don't have the fixed frequencies that sound has. Its sound examples explain the transform clearly.

## Use in this repo

**Report volatility directly, with its error.** The project's metrics already include the standard deviation and the downside deviation, with their errors (#8). A spectral version of them adds nothing.

**Calendar effects are the real periodicities, so test them directly.** Markets have known cycles: the trading day, the day of the week, month-end and options expiry. A test asks whether returns or volatility differ on those days, with an error that allows for clustering. That is a small number of fixed hypotheses, not a search.

**A periodogram search is a large search.** The periodogram of noise always has peaks. Picking the highest peak as a "cycle" to trade is a search over every frequency, and each one tried is a trial (#7, #11). An FFT of the whole sample also uses every point, including the future, and treats the series as if it repeats. A spectral feature for a backtest needs a rolling window of past data, with a taper (#10).

**Better spectral sources are elsewhere.** The issue points to Hamilton's chapter on spectral analysis (#139) and to Brunton and Kutz (#120). Their review pages don't cover spectral methods yet, so a later review could add them.
