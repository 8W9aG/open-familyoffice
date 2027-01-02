# Post-earnings announcement drift in S&P 100 stocks

Draw `draw-1202041143`: an explore draw for a daily strategy in the equities market. This thesis is committed before any test.

## In brief

- **Claim:** Stock prices drift in the direction of an earnings surprise.
- **Rule:** Each day, hold in equal shares the top 10 S&P 100 members by positive standardised unexpected earnings.
- **Result:** Sharpe +0.71 against buy-and-hold's +0.97 from 2010 to 2026, with a drawdown of 36% against 36%, and a DSR of 0.951; candidate.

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

## The result

**Note, 2026-12-16 (#2983): the current record reads every Item 2.02 release. The protocol 9 record did not.** The protocol 9 rerun (#2745) gave a Sharpe ratio of +0.82 from 2011-11-28, and the protocol 11 rerun gave +0.66 from 2011-11-08. Protocol 11 changes no returns. The difference is in the data. The protocol 9 run was made on a machine whose `sec-edgar` store had not yet received the releases that #2722 added. When the harness reads only the 2,857 releases first seen before that fix, it gives the protocol 9 record again: start 2011-11-28, 3,782 periods, verdict candidate. When it reads all 5,464 releases, it gives the current record on every day. The local store and the Modal Volume hold the same release times. So the current record is correct: candidate, Sharpe +0.68, DSR 0.955 over 2 trials, from 2011-11-08 to 2026-12-14. Buy-and-hold has a Sharpe ratio of +0.98 and 1/N +0.81. StepM and the excess after costs and tax still fail.

**Note, 2026-12-12 (#2722): rerun with every Item 2.02 release in EDGAR's recent filings, now rejected, not a candidate.** The tick first pulled 118 of the 176 `sec-edgar` series before Item 2.02 was read, and later pulls kept only new events. So 30 companies held one release or none, such as Charter with 1 of its 34. With the missing releases, the rule trades more members on their results days. The return a year is 11.8%, against 15.6%, and the Sharpe ratio is +0.61, against +0.78. Buy-and-hold has a Sharpe ratio of +0.90 and 1/N +0.74. The drawdown is 33%, against 29%. The DSR is 0.949 over 2 trials, against 0.980, just below the 0.95 that it needs. So the verdict changes to `rejected`. StepM and the excess after costs and tax failed before and still fail. The costs are 40.7% of the starting capital, and turnover is 3.9% a day. The test runs from 2011-11-08 to 2026-12-11. Five banks still hold only 4 releases each (#2762). The numbers below are from the earlier runs.

**Note, 2026-12-09 (#2363): the verdict holds up to 4.5 times the quoted spreads, on a thin DSR margin.** `scripts/spread_breakeven.py` multiplied every S&P 100 stock's quoted spread by k, from 2013 on, and ran the test again at each k ([the study of spreads](../../docs/analyses/spread-breakeven.md)). The Sharpe ratio falls slowly: +0.65 at k = 1, +0.63 at 4.5 and +0.61 at 8. But the DSR starts at 0.956, close to the 0.95 that it needs. It is 0.951 at k = 4.5 (candidate) and 0.950 at k = 5 (rejected). The median quote of its stocks is 2.77 bp, so the verdict changes at about 12 to 14 bp a stock, in every month. That is well above the 4 bp mean of S&P 500 stocks in January to April 2020 (Baig and others, 2020, Table 1). So the spread is unlikely to change this verdict. Any small change to the DSR, such as a third trial in the family, would.

**Note, 2026-12-09 (#2302): rerun with quoted spreads, now a candidate, not rejected.** From 2013 on, each stock pays its quoted spread, about 2.5 bp for the median stock, and no longer an estimate from daily ranges (`registry/README.md`, *Universes*). Over the whole test, the costs are 32.0% of the starting capital, against 142.5% before. The Sharpe ratio is +0.65, against +0.53, and the return a year is 13.1%, against 10.5%. Buy-and-hold has a Sharpe ratio of +0.89. The DSR is 0.956 over 2 trials, against 0.709. The test now ends on 2026-12-08. The numbers below are from the earlier runs.

The test: `scripts/backtest.py pead-sp100-sue`, on Yahoo Finance daily bars, Wikipedia `sp100` index history, SEC EDGAR Form 8-K Item 2.02 releases, and real-time `sec-xbrl` `eps_diluted_q` filings across the 140 S&P 100 current and surviving former members from 1962-01-03 to 2026-12-01 (16,337 periods). Idle cash earns FRED's three-month bill rate (`DTB3`), and fills pay IBKR costs. The returns are before UK tax.

**Verdict label: candidate.** Look-ahead oracle, deflated Sharpe ratio (**DSR 1.000** against 0.95, over 1 trial), **StepM** (rejects zero alpha at a 10% family-wise error rate), position (22.08% mean gross exposure / time in market), regulated venues, and UK tax passed. **Excess after costs and tax** (−0.000294 a period vs `1/N`), **competitor** (−0.000130 a period vs `SPY`), and **trading speed** (costs took **73%** of gross Sharpe, well above Carver's one-third limit) failed.

| Metric | Strategy, net (full 1962–2026) | 1/N buy and hold (full 1962–2026) | Strategy, net (active 2011–2026) | 1/N buy and hold (active 2011–2026) |
| --- | --- | --- | --- | --- |
| Total | +2,787.9% | +177,634.1% | +103.6% | +443.0% |
| A year | +5.3% | +12.2% | +4.8% | +11.9% |
| Volatility | 9.9% | 17.0% | 20.5% | 15.8% |
| Sharpe ratio | +0.57 | +0.76 | +0.33 | +0.79 |
| Max drawdown | −41.4% | −55.7% | −41.4% | −42.4% |

Turnover was 0.8% a trading day, mean gross exposure was 22.1%, and costs summed to 974.5% of 1962 starting capital (taking 73% of gross Sharpe). The `candidate` verdict (DSR 1.000 and StepM pass) is largely an artefact of the **49.8-year pre-XBRL dormant window** (`1962-01-03` to `2011-11-07`, 12,550 trading days = 76.8% of the sample): before companies accumulated eight quarters of SEC XBRL seasonal EPS changes, the rule sat 100% in three-month Treasury bills (+1,318.4% / +5.47%/yr, 0.3% vol, Sharpe +17.84). Once actual PEAD trading began on `2011-11-08` (3,787 trading days, 15.1 years), the strategy earned **+4.83%/yr** (Sharpe **+0.33**) against `1/N`'s **+11.89%/yr** (Sharpe **+0.79**) — trailing `1/N` by **−5.67%/yr** (`t = −1.22`).

**The signal before costs (3,260 Item 2.02 SUE release events, 2011–2026).** Measuring gross forward returns from each reacting close across all 3,260 releases with 60-trading-day forward prices confirms that the post-earnings drift itself has vanished in modern S&P 100 mega-caps:

| SUE quintile | Releases | SUE range | Mean 5-day gross return | Mean 60-day gross return | 60-day SD |
| --- | --- | --- | --- | --- | --- |
| Q1 (lowest) | 652 | [−32.62, −0.51] | +0.14% | +3.64% | 16.7% |
| Q2 | 652 | [−0.51, +0.02] | +0.11% | +2.63% | 14.5% |
| Q3 | 652 | [+0.02, +0.35] | +0.43% | +3.49% | 14.4% |
| Q4 | 652 | [+0.35, +1.10] | +0.62% | +4.10% | 14.4% |
| Q5 (highest) | 652 | [+1.10, +156,214.85] | +0.51% | +3.05% | 14.9% |

- **Top minus bottom quintile (`Q5 − Q1`):** **−0.59%** over 60 trading days (Welch `t = −0.68`).
- **Top minus bottom decile (`D10 − D1`):** **+0.44%** over 60 trading days (Welch `t = +0.34`; `D10` +3.16% vs `D1` +2.72%, compared with Bernard & Thomas's +2.74% large-firm / +4.2% all-firm drift in 1974–1986).
- **Top decile vs. all releases (`D10 − All`):** **−0.22%** (Welch `t = −0.24`; all 3,260 releases averaged +3.38%).
- **Two structural drags amplified the underperformance:** (1) SEC XBRL SUE coverage ramped gradually (1 stock in 2011–2012, 4 in 2013, 7 in 2014, 11 in 2015, 28 in 2016, reaching 91–114 stocks only in 2021–2026), creating severe single-name concentration during 2011–2015; and (2) raw seasonal-random-walk SUE without a denominator floor produces extreme outliers (up to `+156,214.85`) whenever a company's prior eight seasonal EPS changes had near-zero variance, pushing noisy stocks into the top 10.

**The thesis did not hold.** Every refutation condition triggered: mean excess return over `1/N` was negative both full-sample (−0.000294/period) and during the active 2011–2026 era (−5.67%/yr), net Sharpe trailed `1/N` (+0.33 vs +0.79 active; +0.57 vs +0.76 full), daily rebalancing costs took 73% of gross Sharpe, and even before costs the top SUE decile slightly lagged the average S&P 100 earnings release (−0.22% over 60 days, `t = −0.24`). This aligns directly with McLean & Pontiff (2016) post-publication decay and Bernard & Thomas's own finding that PEAD was weakest in large, liquid firms.

**Update after #1353:** Trimming pre-SUE years starts the backtest on 2016-08-19 (2,629 periods, 97.9% time in market on the current Volume's Item 2.02 and `eps_diluted_q` data). The verdict stays **`candidate`** (net CAGR +16.5%/yr, net Sharpe +1.12 vs buy-and-hold +1.48 and 1/N +1.56, DSR 1.000, StepM does not clear excess after costs and tax).

**Update on 2026-12-09 (draw `draw-1209075517`):** `pead-sp100-next-announcement` revises this unit, so the family has 2 trials. The rerun gives the same returns from 2011-11-28 to 2026-12-08 (net Sharpe +0.53 against 1/N's +0.74, drawdown 31% against 38%). The deflated Sharpe ratio falls from 0.981 over 1 trial to **0.709 over 2 trials**, below 0.95. So the verdict changes from `candidate` to **`rejected`**. StepM and the excess after costs and tax failed before and still fail.

## What it did without

- **Small-cap or mid-cap universe.** Bernard & Thomas (1989) found 60-day drift was nearly twice as large in small firms (5.32%) as in large firms (2.74%); the registry's point-in-time index/XBRL universe covers only S&P 100 mega-caps (and remains survivor-biased).
- **Analyst-consensus surprises and SUE winsorisation / position caps.** Seasonal random-walk EPS from XBRL has no analyst forecast benchmark and produces extreme SUE scores when trailing EPS volatility is near zero; adding a per-name weight cap (e.g. `cap: 0.10`) would prevent single-stock concentration during the 2011–2015 XBRL ramp-up, though it would not create a gross spread where `D10 − All` is −0.22%.
- **Next-announcement window (`[−4, 0]`).** `docs/literature/post-earnings-drift.md` notes that 25%–40% of the 60-day drift historically clustered around the *next* quarter's earnings release, which cannot be targeted directly without an expected-announcement calendar.

## Literature issues opened

- None: both Bernard & Thomas (1989) (`docs/literature/post-earnings-drift.md`) and McLean & Pontiff (2016) (`docs/literature/post-publication-decay.md`) are already reviewed in full in `docs/literature/`.

## Note, 2026-12-12: protocol version 9

From 2026-12-12 (#2745), the PSR and the DSR allow for the lag-1 autocorrelation of the excess over bills (the 2026 form of López de Prado, Lipton and Zoonekynd). This strategy's $\hat\rho_1$ is −0.051. A negative $\hat\rho_1$ makes the Sharpe ratio more certain. The rerun's DSR is 0.979, against 0.949 before, and the level is 0.95. The old formula on the new returns also gives a DSR above 0.95, so the data, not the formula, moved this verdict. That data was a store that lacked about half of the Item 2.02 releases (#2983, see *The result*), so this DSR is not correct. The other gating checks don't all pass, so the verdict is candidate, not paper trade.

## Note, 2026-12-30: rerun after a fix to the dates of the earnings surprises (#4916)

Before, a release could take the surprise of the quarter before the one that it reports, when the new 10-Q was not filed yet. Then the next release did the same. Now a release waits for its own quarter's EPS. On this strategy's store, 290 of 4,100 surprise bars had an old quarter, and now none has. This run is as of the same time as the earlier record, on the same data. With the old pairing, the same run gives the earlier record's returns. So the fix alone changes the return on 1,811 of 3,805 shared periods. The test starts six trading days earlier, because the release of `RTN` on 2011-10-27 now has its own quarter's surprise. The correct dates change little, so the thesis still fails: the Sharpe ratio is below buy-and-hold's and 1/N's. The DSR falls although the Sharpe ratio rises. The family's other trial, `pead-sp100-next-announcement`, lost money on the correct dates, so the two trials are further apart, and the DSR asks for more. It is now only just above the 0.95 that it needs.

| | Before | After |
|---|---|---|
| Verdict | candidate | candidate |
| Return a year, net | +13.44% | +13.65% |
| Sharpe ratio, net | +0.735 | +0.747 |
| Maximum drawdown | −33.2% | −32.6% |
| Deflated Sharpe ratio | 0.972 | 0.952 |

## Note, 2026-12-31: a third trial in the family, now rejected, not a candidate (#4954)

[`pead-small-banks-sue`](pead-small-banks-sue.md) tests the same signal in small US banks, so the family has three trials. The DSR of this strategy falls from 0.952 to 0.916, under the level of 0.95. Its returns, its costs and its other checks are the same. The margin was already thin.

## Note, 2027-01-02: rerun with the older earnings releases (#2762)

Before, `sec-edgar` held only the releases in EDGAR's list of recent filings. For many members, those start years after the test does. Now it holds each release since 2004. This run is as of the same time as the earlier record. On the old releases, the same run gives the earlier record's returns, so the older releases alone change the return on 3,125 of 3,811 shared periods. The test starts on 2010-11-01, not 2011-10-31. Both DSRs count the family's three trials.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Periods | 3,811 | 4,063 |
| Return a year, net | +13.65% | +12.49% |
| Sharpe ratio, net | +0.747 | +0.687 |
| Sharpe ratio, buy and hold | +0.985 | +0.971 |
| Maximum drawdown | −32.6% | −36.2% |
| Deflated Sharpe ratio | 0.916 | 0.946 |

The top 10 now comes from nearly every member, and not only from those whose releases were in the store. The return and the Sharpe ratio fall, and the Sharpe ratio is still below buy-and-hold's and 1/N's (+0.793). So the thesis still fails. The DSR rises, because the family's three trials are now closer together, so it asks for less. It is still just under the 0.95 that it needs.

## Note, 2027-01-03: rerun with each surprise as it was first known, now a candidate (#5189)

Before, a later restatement of a quarter's EPS moved an older earnings surprise to another date, or changed its value. Now each surprise uses each quarter's EPS as it was known then. This run is as of the same time as the earlier record, on the same data. With the old code, the same run gives the earlier record's returns. So the fix alone changes the return on 137 of 4,063 days by more than 0.001%. Those days are from 2011 to 2015. Both DSRs count the family's three trials.

| | Before | After |
|---|---|---|
| Verdict | rejected | candidate |
| Periods | 4,063 | 4,063 |
| Return a year, net | +12.49% | +12.93% |
| Sharpe ratio, net | +0.687 | +0.706 |
| Sharpe ratio, buy and hold | +0.971 | +0.971 |
| Maximum drawdown | −36.2% | −36.2% |
| Deflated Sharpe ratio | 0.946 | 0.951 |

The DSR passes the level of 0.95 by 0.001, and that changes the verdict to `candidate`. The evidence is nearly the same as before, so a small change in the data can turn the verdict back. The Sharpe ratio is still below buy-and-hold's and 1/N's (+0.793). The check of the excess after costs and tax still fails. So the thesis still fails.
