# Lazy Prices in S&P 100 stocks

Issue #928. This thesis is committed before any test.

## In brief

- **Claim:** Firms that change their filings the most underperform over the next months.
- **Rule:** Each month, hold the 20 S&P 100 members with the most similar new filing long and the 20 least similar short.
- **Result:** Sharpe −0.29 against buy-and-hold's +0.97 from 2009 to 2026, with a drawdown of 24% against 36%; rejected.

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

**Note, 2026-12-25 (#4329): rerun after a data fix, still rejected.** `MRK` read Schering-Plough's filings from before the merger of 2009-11-03, because the merged company kept that CIK. It now reads Old Merck's, and compares neither with the other's. At the same date, the Sharpe ratio is −0.240, against −0.229. The return a year is 0.18%, against 0.24%. The DSR is 0.154, against 0.166.

**Note, 2026-12-09 (#2302): rerun with quoted spreads, still rejected.** From 2013 on, each stock pays its quoted spread, about 2.5 bp for the median stock, and no longer an estimate from daily ranges (`registry/README.md`, *Universes*). Over the whole test, the costs are 17.8% of the starting capital, against 35.1% before. The Sharpe ratio is −0.35, against −0.60, and the return a year is −0.4%, against −1.6%. Buy-and-hold has a Sharpe ratio of +0.86. The DSR is 0.069 over 1 trial, against 0.005. The test now ends on 2026-12-08. The numbers below are from the earlier runs.

**Refuted.** The test is one run of `scripts/backtest.py lazy-prices-sp100`, on 2026-12-03. It used Yahoo Finance daily bars as #1566 repaired them, Wikipedia `sp100` membership, and `sec-text` filings public from their acceptance time. It ran from 2009-01-05 to 2026-12-02 (4,506 trading days). Idle cash earns FRED's three-month bill rate (`DTB3`), and fills pay IBKR costs and the 0.20% a year borrow fee.

**Verdict: rejected.** The look-ahead oracle and the position check passed. These failed: the deflated Sharpe ratio (**DSR 0.101** against 0.95, over 1 trial), **StepM** (it does not reject zero alpha at a 10% family-wise error), and **excess after costs** (−0.000852 a period against the benchmark). The tax check failed because the UK tax rules here don't cover short positions, so the figures are before tax. The warnings that don't change the verdict: costs take 436% of the Sharpe ratio before costs (over Carver's third), a mean excess over SPY of −0.000598 a period, Yahoo's survivorship, a default borrow fee, and a lower tail exponent of 2.48.

| Metric | Strategy, net | Buy and hold of the tickers | 1/N |
| --- | --- | --- | --- |
| Total | −25.1% | +2,267.4% | |
| A year | −1.6% | +19.3% | +13.9% |
| Volatility | 5.0% | 21.3% | |
| Sharpe ratio | −0.59 | +0.87 | +0.79 |
| Max drawdown | −33.6% | −35.1% | −38.0% |

Costs summed to 34.7% of the starting capital, about 1.9% a year. Turnover was 2.2% a day. The book was in the market every day, with a mean gross exposure of 100.7%. Capital efficiency was −0.029. Its beta to the benchmark was 0.002, as a long-short book's should be. After the paper's sample end (2014-12-31, 2,997 periods), the net Sharpe ratio was +0.01, against the benchmark's +0.89.

**The signal before costs.** At each month end from 2009-01 to 2026-11 (215 months), I ranked the members by `jaccard_full` as filed by then, as the rule does. I then measured each side's mean return over the next month from adjusted closes, before costs. The 20 most similar earned +1.32% a month, and the 20 least similar +1.39%. The spread was **−0.07% a month (t −0.36)**, positive in 49.3% of months. Over 2009–2014 it was −0.30% a month (t −0.76, 71 months), and over 2015–2026 +0.05% a month (t +0.22, 144 months). The script is not in the repository: it reads the same local store as the backtest.

**What it means.** The thesis is refuted on each of its tests. The net return is below cash, the net Sharpe ratio is far below 1/N's, the DSR fails, and the most similar fifth does not beat the least similar fifth before costs. So costs did not eat a signal: there was no signal to eat. That agrees with the decay that the thesis expected, but goes further. The thesis expected about half the paper's 0.27% to 0.45% a month, and found none, on the large, closely watched stocks where the paper's alpha is weakest. A test on all EDGAR firms, value-weighted, or on the paper's other measures, would be a new trial (#7), and is not part of this one.

**Runs.** This is the rule's one test. Two earlier runs tested nothing: the first held no stock (`sec-text` had no back-fill delay, fixed in #1549), and the second ran on quarterly prices (#1548, fixed in #1566).

## The rerun of 2027-01-02

On 2027-01-02 the harness ran the rule again after a correction to short positions (#5170). A short now pays the whole of each payout. Before, it paid only what is left after the tax withheld from a holder, which is 85% of a US dividend. The verdict is still **rejected**. The return a year went from +0.18% to -0.04%, and the daily Sharpe ratio over bills went from -0.240 to -0.287. The figures above, other than those in the summary, are from earlier runs.
