# Treasuries on Fed and auction days, and high yield while banks ease, with equal weights

Draw `draw-1214011328`: a revise draw for an hourly portfolio in the bonds market. It revises `bonds-hourly-events-credit-minvar`, and it is the second trial of that family. This thesis is committed before any test.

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
