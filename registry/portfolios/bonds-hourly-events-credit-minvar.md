# Treasuries on Fed and auction days, and high yield while banks ease, under shrunk minimum variance

Draw `draw-1213132428`: an explore draw for an hourly portfolio in the bonds market. This thesis is committed before any test.

## In brief

- **Claim:** Treasuries on Fed and auction days and high yield while banks ease, under shrunk minimum variance, beat the best of the three alone.
- **Rule:** Hold `fomc-window-tlt`, `tlt-auction-intraday-pressure` and `vwehx-lending-standards-level`, with Ledoit-Wolf shrunk minimum-variance weights over 140 hourly bars.
- **Result:** Sharpe +0.06 against buy and hold's +0.25 from 1980 to 2026, with a drawdown of 23% against 29%, and a DSR of 0.666 with price impact (#3492); rejected.

## The claim

Three bond sleeves that rarely hold the same risk at the same time, weighted by Ledoit and Wolf's shrunk minimum variance over the last 140 hourly bars, give a Sharpe ratio over bills above the best sleeve's alone.

## The members, and how they were chosen

The draw suggested `vwehx-lending-standards-level` (bonds, quarterly), `football-mid-priced-fade` (sports betting) and the weighting `shrunk_min_variance`. The draw's market is bonds and its horizon is hourly, so the book needs at least one hourly bond rule. The registry has ten hourly bond rules in four families, and every one is rejected. I read their published records before I chose, so this choice is not blind. The choice:

- `fomc-window-tlt`: TLT from 24 hours before each scheduled FOMC statement to 24 hours after it (Hillenbrand 2025), bills otherwise. It is the root of its family, so no later revision is picked for its record.
- `tlt-auction-intraday-pressure`: short TLT from 10:30 to 12:30 ET and long from 13:30 to 16:00 ET on the day of each 10-, 20- and 30-year auction (Fleming, Liu and Nguyen 2026), bills otherwise.
- `vwehx-lending-standards-level`: VWEHX each quarter while the net share of banks that tighten C&I standards (DRTSCILM) is zero or less, bills otherwise. The draw suggested it.

Left out:

- `football-mid-priced-fade`, which the draw suggested. It is a betting sleeve with no bond risk, and the claim is about bond risks. Its record also shows that it lost its whole bankroll, so a long-only minimum-variance book that holds it while it is active can only lose to it. I say so here because it is a reason from the result.
- `tlt-daytime-session` and the `hyg-equity-lead` family. They hold their asset most of the time (86% and 54%), so they are not event or regime sleeves, and they would crowd the two TLT event sleeves out of the covariance.
- The other five members of the `fomc-window-tlt` family: one member a family.

## The mechanism

- **Two event premia in duration.** Hillenbrand (2025) finds that most of the fall in long US yields since 1980 came in the days around FOMC meetings. Fleming, Liu and Nguyen (2026) find that dealers who must absorb new supply push yields up in the hours before an auction and that yields fall back after the result. The losers are holders who must sell duration into an auction, and investors who hold duration only outside the Fed's windows.
- **A credit premium in calm credit.** Lown and Morgan (2006) find that tighter lending standards come before lower lending and output. While banks do not tighten, the high-yield spread earns its carry with fewer defaults.
- **Little overlap.** Each TLT sleeve is in the market about 6% of the hours, on different days. The VWEHX sleeve is in about half the time. VWEHX is a mutual fund with one price a day, so its hourly returns are mostly zero, with one move a day.
- **The weighting.** The harness gives weight 0 to a sleeve whose last 140 bars of book returns have no spread, which is a sleeve in bills (`portfolios.weights`). So the weighting acts as a clock: a TLT sleeve gets weight only while it holds TLT. When two sleeves hold together, the long-only minimum variance on the constant-correlation shrunk covariance (Ledoit and Wolf 2004) splits the book toward the lower-variance one, which is usually VWEHX. DeMiguel, Garlappi and Uppal (2009) find that no mean estimate is better than a noisy one; this weighting uses none.

## The sources

- Hillenbrand, S. (2025), on the FOMC window in long yields: sample end 2021, published 2025, from `fomc-window-tlt`'s spec.
- Fleming, M., Liu, W. and Nguyen, G. (2026), on intraday auction pressure: sample end 2024-07-31, from `tlt-auction-intraday-pressure`'s spec.
- Lown, C. and Morgan, D. (2006), and the project's DRTSCILM research report (sample end 2026-10-01, published 2026-12-09), from `vwehx-lending-standards-level`'s spec.
- Ledoit, O. and Wolf, M. (2004), `docs/literature/honey-shrunk-covariance.md`.
- DeMiguel, V., Garlappi, L. and Uppal, R. (2009), `docs/literature/optimal-versus-naive-diversification.md`.

The book is a new combination, and no source tests it. So the portfolio's spec has no `source`, and the whole span is in sample for the combination. Each member's own after-source check stays in its own record.

## What the dependency graph says

TLT and VWEHX have no research report in `docs/tickers/`. The 2020 build's suggested edges (`registry/graphs/suggested-edges.json`, `all-2020-01-01`) put three edges onto VWEHX: CPI at a lag of 3 months with a negative sign, and SPY and IVV at a lag of 2 days with a positive sign. None reaches TLT. The rule uses no edge. The SPY edge agrees with the credit sleeve's idea that VWEHX follows risk appetite, but the rule does not read SPY.

## The exact rule

- Holdings: `fomc-window-tlt`, `tlt-auction-intraday-pressure`, `vwehx-lending-standards-level`, each run by its own spec.
- Weighting: `shrunk_min_variance`, `window: 140` hourly bars (about 20 sessions, the window of the registry's other hourly portfolios), fixed before the test. A sleeve with no spread in the window gets weight 0. When no sleeve has spread, the weights are equal, and each sleeve is in bills.
- Horizon: hourly, the finest of the members'.
- Venue `ibkr-us-stocks`, UK tax regime, bills from FRED `DTB3`. The benchmark is the harness's default.

## The result expected, and what refutes it

Expected: a book in bills most of the time, with an annual volatility below each TLT sleeve's alone, and a Sharpe ratio over bills near the best member's, about +0.35 net. Each member is rejected and the book adds no new signal, so I expect the book to be rejected too. The test is whether the clock and the variance split add anything.

Refuted if the book's net Sharpe ratio over bills is not above the best member's net Sharpe ratio, or if the deflated Sharpe ratio is below 0.95.

## The result

The test: `scripts/backtest_portfolios.py --only bonds-hourly-events-credit-minvar`, which runs `portfolios.evaluate_portfolio` once, and then the 1/N book of the same three members as a baseline. The store was a local folder filled from the three members' cached stores: Alpha Vantage's hourly TLT bars from 2002, Yahoo's daily VWEHX closes from 1980, FRED's `DTB3` and `DRTSCILM`, and the macro calendar's FOMC statement and auction dates. The record has 54,661 bars from 1980-01-03 to 2026-12-11: daily bars before TLT's hourly history starts in 2002, and hourly bars after it. Before 1990, `DRTSCILM` has no value, so the credit sleeve is in bills and the book is in bills. Fills pay Interactive Brokers' US stock commission and spread. The auction sleeve holds TLT short, so the book runs before tax. The benchmark is TLT and VWEHX bought and held.

**Verdict label: rejected.** The thesis did not hold.

| | Book (net) | Buy and hold | Bills (`DTB3`) |
| --- | --- | --- | --- |
| A year | +5.0% | +5.7% | +4.2% |
| Volatility | 3.7% | 6.7% | |
| Sharpe ratio | +0.23 | +0.25 | |
| Max drawdown | −24% | −29% | 0% |

- **Against the best member.** On the book's own bars, the Sharpe ratio over bills a bar is +0.0066 for the book, +0.0115 for `vwehx-lending-standards-level`, +0.0068 for `fomc-window-tlt` and +0.0061 for `tlt-auction-intraday-pressure`. The book is below its best member and below the FOMC sleeve. This is the refutation that the thesis named.
- **Against 1/N.** The 1/N book of the same three members has a Sharpe ratio over bills of +0.42 a year against this book's +0.23, a volatility of 1.5% against 3.7%, and a drawdown of 9% against 24%. The harness labels that baseline a candidate. The two books' returns have a correlation of 0.87.
- **Why minimum variance lost to 1/N.** The weighting gives weight 0 to a sleeve in bills, and the weights sum to 1. So when only one sleeve holds, it gets the whole book: TLT for a full FOMC window, or the whole book in VWEHX for a quarter. The mean gross exposure is 57%, against 21% for 1/N, and costs are about six times those of 1/N. The clock does not diversify. It concentrates the book on the one sleeve that is active. The variance split acts only in the few hours when two sleeves hold together. The mean weights are 0.65 on VWEHX, 0.18 on the FOMC sleeve and 0.18 on the auction sleeve.
- **Checks.** The deflated Sharpe ratio is 0.940 against the level 0.95, over 1 trial. StepM does not reject zero alpha. The mean excess over buy and hold after costs is −0.000008 a bar. The look-ahead oracle and the position checks pass. Costs take 19% of the Sharpe ratio before costs, within Carver's limit of a third. The lower tail exponent is 0.78, so kurtosis-based errors may not hold.
- **After the source.** The spec has no `source`, because no source tests this combination. Each member's after-source check is in its own record.

## What it had to do without

- VWEHX has one price a day, so its sleeve's hourly returns are zero for all but one bar a day. Its variance a bar is low, so minimum variance gives it most of the book whenever it holds together with a TLT sleeve.
- The draw's `football-mid-priced-fade` is not in the book. The thesis gives the reasons.
- The choice of members was made after their records were read, so the book is not a blind test of them.

## Literature

Each source that the thesis cites already has a page in `docs/literature/` or an open issue: Hillenbrand (2025) #1084, Fleming, Liu and Nguyen (2026) #1810, Lown and Morgan (2006) #1628, Ledoit and Wolf (2004) and DeMiguel, Garlappi and Uppal (2009) in `docs/literature/`. No new literature issue was opened.

## Note, 2026-12-19: each member decides at its own horizon

Before 2026-12-19, the portfolio asked every member for new targets each time it acted, at its fastest member's horizon (#3552). Now each member decides only when its own horizon is due, and the portfolio keeps the member's last target weights in between. On the rerun at the same date, the Sharpe ratio over the bills goes from +0.23 to +0.26, the maximum drawdown from 24% to 20%, and the turnover from 3.78% to 3.84% a period. The verdict moves from "rejected" to "paper trade". The line "Result" above gives the new numbers. The other sections give the numbers of the earlier run.

**Note, 2026-12-23 (#3492): the verdict is now "rejected", not "candidate".** Protocol version 15 charges square-root price impact on each price fill, with `Y = 0.5`. The Sharpe ratio over the bills goes from +0.26 to +0.06, and the deflated Sharpe ratio goes from 0.962 to 0.666, under the level of 0.95. The text above gives the record before price impact.
