# REITs out of the market after the bill yield rises, traded hourly

## In brief

- **Claim:** VNQ does worse in the days after the three-month bill yield rises, so stepping out of it then raises its Sharpe ratio.
- **Rule:** Each hour, hold VNQ unless the three-month Treasury yield is above its level four daily values before, else bills.
- **Result:** Sharpe +0.14 against VNQ's +0.31 from 2004 to 2026, with a drawdown of 59% against 75%; rejected.

## The claim

VNQ (US real estate investment trusts) does worse in the days after a rise in the 13-week Treasury bill yield. A book that holds VNQ each hour, and moves to bills while the bill yield is above its level four daily values before, earns a higher Sharpe ratio than VNQ bought and held. It also has a smaller drawdown.

## Why this test

The draw (`draw-1216043031`) is an explore draw for an hourly strategy on equities. Its suggestions name VNQ and an edge of the dependency graph's build as of 2020-01-01: `yahoo-finance/^IRX -> yahoo-finance/VNQ`, Granger, daily, lag 4, sign −1, q 4.0e-04. No strategy uses this edge yet. The edge is a hypothesis, not a result (`docs/soundness.md` O10).

The nearest unit is `vnq-real-yield` (rejected). It holds VNQ while the 10-year TIPS yield is below its level 20 days before. This unit reads a different series (the short nominal yield, not the long real yield), at a different lag (four days, not twenty), and it rests on the graph's edge, not on a paper. So it is a new unit, not a revision, and it has no `family`.

## The mechanism

A REIT owns leased buildings and carries a lot of debt, much of it at floating rates or rolled often. A rise in the short rate raises its cost of funds at once, and it raises the rate at which buyers discount its rents. A rise in the bill yield over a few days is also how the market prices a Fed that tightens sooner than expected. If REIT holders take some days to price that news, VNQ's return in the next days is lower than usual. That is what a negative Granger sign at lags 1 to 4 says.

The ones who lose are REIT holders who keep their exposure through the days after the short rate rises, and who sell later at a lower price.

## The sources

- **Main source:** the dependency graph's build as of 2020-01-01 (`all-2020-01-01`), with the edge above. The build saw the data up to 2020-01-01, and its date stands in for the date of publication. So the span from 2020 is out of sample.
- **The repo's own result:** `vnq-real-yield` (rejected), which found that the long real yield's 20-day change did not pick the better days for REITs, with a Sharpe ratio before costs near zero. If REITs follow the short rate and not the long real yield, this unit's result differs.
- No literature page in `docs/literature/` covers REITs and short rates. The run is unattended, so no new source was read.

## What the dependency graph says

VNQ and ^IRX have no ticker report in `docs/tickers/`, so no section 4 was read. The rule rests on the one edge above. In `graph.py`, a lag of 4 means that the test regresses VNQ's daily return on lags 1 to 4 of its own return and of ^IRX's. The sign is the sign of the sum of ^IRX's four coefficients. So a rise in the bill yield summed over the last four days predicts a lower VNQ return the next day. The rule uses the same four-day sum: the change of ^IRX over its last four daily values. The thesis agrees with the edge's sign.

## The exact rule

- Ticker: VNQ, on Alpha Vantage's hourly bars (`alpha-vantage-intraday`).
- Signal: the 13-week bill yield, daily, as known at each hour. The thesis named Yahoo Finance's ^IRX. The test reads FRED's `DGS3MO` (the three-month constant-maturity yield) in its place: see "The test" below.
- At each hourly bar, hold VNQ for the next bar unless the yield's last value is higher than its value four daily values before. Hold three-month Treasury bills otherwise.
- The signal changes at most once a day. The hourly bars let the book move at the first hour after a new ^IRX close is known, and not at the next daily close.
- Parameters: `days: 4`, from the edge's lag. None fitted here.
- Benchmark: VNQ bought and held.
- Costs: the harness's model, with UK tax. VNQ has no quoted spread in `registry/tickers/VNQ.yaml`, so the harness estimates it from the bars' ranges.

## The result expected, and what refutes it

Expected: VNQ held on about half of the hours. A Sharpe ratio above VNQ's, with a smaller drawdown, mostly from being out of REITs in the tightening of 2022. The span from 2020 is the test that counts.

Refuted if the net Sharpe ratio is at or below VNQ's, or if the mean excess over VNQ after costs and tax is at or below zero. Also refuted if the gain is gone in the span after 2020-01-01 (the after-the-source check). A gain before costs that costs remove is a refutation of the rule as a trade, but it still says whether the edge held.

## The test

The harness ran the spec with `scripts/backtest.py vnq-bill-yield-hourly`, on 38,976 hourly bars of VNQ from 2004-10-01 to 2026-12-15. The figures come from `backtests/vnq-bill-yield-hourly.json`.

**The signal changed before the result was known.** The first run read ^IRX as the thesis said. An hourly unit reads each Yahoo Finance series on hourly bars (`strategies.bars_of`), and Yahoo keeps about two years of them. So that run covered 2024-07-25 to 2026-12-15 only, and its lag of four bars was four hours, not four days. That is not the rule of the thesis. FRED's `DTB3` gives the same yield on daily bars, but the harness reads `DTB3` as the cash rate on daily bars, and one run can't read a series on two kinds of bars (#840). So the spec reads `DGS3MO`, which is nearly the same yield, and this PR registers it as a ticker (`registry/tickers/DGS3MO.yaml`). The first run's result (Sharpe −1.99, rejected) did not change the rule, the lag or the threshold. Both runs are in the ledger.

## The result

| | This unit, after costs and before UK tax | VNQ bought and held |
| --- | ---: | ---: |
| Return a year | −0.2% | +6.6% |
| Volatility a year | 19.0% | 24.5% |
| Sharpe ratio | −0.01 | +0.31 |
| Largest drawdown | 61.2% | 74.8% |

- The book held VNQ on 56% of the hours, near the half that the thesis expected. It made 702 trades. Costs summed over the run were 129.5% of capital. The harness warns that costs take 77% of the Sharpe ratio before costs, over Carver's limit of a third.
- **Verdict label: rejected.** The deflated Sharpe ratio is 0.143 against the level 0.95, over 1 trial. StepM does not reject a zero alpha. The mean excess over VNQ after costs and tax is −0.000051 a period. The DSR, StepM and the excess check read only the 12,228 periods after the build of 2020-01-01 (the edge window).
- **The timing adds nothing.** Against VNQ scaled to the same mean exposure, its excess is −0.000045 a period. Random exposures with the same mean beat it 96% of the time (p = 0.960). In the hours that it held VNQ, its return was 0.000031 a period below VNQ's in the same hours. That gap is about the size of the costs spread over those hours, so it measures the costs, not the timing.
- **Factors.** Against the Fama–French five factors and momentum, its alpha is −0.061 ± 0.034, negative at about 1.8 standard errors. Its market loading is 0.61 and its value loading 0.30.
- **After the source.** Before 2020-01-01, its Sharpe ratio was +0.19 against VNQ's +0.42 (26,748 periods). After it, it was −0.22 against +0.27 (12,228 periods). The rule fell short of VNQ in both spans, and by more after the build.

**Did the thesis hold?** No. Every test that the thesis set refutes it: the net Sharpe ratio is below VNQ's, the mean excess is negative, and the after-the-source span is worse than the span before it. The drawdown is smaller, but only because the book held VNQ about half of the time. The exposure null says that a fixed half share does as well or better. The edge's negative sign did not pick worse hours for REITs in the span that the build did not see.

## What it had to do without

- **^IRX on daily bars.** The unit reads `DGS3MO` from FRED, not the edge's own ^IRX. The two are nearly the same yield.
- **A prompt signal.** FRED's archive (ALFRED) stamps each `DGS3MO` value with the day that it became public. The median delay is 3 days from 2005 to 2019, and 2 days from 2020. So the four-day change that the rule reads ends 2 or 3 days before the hour it trades. The edge regresses VNQ on lags 1 to 4 of the yield's changes, so the rule sees only part of the edge's lags. A prompt daily yield could change the result. Before 2005-06-29 the archive holds no vintage that was public then, so the rule held bills until it had four values.
- **VNQ's quoted spread.** `registry/tickers/VNQ.yaml` has no `spread`, so the harness estimates it from the hourly bars' ranges, which likely overstates the cost of a liquid ETF. Lower costs would raise the net result. But the exposure null does not depend on the spread estimate alone, and it finds no skill in the timing.

## Literature issues opened

None. The thesis cites only the dependency graph's build and this repo's own `vnq-real-yield`. The run was unattended, so no new source was read.

## Rerun with a registered spread (2026-12-30, #4951)

This strategy holds `VNQ`, which had no registered spread. Each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2004-09-23, its inception, `VNQ` now pays Vanguard's quoted 1 bp spread. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | -1.54% | +2.86% |
| Sharpe ratio, net | -0.081 | +0.144 |
| Maximum drawdown | -63.4% | -59.0% |
| Costs, of capital | 132.2% | 73.4% |
| Deflated Sharpe ratio | 0.043 | 0.201 |

The verdict does not change.
