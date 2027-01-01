# Piotroski's F-score high (8–9) among cheap S&P 100 stocks

A pre-registered trial for `#811`, from `docs/literature/piotroski-f-score.md`. All thresholds were taken from Piotroski (2000) before running the backtest.

## In brief

- **Claim:** Among stocks in the top prior-year book-to-market quintile, holding high F-score (8–9) firms beats all cheap firms and the universe.
- **Rule:** Each quarter, hold in equal shares every point-in-time S&P 100 member in the prior year's top book-to-market quintile whose F-score is 8 or 9.
- **Result:** Sharpe +0.46 against buy-and-hold's +1.01 from 2010 to 2026, with a drawdown of 50% against 36%; rejected.

## The rule and pre-registered trial choices

- **Universe:** the 157 S&P 100 tickers of `graham-defensive`, gated by point-in-time `member(sp100) > 0`.
- **Cheap filter:** top book-to-market quintile (`bm_quantile = 0.80`), cut strictly on the cross-sectional book-to-market distribution one year earlier (`now - 365 days`) using only filings and prices known then.
- **Nine binary signals (`sec-xbrl`, as filed):** `ROA` (`net_income_t / assets_{t-1} > 0`), `CFO` (`operating_cash_flow_t / assets_{t-1} > 0`), `ΔROA` (`ROA_t > ROA_{t-1}`), `ACCRUAL` (`CFO_t > ROA_t`), `ΔLEVER` (long-term debt over average total assets fell), `ΔLIQUID` (current ratio rose), `EQ_OFFER` (split-adjusted shares outstanding did not increase), `ΔMARGIN` (gross margin rose), and `ΔTURN` (asset turnover rose). `F_SCORE` sums all nine with unit weights (`0..9`). Firms missing required filings (such as banks lacking `current_assets` or `cogs`) remain unscored.
- **Portfolio:** equal-weight long on cheap members with `F_SCORE >= 8`, holding three-month Treasury bills (`DTB3`) when none qualify. Paired in one family (`piotroski-f-score-sp100`, 2 trials) with `piotroski-f-score-long-short-sp100`.

## Backtest result

**Note, 2026-12-09 (#2302): rerun with quoted spreads, still rejected.** From 2013 on, each stock pays its quoted spread, about 2.5 bp for the median stock, and no longer an estimate from daily ranges (`registry/README.md`, *Universes*). Over the whole test, the costs are 0.6% of the starting capital, against 3.7% before. The Sharpe ratio is −0.01, against −0.02, and the return a year is −0.2%, against −0.4%. Buy-and-hold has a Sharpe ratio of +0.87. The DSR is 0.021 over 2 trials, against 0.017. The test now ends on 2026-12-08. The numbers below are from the earlier runs.

`uv run python scripts/backtest.py piotroski-f-score-sp100 --family --verbose`, from 2010-07-02 to 2026-12-04 (4,132 periods, 2 trials in family): **`rejected`**.

| Metric | Strategy, net | Buy and hold | 1/N |
| --- | ---: | ---: | ---: |
| Total | −7.1% | +1,670.4% | — |
| A year | −0.4% | +19.1% | +13.4% |
| Volatility | 17.8% | 20.5% | — |
| Sharpe ratio | −0.02 | +0.88 | +0.81 |
| Sortino ratio | −0.03 | +1.24 | — |
| Max drawdown | −65.4% | −33.6% | −38.2% |

- **Key metrics:** costs 3.7% of capital (20% of gross Sharpe), turnover 0.34% a rebalance, mean gross exposure 22.3%, time in market 22.3%, capital efficiency −1.9%, DSR 0.017 (over 2 trials against 0.95), FF5 + momentum alpha −4.8%/yr (SE 4.4%), market beta 0.34 (0.32 down, 0.36 up), excess over SPY −0.000494 a period.
- **Checks:** passed `look-ahead oracle`, `position`, `risk-free rate`, `tax`, `regulated venues`, `crisis windows`, and `trading speed`. Failed `deflated Sharpe ratio`, `StepM`, and `excess after costs and tax` (−0.000725 a period vs benchmark).
- **Warnings:** `survivorship` fired (on 2010-07-02 only 93 of the S&P 100's about 100 members have prices here, so at least 7 are missing), `tail exponent` fired (1.41 ± 0.10), `competitor` fired, and `after the source` fired (all 4,132 periods follow Piotroski's 1996 sample end and 2000 publication).
- **Reading:** On S&P 100 large caps after publication, restricting to the top prior-year BM quintile and F-score 8–9 is invested only 22.3% of the time in concentrated value names and loses money net of costs and before UK tax. That agrees with Piotroski's own size breakdown (not significant among large firms) and `post-publication-decay.md`.

## Net-of-costs report by size tercile (2012–2026)

Running `open-familyoffice piotroski --store <store> --history` from 2012-01-01 to 2026-12-06 across point-in-time S&P 100 members, net of lagged monthly CHL spreads (`spreads.py`), IBKR Pro Fixed fees, and 0.20%/yr short borrow:

| Size | Portfolio | Active / Total Qtrs | Mean Holdings | Annual Net | Monthly Net | t-stat | Total Cost |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| all | all_cheap | 59/59 | 3.4 | +32.57% | +2.80% | +3.80 | 13.59% |
| all | high_8_9 | 14/59 | 1.1 | +0.63% | +0.29% | +0.59 | 4.48% |
| all | low_0_1 | 0/59 | 0.0 | +0.00% | +0.00% | +0.00 | 0.00% |
| all | long_short | 0/59 | 0.0 | +0.00% | +0.00% | +0.00 | 0.00% |
| small | all_cheap | 59/59 | 1.3 | +31.53% | +2.62% | +4.84 | 11.94% |
| small | high_8_9 | 6/59 | 1.0 | +2.23% | +0.40% | +0.86 | 2.94% |
| medium | all_cheap | 53/59 | 1.4 | +22.43% | +2.86% | +1.95 | 24.05% |
| medium | high_8_9 | 4/59 | 1.0 | −1.85% | −0.13% | −0.87 | 1.28% |
| large | all_cheap | 38/59 | 1.2 | +5.66% | +0.64% | +1.43 | 15.46% |
| large | high_8_9 | 5/59 | 1.0 | −0.63% | −0.03% | −0.23 | 1.85% |

- **Benchmark comparison:** High (8–9) minus all cheap is −31.94%/yr against Piotroski's +7.5%/yr (1976–1996). Within size terciles, only the smallest tercile of S&P 100 cheap stocks was positive (+2.23%/yr, t = +0.86), while medium and large terciles were negative.
- **Current snapshot:** 80 of 157 universe tickers score all nine signals (prior-year top-quintile BM cutoff = 0.629). Nine stocks qualify as cheap, two score 8–9 (`SNDK` with F = 8, BM = 1.244, MktCap $14.6B; and departed subsidiary `DD.OLD`, excluded by `member(sp100)`), and zero score 0–1.

## Limits and caveats

- **Survivorship bias:** Yahoo Finance omits delisted stocks. Low F-score firms are more than five times as likely to delist (Piotroski, 2000), so missing delistings flatter long-only cheap screens and remove the distressed names that drive the short side (#830).
- **Large-cap universe:** Piotroski found 59% of cheap firms in the smallest size tercile and no significant gain among large firms; the S&P 100 is exclusively large-cap.
- **Post-publication sample:** SEC XBRL filings start around 2009 and `ΔROA` requires three annual balance sheets, so scores begin around 2012, more than a decade after publication (`post-publication-decay.md`).
- **Share-basis caveats:** Since #2311, `Data.filed` puts each filed share count on the basis of the close, so book-to-market and `EQ_OFFER` read no later split. Post-merger subsidiary filings on departed tickers (for example, `DD.OLD`) can distort book-to-market if not gated by `member(sp100)`.

**Note, 2026-12-09 (#2311): rerun with no split look-ahead, still rejected.** Before the fix, the book-to-market used a close that carried later splits and a share count that did not. The rerun gives +2.7% a year and a Sharpe ratio of +0.21 against 1/N's +0.76, with a DSR of 0.206. The run before the fix gave −0.2%, −0.01 and 0.021. The time in the market fell from 22% to 7%. The long-short unit `piotroski-f-score-long-short-sp100` gives the same result as before.

**Note, 2026-12-31 (#2723): rerun with the share counts of companies with several classes, still rejected.** SEC's company-facts file omits a cover count that has a share class. So `shares_outstanding` had stopped or was missing for about 14 members, such as Alphabet, Meta, Mastercard, Nike and Charter. It now comes from the filings' cover pages. The share count sets the book-to-market and the test for new shares. The return goes from −2.0% to −1.3% a year, and the Sharpe ratio from −0.25 to −0.16.

**Note, 2027-01-01 (#5132): rerun with the debt of companies that changed their tag, still rejected.** The score needs the long-term debt of two year-ends, and `sec-xbrl` had lost it for 40 companies of the universe, such as Verizon and ExxonMobil. So those had no score. The rule now holds stocks 42% of the time, from 11%. The return goes from −1.3% to +5.6% a year, and the Sharpe ratio from −0.16 to +0.31 against 1/N's +0.84. The DSR is 0.074.

**Note, 2027-01-01 (#5138): rerun with each company's own equity, still rejected.** `sec-xbrl` had let a wider total, with noncontrolling interests, restate the equity of older years. The rule marks a stock as cheap by last year's cutoff of book-to-market, and it drops a period that was restated since. So for 31% of the companies and quarters, the cutoff used a balance that was too old, by about nine months. With the fix, that falls to 3% (#5155 has the rest). The return goes from +5.6% to +9.6% a year, the Sharpe ratio from +0.31 to +0.48 against 1/N's +0.84, and the maximum drawdown from 56% to 50%. Nearly all of that is one quarter. From January to March 2020, the old cutoff kept the rule in stocks that lost 39%, and the new one kept it in bills. So the better figures are no evidence for the rule.

**Note, 2027-01-01 (#5155): rerun with last year's values as a reader had them then, still rejected.** The cutoff of last year's book-to-market dropped a period that was restated since, and took an older one. In this strategy's store, that happened to the equity of 3.3% of the companies and quarters, and to the diluted share count of 4.6%. Now it happens to none. One quarter changes: from January to March 2024 the rule earned 16.3%, and not 26.1%. The return goes from +9.6% to +9.1% a year, and the Sharpe ratio from +0.48 to +0.46 against 1/N's +0.84. The DSR goes from 0.261 to 0.246. The long-short unit `piotroski-f-score-long-short-sp100` gives the same result as before.
