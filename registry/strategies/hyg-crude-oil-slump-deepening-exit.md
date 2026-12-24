# High-yield bonds, except while a crude oil slump deepens

Draw `draw-1224151200`: a revise draw for a daily strategy in the bonds market. It revises `hyg-crude-oil-slump-exit`. This thesis was written before any test.

## The claim

HYG (the iShares high-yield corporate bond ETF) loses money while crude oil is far below its recent level and still falling. A rule that holds bills only then, and HYG at all other times, has a higher Sharpe ratio and a smaller largest loss than HYG bought and held, after costs.

## What failed before, and what changes

`hyg-crude-oil-slump-exit` left HYG on each day that oil was below 80% of its 200-day mean. It was rejected, with a Sharpe ratio of +0.19 against HYG's +0.28. HYG made a gain in each of the four long spells when the gate was closed. The rule missed the recoveries of 2009, 2016 and 2020.

A 200-day mean falls slowly. So the old gate stayed closed for weeks after oil had stopped falling. It measured how far oil had fallen, and not whether bad news still came.

This revision makes one change. In a slump, the rule leaves HYG only when oil also fell over the last 21 trading days. The window of 200 days and the floor of 0.8 stay as they were.

The change does not make the first exit earlier. The old rule also took losses before its gate closed, and this one takes the same losses.

## The mechanism

A high-yield bond is a safe bond less a put on the issuer's assets (Merton 1974). Oil and gas companies are a large group of high-yield issuers, and the oil price sets the value of their assets. Far below its recent level, oil brings many of them near default, so each further fall costs their bonds more than the same fall in normal times.

Cohen and Frazzini (2008) report that last month's news about a firm's customers predicts the firm's own share return in the next month. If bonds are slow in the same way, the loss that is still to come follows a month in which oil fell. After a month in which oil rose, the late news is good, and there is no reason to be out. The step from linked shares to oil and bonds is this thesis's own claim, not theirs.

The side that loses is the holder of high-yield credit that reacts late to a fall in oil.

## The sources

- Cohen, L. and Frazzini, A. (2008). Economic Links and Predictable Returns. *Journal of Finance* 63(4), August 2008. `docs/literature/economic-links-predictable-returns.md` reviews its abstract and public summaries. The review could not check the end of the sample, so this thesis gives none.
- Merton (1974), for the bond as a safe bond less a put. Issue #3898 covers it.
- Driesprong, Jacobsen and Maat (2008) point the other way for shares: a fall in oil comes before higher stock returns. `docs/literature/striking-oil-equity-predictability.md` reviews them. Their result is about all months, and this rule acts only in a slump. But high-yield bonds move with shares, so this is a reason to doubt the claim.

This run is unattended, so no new source was read.

**Hindsight.** The change was chosen after reading the old unit's results to 22 December 2026, which show that its closed gate missed recoveries. A rule that is out for fewer of those days is likely to look better than the old one on the same history. So a gain over the old rule is weak evidence. The test that counts is against HYG. HYG's return on the days when this new gate is closed was not computed before the test.

## What the dependency graph says

`docs/tickers/` has no report on HYG. This thesis uses no edge from the graph, and the spec names none.

## The exact rule

- **Universe:** `HYG`. The rule reads `CL` (the front WTI crude oil future, Yahoo's `CL=F`) and never holds it.
- **Gate:** hold `HYG` when `CL` is at or above 0.8 times the mean of its last 200 daily closes, or when `CL`'s return over the last 21 daily bars is above 0. Else hold three-month Treasury bills.
- **Horizon:** daily.
- **Parameters:** `window: 200` and `floor: 0.8` come from the old unit. `recent: 21` is one month of trading days, the lag in Cohen and Frazzini. No other value was tried.
- **Sizing:** the whole book in `HYG` while the gate is open.
- **Benchmark:** `HYG` bought and held.
- **Family:** `hyg-crude-oil-slump-exit`. This is the family's second trial.

## The result expected, and what refutes it

Expected: the rule is out of HYG for 5% to 8% of the days, against 11% for the old rule. It does better than the old rule. Its largest loss is a little below HYG's. A Sharpe ratio much above HYG's is not expected, because the rule acts on few days.

Refuted if any of these is true:

- The net Sharpe ratio is not above HYG's.
- The deflated Sharpe ratio is below the harness's level.
- HYG earns more than bills, on average, on the days when the gate is closed. That would refute the mechanism, whatever the verdict.
