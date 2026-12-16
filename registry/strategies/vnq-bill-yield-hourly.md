# REITs out of the market after the bill yield rises, traded hourly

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
- Signal: Yahoo Finance's daily close of ^IRX (the 13-week bill yield), as known at each hour.
- At each hourly bar, hold VNQ for the next bar unless ^IRX's last close is higher than its close four daily values before. Hold three-month Treasury bills otherwise.
- The signal changes at most once a day. The hourly bars let the book move at the first hour after a new ^IRX close is known, and not at the next daily close.
- Parameters: `days: 4`, from the edge's lag. None fitted here.
- Benchmark: VNQ bought and held.
- Costs: the harness's model, with UK tax. VNQ has no quoted spread in `registry/tickers/VNQ.yaml`, so the harness estimates it from the bars' ranges.

## The result expected, and what refutes it

Expected: VNQ held on about half of the hours. A Sharpe ratio above VNQ's, with a smaller drawdown, mostly from being out of REITs in the tightening of 2022. The span from 2020 is the test that counts.

Refuted if the net Sharpe ratio is at or below VNQ's, or if the mean excess over VNQ after costs and tax is at or below zero. Also refuted if the gain is gone in the span after 2020-01-01 (the after-the-source check). A gain before costs that costs remove is a refutation of the rule as a trade, but it still says whether the edge held.
