# Post-earnings drift at the next announcement in S&P 100 stocks

Draw `draw-1209075517`: a revise draw for a daily strategy in the equities market. It revises `pead-sp100-sue`, and it is a new trial in that unit's family. This thesis is committed before any test.

## The claim

A stock with a positive earnings surprise in one quarter earns more than other stocks in the days just before its next quarterly release, and through that release. Hold the S&P 100 members with a positive standardised unexpected earnings (SUE) only in that window, and hold bills at other times.

## What failed in `pead-sp100-sue`

`pead-sp100-sue` held the 10 members with the highest positive SUE every day, from each release to the next. It earned a Sharpe of +0.33 against 1/N's +0.79 from 2011 to 2026, and costs took 73% of its gross Sharpe. Before costs, the top SUE decile earned no more than the mean release over 60 trading days (−0.22%, `t = −0.24`). So holding the whole quarter paid for a drift that was not there in modern mega-caps.

This revision does not hold the whole quarter. It holds only the days where Bernard and Thomas (1989) found the largest part of the large-firm drift: the days around the next release. It does not use the parent's measured returns by quintile or by day to choose the window. The window comes from the source, and its parameters are fixed below before any test.

## The mechanism

Seasonal changes in quarterly earnings are positively autocorrelated for three quarters. Bernard and Thomas (1989) show that prices act as if investors ignore this, and treat earnings as a seasonal random walk. So a positive surprise this quarter predicts a positive change next quarter, which the market does not expect. That part of the error is corrected when the next quarter's earnings are released. In their Table 5, the top less bottom SUE decile of large firms earned 0.68% in the five trading days [−4, 0] around the next announcement, 25% of the large firms' 60-day drift (2.74%), in about 8% of its days.

The loser is the investor who sells into the next release at a price that does not include the predictable part of the next surprise.

A second effect can give the same result without any SUE information. Stocks earn more on average in the days around their expected announcements (the earnings announcement premium). This strategy holds only stocks near a release, so it is exposed to that premium too. The write-up reports what the parent's measure can and cannot separate.

## The sources

- Bernard, V. L., & Thomas, J. K. (1989). Post-earnings-announcement drift: Delayed price response or risk premium? *Journal of Accounting Research*, 27(Supplement), 1–36. Reviewed in `docs/literature/post-earnings-drift.md`, which gives the sample as 1974 to 1986. Sample end: 1986. Published: 1989.
- McLean, R. D., & Pontiff, J. (2016). Does academic research destroy stock return predictability? *Journal of Finance*, 71(1), 5–32. Reviewed in `docs/literature/post-publication-decay.md`. The drift may be smaller after publication.
- The universe, the SUE measure and the index gate are the parent's, `pead-sp100-sue`.

## The exact rule

- Tickers: the parent's 157 tickers, the current and former S&P 100 members.
- Horizon: `daily`. The rule acts on every trading day.
- Inputs: `member(sp100)`, `earnings(sue)` (the latest release's SUE, as in the parent), and `since(earnings)`: the calendar days from the latest release with a known seasonal EPS change to the bar. This input is new, and its own PR adds it to the grammar before the test.
- Parameters: `zero: 0`, `top_n: 10`, `open_day: 80`, `close_day: 100`.
- Condition (`when`): `member(sp100) > $zero and earnings(sue) > $zero and since(earnings) >= $open_day and since(earnings) <= $close_day`.
- Signal (`score`): `earnings(sue)`.
- Sizing: `weights: equal`, `side: long`, `top: top_n`. Bills when no member qualifies.
- Why these numbers: S&P 100 companies release about every 91 calendar days. A window from day 80 starts about 7 trading days before a release on the usual date, so it covers Bernard and Thomas's [−4, 0] with a margin for a release that comes a few days early. The next release sets the count back to 0, so the position closes at the release's reacting close. Day 100 closes a position when a release is late or missing, so a stale surprise is not held. `top_n: 10` and `zero: 0` are the parent's.
- Benchmark: the default, 1/N buy-and-hold of the universe.

## The result expected, and what refutes it

Expected: a positive mean excess return over 1/N after costs and UK tax, with exposure-matched figures above the exposure-matched null. The strategy is in the market only part of the time, so the in-market return a year should be above 1/N's.

Refuted if the mean excess return after costs and tax is at or below zero, if the in-market Sharpe is at or below 1/N's, if DSR fails 0.95 over the family's trials, or if costs take more than a third of the gross Sharpe. A result that holds before costs only would mean the window is real but not tradable at these costs.
