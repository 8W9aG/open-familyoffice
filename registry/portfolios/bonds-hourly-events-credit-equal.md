# Treasuries on Fed and auction days, and high yield while banks ease, with equal weights

Draw `draw-1214011328`: a revise draw for an hourly portfolio in the bonds market. It revises `bonds-hourly-events-credit-minvar`, and it is the second trial of that family. This thesis is committed before any test.

## In brief

- **Claim:** The three bond event and credit sleeves of the minimum-variance book, each with a fixed third, beat the best of the three alone.
- **Rule:** Hold `fomc-window-tlt`, `tlt-auction-intraday-pressure` and `vwehx-lending-standards-level` with equal weights at each hourly bar, a sleeve in bills keeping its third in bills.
- **Result:** Sharpe +0.46 against buy and hold's +0.25 from 1980 to 2026, with a drawdown of 6% against 29%; paper trade.

## The claim

The three bond sleeves of `bonds-hourly-events-credit-minvar`, each with a fixed third of the book, give a Sharpe ratio over bills above the best sleeve's alone.

## What failed in the last trial

`bonds-hourly-events-credit-minvar` held `fomc-window-tlt`, `tlt-auction-intraday-pressure` and `vwehx-lending-standards-level` under Ledoit and Wolf's shrunk minimum variance over 140 hourly bars. It was rejected: a Sharpe ratio over bills of +0.23 a year, below its best member's on the same bars, with a deflated Sharpe ratio of 0.940 against the level 0.95.

Its write-up names the cause. The harness gives weight 0 to a sleeve with no spread in its window, which is a sleeve in bills, and the weights sum to 1. So when only one sleeve holds its asset, that sleeve gets the whole book: all of it in TLT for an FOMC window, or all of it in VWEHX for a quarter. The weighting did not diversify. It concentrated the book on the one active sleeve. The mean gross exposure was 57%, and the costs were about six times those of 1/N.

This revision changes one thing: the weighting. Fixed equal weights read no variance, so a sleeve in bills keeps its third in bills, and a sleeve that holds alone holds only its third. The members stay the same.

**Hindsight.** The last trial's write-up also gave the result of the 1/N book of the same three members, which `scripts/backtest_portfolios.py` runs as a baseline: a Sharpe ratio over bills of +0.42 a year, a volatility of 1.5%, a drawdown of 9%, and the label candidate. So this thesis is written with that result known. It is not a blind test of equal weights. Its value is that the 1/N book gets its own record and every check, as a trial counted in the family. Read its result with that in mind.

## The mechanism

- **Two event premia in duration.** Hillenbrand (2025) finds that most of the fall in long US yields since 1980 came in the days around FOMC meetings. Fleming, Liu and Nguyen (2026) find that dealers who must absorb new supply push yields up in the hours before an auction, and that yields fall back after the result. The losers are holders who must sell duration into an auction, and investors who hold duration only outside the Fed's windows.
- **A credit premium in calm credit.** Lown and Morgan (2006) find that tighter lending standards come before lower lending and output. While banks do not tighten, the high-yield spread earns its carry with fewer defaults.
- **Little overlap, and no concentration.** Each TLT sleeve is in the market about 6% of the hours, on different days. The VWEHX sleeve is in about half the time. With fixed thirds, the book's exposure to TLT is at most a third in an event window, and its exposure to VWEHX is at most a third. The rest of the book is in bills. DeMiguel, Garlappi and Uppal (2009) find that 1/N is hard to beat out of sample, because it estimates nothing.

## The sources

- Hillenbrand, S. (2025), on the FOMC window in long yields: sample end 2021, published 2025, from `fomc-window-tlt`'s spec.
- Fleming, M., Liu, W. and Nguyen, G. (2026), on intraday auction pressure: sample end 2024-07-31, from `tlt-auction-intraday-pressure`'s spec.
- Lown, C. and Morgan, D. (2006), and the project's DRTSCILM research report (sample end 2026-10-01, published 2026-12-09), from `vwehx-lending-standards-level`'s spec.
- DeMiguel, V., Garlappi, L. and Uppal, R. (2009), `docs/literature/optimal-versus-naive-diversification.md`.

No source tests this combination. So the spec has no `source`, and the whole span is in sample for the combination. Each member's after-source check stays in its own record.

## What the dependency graph says

TLT and VWEHX have no research report in `docs/tickers/`. The 2020 build's suggested edges (`registry/graphs/suggested-edges.json`, `all-2020-01-01`) put three edges onto VWEHX: CPI at a lag of 3 months with a negative sign, and SPY and IVV at a lag of 2 days with a positive sign. None reaches TLT. The rule uses no edge. The SPY edge agrees with the credit sleeve's idea that VWEHX follows risk appetite, but the rule does not read SPY.

## The exact rule

- Holdings: `fomc-window-tlt`, `tlt-auction-intraday-pressure`, `vwehx-lending-standards-level`, each run by its own spec.
- Weighting: `equal`, a third each at every bar. A sleeve in bills keeps its third in bills.
- Horizon: hourly, the finest of the members'.
- Venue `ibkr-us-stocks`, UK tax regime, bills from FRED `DTB3`. The benchmark is the harness's default.

## The result expected, and what refutes it

Expected: a Sharpe ratio over bills near the last baseline's +0.42 a year, a volatility near 1.5% and a drawdown near 9%, with a mean gross exposure near 21%. The book's Sharpe ratio a bar should be near the best member's, `vwehx-lending-standards-level`, which had +0.0115 a bar on the last trial's bars. Whether it is above it is not known.

Refuted if the book's net Sharpe ratio over bills, on the book's own bars, is not above the best member's. The mechanism is refuted if the mean gross exposure is not below the last trial's 57%, or if the Sharpe ratio is not above the last trial's +0.23. The book is not a candidate unless its deflated Sharpe ratio is at or above the harness's level.

## The result

The test: `scripts/backtest_portfolios.py --only bonds-hourly-events-credit-equal`, which runs `portfolios.evaluate_portfolio` once. The store was a local folder filled from the three members' cached stores, with the same data as the last trial: Alpha Vantage's hourly TLT bars from 2002, Yahoo's daily VWEHX closes from 1980, FRED's `DTB3` and `DRTSCILM`, and the macro calendar's FOMC statement and auction dates, all to 2026-12-11. The record has 54,661 bars from 1980-01-03 to 2026-12-11: daily bars before TLT's hourly history starts in 2002, and hourly bars after it. Before 1990, `DRTSCILM` has no value, so the book is in bills. Fills pay Interactive Brokers' US stock commission and spread. The auction sleeve holds TLT short, so the book runs before tax. The benchmark is TLT and VWEHX bought and held. The script stopped at my 10-minute limit while it climbed the pool score for its summary, after it had written the record, so `backtests/portfolios/bonds-hourly-events-credit-equal.json` is complete. The summary file is not part of the record.

**Verdict label: candidate.** The thesis held, by a small margin.

| | Book (net) | Buy and hold | Last trial (min variance) |
| --- | --- | --- | --- |
| A year | +4.8% | +5.7% | +5.0% |
| Volatility | 1.5% | 6.7% | 3.7% |
| Sharpe ratio | +0.42 | +0.25 | +0.23 |
| Max drawdown | −9% | −29% | −24% |

- **Against the best member.** On the book's own bars, the Sharpe ratio over bills a bar is +0.0124 for the book, +0.0115 for `vwehx-lending-standards-level`, +0.0068 for `fomc-window-tlt` and +0.0061 for `tlt-auction-intraday-pressure`. The book is above its best member, so the refutation that the thesis named did not happen. The margin is small.
- **The mechanism.** The mean gross exposure is 21%, against 57% in the last trial, and the Sharpe ratio rose from +0.23 to +0.42. The costs take 5% of the Sharpe ratio before costs, against 19% in the last trial. Both tests of the mechanism passed. The result is the 1/N baseline that the last trial reported, as the thesis expected.
- **By era.** The Sharpe ratio over bills a bar, for the book and then each member: 1990 to 2001, +0.033 against the credit sleeve's +0.033 (only that sleeve trades, with daily bars); 2002 to 2013, +0.019 against +0.022 for the credit sleeve, +0.017 for the auction sleeve and +0.003 for the FOMC sleeve; 2014 to 2026, +0.005 against +0.012 for the FOMC sleeve, about 0 for the auction sleeve and −0.001 for the credit sleeve. So the book is not above its best member in any one era. It is above it over the whole span because the members are best in different eras. Since 2014, the credit and auction sleeves earn about bills, and the book earns less than the FOMC sleeve alone.
- **Checks.** The deflated Sharpe ratio is 0.998 against the level 0.95, over 1 trial. StepM rejects zero alpha at a family-wise error of 10%. The look-ahead oracle and the position checks pass. The mean excess over buy and hold after costs is −0.000009 a bar, so that check fails: the book earns a higher Sharpe ratio than buy and hold, but not a higher return. It is not a pool candidate: the exposure null's p-value is 0.129 against 0.05. Warnings: the auction sleeve's shorts are before tax and pay a default borrow fee, and the lower tail exponent is 1.01, so kurtosis-based errors may not hold. The run covers LTCM and Russia, the financial crisis and the Covid crash.
- **After the source.** The spec has no `source`, because no source tests this combination. Each member's after-source check is in its own record.

## What it had to do without

- **Its family's trials.** A portfolio spec has no `family` field (#1554), so the deflated Sharpe ratio counts 1 trial. The family has 2 trials: the minimum-variance book and this one. This weighting was chosen after the last trial's 1/N baseline was seen, as the thesis says. With 2 trials and that hindsight, the deflated Sharpe ratio would be lower, though it starts far above the level.
- VWEHX has one price a day, so its sleeve's hourly returns are zero for all but one bar a day. A fund's frequent-trading policy may also stop a quarterly holding from being sold and bought back in a short time. An hourly high-yield ETF in its place was not tested.
- The members were chosen in the last trial after their records were read, so the book is not a blind test of them.

## Literature

Each source that the thesis cites already has a page in `docs/literature/` or an open issue: Hillenbrand (2025) #1084, Fleming, Liu and Nguyen (2026) #1810, Lown and Morgan (2006) #1628, and DeMiguel, Garlappi and Uppal (2009) in `docs/literature/`. No new literature issue was opened.

## Note, 2026-12-14: protocol version 11

From 2026-12-14 (#2948), the check "excess after costs and tax" reads the Sharpe ratio over the bills, after costs and tax, less the benchmark's. It read the mean excess return before. On the rerun, the portfolio's Sharpe ratio beats its benchmark's by 0.0049 a period, and its mean excess is −0.000009 a period. The returns are the same as before. The verdict moves from "candidate" to "paper trade".

## Note, 2026-12-19: each member decides at its own horizon

Before 2026-12-19, the portfolio asked every member for new targets each time it acted, at its fastest member's horizon (#3552). Now each member decides only when its own horizon is due, and the portfolio keeps the member's last target weights in between. On the rerun at the same date, the Sharpe ratio over the bills goes from +0.42 to +0.46, the maximum drawdown from 9% to 6%, and the turnover from 1.64% to 1.64% a period. The verdict stays "paper trade". The line "Result" above gives the new numbers. The other sections give the numbers of the earlier run.
