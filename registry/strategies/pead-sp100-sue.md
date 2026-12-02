# Post-earnings announcement drift in S&P 100 stocks

Draw `draw-1202041143`: an explore draw for a daily strategy in the equities market. This thesis is committed before any test.

## The claim

Each trading day, hold in equal shares the top 10 point-in-time S&P 100 members ranked by their latest standardised unexpected earnings (`SUE`, positive surprises only), measured from SEC Form 8-K Item 2.02 earnings releases paired with real-time `sec-xbrl` quarterly diluted EPS filings.

Following Bernard and Thomas (1989), equity prices underreact to quarterly earnings surprises and drift in the direction of the surprise over roughly the next 60 trading days (until the next quarterly release). Holding the top SUE decile of the S&P 100 on a daily schedule enters immediately after each release and holds each position until either its next earnings report or a stronger surprise displaces it, aiming to earn a higher net Sharpe ratio and positive mean excess return after IBKR costs and UK tax than `1/N` buy-and-hold of the same S&P 100 universe.

## The mechanism

Bernard and Thomas (1989) document that investors systematically underestimate the positive autocorrelation of seasonal quarterly earnings changes (a seasonal random walk with drift). Because market participants underreact on the announcement date, stocks with large positive standardised unexpected earnings (`SUE` = seasonal EPS change divided by the trailing 8-quarter standard deviation of seasonal EPS changes) continue to earn positive abnormal returns over the following 60 trading days, with roughly a quarter of the large-firm drift concentrating around the subsequent quarter's earnings release.

Checking the signal **daily** is essential because S&P 100 firms announce earnings throughout the quarter; Bernard and Thomas (1989) report that roughly 20% of large-firm 60-day drift accrues within the first five trading days after the release. At the same time, because each firm announces only once per quarter (~63 trading days) and only extreme surprises displace a top-10 holding, portfolio turnover should remain moderate relative to IBKR's low mega-cap trading costs.

Two counter-forces make this a strict out-of-sample test:

1. **Firm size and post-publication decay.** Bernard and Thomas (1989) found large-firm top-minus-bottom SUE drift was already smaller than small-firm drift (2.74% vs 5.32% per 60 days in 1974–1986), and SEC XBRL filings begin around 2009 — two decades after publication, in the most liquid, heavily covered US mega-cap stocks (McLean & Pontiff 2016).
2. **Long-only top decile vs. 1/N.** Dropping the short leg avoids short-borrow fees and UK short-sale tax distortion, while testing whether top-decile positive surprises alone beat passive ownership of the S&P 100 universe.

## The sources

- Bernard, V. L., & Thomas, J. K. (1989). Post-earnings-announcement drift: Delayed price response or risk premium? *Journal of Accounting Research*, 27(Supplement), 1–36. Reviewed in full in `docs/literature/post-earnings-drift.md`.
- McLean, R. D., & Pontiff, J. (2016). Does academic research destroy stock return predictability? *Journal of Finance*, 71(1), 5–32. Reviewed in full in `docs/literature/post-publication-decay.md`.
- Universe and point-in-time index filter follow `graham-defensive` and `insider-net-buyers` (the 140 registered S&P 100 current and surviving former members, gated by `member(sp100) > 0`).
- Parameters (`top_n: 10` for the top decile of 100 stocks, `zero: 0` for positive SUE and active index membership) are un-tuned defaults fixed before testing.

## The exact rule

- Tickers: the 140 S&P 100 current and surviving former members registered in `registry/tickers/` (`AAPL` through `XRX`, identical to `graham-defensive` and `insider-net-buyers`), priced on Yahoo Finance and regulated US equity exchanges (NYSE / Nasdaq).
- Point-in-time signals: `index-history` (`sp100` membership), `sec-edgar` (Form 8-K Item 2.02 earnings release acceptance timestamps), and `sec-xbrl` (`eps_diluted_q`, as-filed vintages), combined by the harness's `earnings(sue)` operator (Bernard & Thomas 8-quarter seasonal random-walk SUE).
- Horizon: `daily`. The rule acts on every trading day.
- Parameters: `zero: 0`, `top_n: 10`.
- Signal (`score`): `earnings(sue)`.
- Condition (`when`): `member(sp100) > $zero and earnings(sue) > $zero`.
- Sizing: `weights: equal`, `side: long`, `top: top_n` (equal 10% weights in the top 10 qualifying S&P 100 stocks; three-month Treasury bills when none qualify).
- Benchmark: the default, `1/N` buy-and-hold of the 140-stock universe.

## The result expected, and what refutes it

Expected: if post-earnings announcement drift persists in modern post-2009 US mega-caps net of costs and UK tax, the top-10 SUE portfolio should earn positive mean excess return over `1/N` buy-and-hold, a higher net Sharpe ratio, pass `DSR` (0.95) and `StepM` (10% FWER), and keep trading costs below Carver's one-third limit.

Refuted if mean excess return over `1/N` after costs and tax is at or below zero, if net Sharpe trails `1/N`, if `DSR` fails 0.95, if daily rebalancing turnover pushes costs above Carver's one-third limit, or if top-decile SUE stocks fail to outperform the rest of the S&P 100 universe even before trading costs and tax (confirming post-publication decay of PEAD in mega-cap US equities).
