# In Defense of Optimization: The Fallacy of 1/N

**Citation.** Mark Kritzman (president and CEO, Windham Capital Management), Sébastien Page and David Turkington (State Street Global Markets). "In Defense of Optimization: The Fallacy of 1/N." *Financial Analysts Journal* 66(2), March/April 2010, pp. 31–39. [doi.org/10.2469/faj.v66.n2.6](https://doi.org/10.2469/faj.v66.n2.6). No code. The data come from Ken French's library, CRSP, Barclays, MSCI, S&P, FTSE NAREIT, HFRI and Yahoo. The authors work for firms that sell optimisation and asset management, and the article states no funding.

**Status.** **Planned.** #614 builds the first three portfolios of strategies and compares them with 1/N and inverse volatility. This is one of the 32 reviews it rests on, and the reply to `optimal-versus-naive-diversification.md` (DeMiguel, Garlappi and Uppal, 2009). No code in the repo uses the article yet.

**Read.** Read on 2026-11-29 from the publisher's PDF, 9 pages, which the maintainer supplied on the issue. I read the whole text, the appendices and the notes with `pdftotext`. The results are in Figures 1–3 only, which I read from the page images, so their values below are approximate. The copy is not in the repo.

## Summary

**Claim.** 1/N beat optimisation in earlier studies because they estimated expected returns from short rolling samples, which give implausible forecasts. With long-run or even judgemental expected returns, or with none at all (minimum variance), long-only optimised portfolios beat 1/N out of sample.

**Method.**

- **Data.** 13 datasets, 1,028 series, monthly except the 500 stocks:
  - **Asset/liability:** seven asset classes against a liability proxy, from 1978.
  - **Betas:** eight sets of Ken French portfolios, from 1926–1931 to 2008. They sort by industry, size, value, dividend yield, momentum, and long- and short-term reversal.
  - **Alphas:** the S&P 500's historical constituents, daily from 1998 to 2008. Also 21 commodities from 1971, 14 HFRI hedge fund styles from 1996, and 15 large US mutual funds from 1987.
- **The optimiser.** Maximise expected return minus risk aversion times variance, long-only, with cash included. No other constraint.
- **Expected returns, three ways.** Equal for all assets (minimum variance). A constant risk premium from data before the backtest: for the betas, the first 50 years of each dataset. A growing sample of all data so far.
- **Covariance.** Equally weighted, from trailing windows of 5, 10 or 20 years, or all data. The alphas use only minimum variance on a 5-year window, or daily data for the stocks.
- **Rebalance.** Monthly, except the asset/liability tests, which rebalance yearly over five-year holding periods.
- **Measure.** The out-of-sample Sharpe ratio, averaged across the datasets of each group.

**Findings, as the source reports them.** Sharpe ratios read from the figures.

| Setting | Market | 1/N | Minimum variance | Constant risk premium |
| --- | --- | --- | --- | --- |
| Asset/liability (Figure 1) | about 0.7 | about 0.7 | about 1.0–1.1 | about 1.0–1.1 |
| Betas, averaged over 8 sets (Figure 2) | about 0.36 | about 0.49 | about 0.54–0.61 | about 0.53–0.60 |
| Alphas, 500 stocks (Figure 3) | about 0.18 | about 0.33 | about 0.40 | not run |
| Alphas, 21 commodities | about 0.16 | about 0.06 | about 0.27 | not run |
| Alphas, 14 hedge fund styles | about 0.51 | about 0.52 | about 1.30 | not run |
| Alphas, 15 mutual funds | about 0.39 | about 0.39 | about 0.91 | not run |

The ranges cover the covariance windows. At 40 basis points a round trip, the notes put the cost at −0.02 to −0.05 of Sharpe ratio. The exception is −0.17, for minimum variance on hedge funds. The optimised portfolios hit a weight limit in 9% of cases. Their risk concentration averaged 56%, against 63% for 1/N. Risk concentration is the portfolio's volatility over the weighted mean of its assets' volatilities.

## Where the claims go beyond the evidence

**"Significantly", with no test.** The authors write that optimised portfolios "significantly outperform" 1/N. The article gives no standard error, test or interval for any Sharpe ratio. DeMiguel et al. tested each difference, and found few significant ones.

**Averages hide the losses.** The beta results are averages over eight sets. The authors note that 1/N beat optimisation in some, such as the size deciles, but they do not report each set.

**Most of the gain is minimum variance.** The best results need no expected returns at all. So the article supports the covariance as an input more than it supports long-run means. Its own example of judgemental means, such as 8% for equities, is chosen with hindsight and has no table.

**The hedge fund result is suspect.** HFRI style indices have smoothed, stale returns, which understate volatility and correlation. A minimum-variance rule loads on that smoothness. The authors say in a note that the Sharpe ratio "might not be an appropriate measure of success for hedge fund portfolios".

**The two studies differ in more than the means.** This article uses long windows, all data, long-only weights and cash. DeMiguel et al. used 120-month windows. The article does not run its own optimiser on DeMiguel's settings, so it cannot show which difference matters.

## Use in this repo

**The design choice that matters: no short-sample means.** Both studies agree when read together. Mean-variance with means from short rolling samples loses to 1/N. Minimum variance, which drops the means, is the method most often close to or above 1/N in both. A pool of strategies has only short records, so #614 should not feed their sample means into an optimiser. That leaves minimum variance (`minimum-variance-us-equity.md`) or risk-based weights.

**Which side a pool of 10 strategies is on.** The pool is small, like the asset/liability and beta tests, which favours optimisation. But its histories are short, which is the warning of DeMiguel, Garlappi and Uppal. The 5-year windows here are 60 monthly points for 7 to 30 assets. A year of daily returns for 10 strategies gives about 250 points, enough to estimate a covariance. Its means are not.

**Stale returns would fool it.** Take a strategy whose backtest returns are smoothed, for example by stale prices. It would look low-risk to minimum variance, as the hedge fund indices did here. #614 should check each strategy's return autocorrelation before trusting a minimum-variance weight.

**The test #614 needs is the one this article lacks.** #614 compares its portfolios with 1/N and inverse volatility after costs. It should report each difference in Sharpe ratio with an interval, as `sharpe-ratio-difference-test.md` gives, not an average across settings.
