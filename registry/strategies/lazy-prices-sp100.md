# Lazy Prices in S&P 100 stocks

Issue #928. This thesis is committed before any test.

## The claim

Each month, rank the point-in-time S&P 100 members by how much their newest 10-K or 10-Q changed from the same form a year before. Hold the 20 most similar long and the 20 least similar short, in equal shares. This earns a positive return over cash after IBKR costs, the borrow fee and UK tax, and beats 1/N buy and hold of the universe on its net Sharpe ratio.

## The mechanism

Cohen, Malloy and Nguyen (2020) find that a firm that changes the text of its annual or quarterly report from the year before underperforms over the next months. The market does not react when the filing is released. The return comes slowly over about 6 months, as later news shows what the change meant. The least similar fifth carries more of the return than the most similar fifth. The review is `docs/literature/lazy-prices.md`.

A stock's score is its newest filing's, held until its next 10-K or 10-Q. So a stock stays on its side for about a quarter, which is the paper's 3-month hold, and the book is rebalanced monthly, as in the paper.

## The sources

- Cohen, L., Malloy, C., and Nguyen, Q. (2020). Lazy prices. *Journal of Finance*, 75(3), 1371–1415. Reviewed in `docs/literature/lazy-prices.md`.
- McLean, R. D., and Pontiff, J. (2016), reviewed in `docs/literature/post-publication-decay.md`, and the decay review `docs/literature/strategy-decay.md`: a predictor earns about half as much after it is published.
- The universe and the membership gate are those of `pead-sp100-sue` and `graham-defensive`.

## The exact rule

- **Tickers:** the 140 current and surviving former S&P 100 members in `registry/tickers/`, the same list as `pead-sp100-sue`. `text` reads each ticker's `sec-text` series by its `sec-xbrl` CIK. GOOG and GOOGL share a CIK, so they have the same score.
- **Data:** `sec-text` (`jaccard_full`, one bar at each 10-K and 10-Q acceptance time, compared with the same form filed 300 to 430 days before) and `index-history` (`sp100` membership).
- **Horizon:** `monthly`.
- **Parameters:** `zero: 0`, `holdings: 20`. Both are fixed before the test. 20 is a fifth of the 100 members.
- **Score:** `text(jaccard_full)`. The paper's middle case, Jaccard similarity, is fixed in advance. The other 43 measures in `sec-text` are not tried (#7).
- **Condition:** `member(sp100) > $zero`.
- **Sizing:** `weights: equal`, `side: long_short`, `top: holdings`. Half the gross long, half short. When fewer than 40 stocks have a score, the interpreter holds half of them on each side.
- **Benchmark:** the default, 1/N buy and hold of the 140 tickers.

**Two departures from the paper.** The paper's tradable case is value-weighted. The rule grammar has no market-cap weights, so this uses the paper's equal-weighted case, whose alphas are 0.27% to 0.45% a month across the four measures. The paper sorts all EDGAR firms. This sorts only the S&P 100, where the paper's alpha is weakest, since large firms are watched most.

## The result expected, and what refutes it

**Expected.** About half the paper's alpha, because the sample runs past 2014 and the idea was public from 2010: about 0.15% to 0.25% a month before costs, or 2% to 3% a year. A third of the book turns over each month, so costs are about 1% a year with the borrow fee. The long-short book has little market exposure, so it should not beat 1/N buy and hold on total return. The test is whether its net Sharpe ratio is above 1/N's and its mean return above cash.

**Refuted** if the net return over cash is at or below zero, if the net Sharpe ratio is below 1/N's, if the deflated Sharpe ratio fails 0.95, or if the most similar fifth does not beat the least similar fifth before costs.

## The result

To be written after the one backtest run.
