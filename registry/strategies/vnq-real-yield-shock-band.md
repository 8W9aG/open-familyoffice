# REITs out only after a real-yield shock, until it has passed

Draw `draw-1227223924`: a revise draw for a daily strategy in the real estate market. It revises `vnq-real-yield`, and it is trial 2 in that family. This thesis was written before any test.

## In brief

- **Claim:** Only a large rise in the real yield hurts REITs, so leave them only then.
- **Rule:** Each day, hold VNQ, but hold bills from a rise of over 0.5 points in the 10-year TIPS yield over 126 days until it has passed.
- **Result:** Sharpe +0.60 against VNQ's +0.37 from 2004 to 2026, with a drawdown of 42% against 73%; candidate.

## What failed in `vnq-real-yield`

`vnq-real-yield` held `VNQ` each day when the 10-year TIPS yield (`DFII10`) was below its level 20 daily bars before, and bills otherwise. Its verdict is `rejected`. Two things failed:

- **It left REITs after any rise, however small.** It held `VNQ` on about half of the days, so it gave up about half of the premium of REITs. The days that it chose were not better than the others.
- **It switched too often.** The 20-bar change is often near zero, and each change of sign pays the spread on `VNQ`. In its first record, costs took 126% of its Sharpe ratio before costs.

## The claim

Hold `VNQ` by default. Move to bills when the 10-year TIPS yield is more than 0.5 percentage points above its level 126 daily bars before (about six months). Stay in bills until the yield is no longer above its level 126 bars before. This rule keeps most of the premium of REITs, trades a few times in a year at most, and is out of REITs in the large rises of the real yield. So its Sharpe ratio after costs and tax is above that of `VNQ`, and its drawdown is smaller.

## The mechanism

A property is valued at its rent divided by a capitalisation rate. A small rise in the real yield often comes with a stronger economy, which also raises rents, so the two effects offset each other. That fits Nareit's count, which `vnq-real-yield` cites: REITs gained about as often while yields rose as while they fell. A rise of more than half a point in six months is different. It is too large and too fast for rents under lease to follow.

The effect can also be slow. Appraisers and lenders set values from past sales, and a REIT refinances its debt over years. So the higher yield reaches earnings, dividends and property values some quarters after it reaches the bond market. If holders of REITs price that late, `VNQ` earns less than usual until the rise is over. The ones who lose are the holders who keep REITs for their dividend while the cost of debt goes up.

The two lines have one reason each. The open line at 0.5 points separates a shock from noise. The close line at 0 says that the shock has passed. The gap between them stops the daily rule from trading each time that the yield crosses one line.

## The sources

- **Main source:** the report on `DFII10` in this repository (`docs/tickers/DFII10.md`, `data_through: 2026-12-22`), section 8. It proposes a monthly rule on `VNQ` with the same 126 values and 0.5 points, for this family. It took both numbers from `crypto-real-yield-shock`, a unit on crypto. The report read the whole history of the yield and of `VNQ`, so this idea carries hindsight. The spec sets `sample_end: 2026-12-22`, so almost no period is out of sample.
- **The gold result:** `gold-real-yield-shock-exit` holds gold except after a rise of 0.5 points in 20 bars, and it did better than gold held always. So the form of the rule is known to have worked on another asset.
- **Banati, van Hofwegen, Wander and Tremblay (2015),** issue #1635, and **Pierzak (2025),** issue #1636, as `vnq-real-yield` describes them. This run was unattended and read no new source.

**What was known before the test.** The author knew that the real yield rose sharply in 2008, 2013 and 2022, and that REITs fell in 2008 and 2022. The deflated Sharpe ratio counts two trials, and it doesn't count that knowledge.

## What the dependency graph says

`VNQ` has no report in `docs/tickers/`. The report on `DFII10` says that the latest build finds no usable edge into or out of the series, and that the build as of 2020-01-01 suggests none. So the thesis uses no edge, and the graph gives it no support. The same report gives the correlation of the yield's 21-value change with the return of `VNQ` over the same days: 0.11 in 2003 to 2007, and −0.65 in 2022 to 2026. That is a link in the same period, not a forecast.

## The exact rule

- **Ticker:** `VNQ`, from Yahoo Finance's daily bars.
- **Series:** FRED's `DFII10`, as known at each time (ALFRED's vintages).
- **Horizon:** daily, from the draw.
- **Signal:** the change is `DFII10 − lag(DFII10, lookback)`, with `lookback: 126`.
- **Out:** hold bills from the day that the change is above `shock: 0.5`, until it is at or below `passed: 0`. The rule also goes back to `VNQ` when the last day above 0.5 is `memory: 126` bars ago.
- **In:** hold `VNQ` with the whole book on every other day.
- **Benchmark:** `VNQ` bought and held.
- The report's rule is monthly and has one line. The daily horizon is the draw's, and the second line is this thesis's own. No other value was tried.

## The result expected, and what refutes it

Expected: `VNQ` is held on 70% to 85% of the days, with fewer than 40 switches in the whole test. The Sharpe ratio after costs is a little above that of `VNQ`. The drawdown is smaller, if the rule leaves before the worst of 2008.

Refuted if the Sharpe ratio after costs and tax is at or below that of `VNQ`. Also refuted if the gain disappears without 2022, which is the test that the report on `DFII10` set. A gain that comes from one episode only is weak evidence, so the write-up reports each spell in bills.

## The result

The test: `scripts/backtest.py vnq-real-yield --family`, on Yahoo Finance's daily bars of `VNQ` from 2004-10-01 to 2026-12-24 (5,594 periods). It read `DFII10` as known at each time. Idle cash earned FRED's three-month bill rate.

**Verdict label: rejected.** Two checks failed:

- The deflated Sharpe ratio is 0.918 against the level 0.95, over 2 trials.
- After costs and UK tax, the monthly Sharpe ratio over the bills beats that of `VNQ` by 0.040. Its one-sided p-value is 0.21, and the harness needs 0.10 or less.

The other checks that decide the verdict passed. StepM rejects a zero alpha at a family-wise error of 10%.

The returns, Sharpe ratios and drawdowns in this table are net of costs and before UK tax. Dividends are net of the tax withheld at source.

| Metric | Strategy | VNQ bought and held |
| --- | ---: | ---: |
| Total | +936.9% | +339.1% |
| A year | +11.1% | +6.9% |
| Volatility | 22.3% | 28.1% |
| Sharpe ratio | +0.58 | +0.37 |
| Max drawdown | −42.5% | −73.5% |

- **Time in REITs:** 76.7% of the days, inside the 70% to 85% expected.
- **Switches:** 14 spells in bills in 22 years. The first rule held `VNQ` on 50.5% of the days.
- **Costs:** they take 3% of the Sharpe ratio before costs, against 125% for `vnq-real-yield` on the same run. So the revision fixed the cost of the first rule.
- **Chance:** the exposure null holds `VNQ` at random for the same share of time. The rule is at its 99.9th percentile (p = 0.002). That test doesn't know that the rule's idea came after a look at the history.
- **Factors:** the alpha against the five factors and momentum is 4.1% a year, with a standard error of 3.4%.

## The spells in bills

| Spell | Days | VNQ | Bills |
| --- | ---: | ---: | ---: |
| 2005-08-15 to 2005-09-02 | 15 | +2.3% | +0.2% |
| 2005-12-08 to 2006-01-25 | 32 | +5.7% | +0.5% |
| 2006-03-13 to 2006-09-29 | 141 | +9.8% | +2.7% |
| 2007-06-13 to 2007-07-31 | 34 | −10.6% | +0.6% |
| 2008-09-04 to 2009-02-04 | 106 | −51.2% | +0.2% |
| 2013-05-28 to 2014-01-14 | 161 | −8.7% | +0.0% |
| 2015-09-21 to 2016-02-04 | 95 | +2.9% | +0.1% |
| 2016-12-20 to 2017-05-31 | 111 | +0.8% | +0.3% |
| 2018-03-15 to 2018-08-14 | 106 | +9.5% | +0.8% |
| 2022-01-25 to 2022-03-10 | 32 | −0.9% | +0.0% |
| 2022-04-08 to 2023-03-28 | 243 | −25.8% | +3.1% |
| 2023-08-07 to 2024-01-10 | 109 | +7.2% | +2.4% |
| 2025-04-16 to 2025-05-02 | 12 | +4.8% | +0.2% |
| 2026-07-29 to 2026-12-24 | 105 | −1.5% | +1.7% |

The last spell is still open. `VNQ` beat bills in 8 of the 14 spells, so the exit was wrong more often than it was right. The gain comes from the size of two falls, 2008 and 2022.

The next table leaves out whole calendar years. Its Sharpe ratios are over the bills, so they are lower than the record's. They were computed from the record's series after the test.

| Years | Strategy | VNQ |
| --- | ---: | ---: |
| All | 0.50 | 0.31 |
| Without 2022 | 0.53 | 0.38 |
| Without 2008 and 2009 | 0.49 | 0.42 |
| Without 2008, 2009 and 2022 | 0.52 | 0.53 |
| To 2014 | 0.67 | 0.38 |
| From 2015 | 0.31 | 0.24 |

## Did the thesis hold?

**In its direction, but not well enough to trust.** The Sharpe ratio after costs and tax is above that of `VNQ`, and the gain stays without 2022. So neither refutation that the thesis stated came true. But the gap could be chance, and it is gone without both 2008 to 2009 and 2022. Those are the two episodes that the author knew of before the test.

The 2008 spell is also weak evidence for the mechanism. The report on `DFII10` says that much of the rise in the TIPS yield in that autumn came from poor trading in TIPS, not from a higher real rate. So the rule left REITs because of a rush for cash, and not because the cost of property debt rose. The slow repricing in the thesis fits 2022 better, and that is one episode.

**After the source.** Only 2 periods follow the report's `data_through`, 2026-12-22, too few to judge. A real test of this rule has to wait for new shocks.

## What it did without

- **Earlier shocks.** `DFII10` starts in 2003 and `VNQ` in 2004, so the test has 14 spells and two that matter.
- **The spread of VNQ.** The harness estimates it from daily ranges. The rule trades so little that this matters less here than in `vnq-real-yield`. The `wanted` entry asks for quoted spreads.
- **The cause of a shock.** The rule can't tell a higher real rate from a rush for cash.

## Literature issues

None opened. The two studies on REITs have open issues, #1635 and #1636, and this unit reads no other outside source.

## Rerun with a registered spread (2026-12-30, #4951)

This strategy holds `VNQ`, which had no registered spread. Each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2004-09-23, its inception, `VNQ` now pays Vanguard's quoted 1 bp spread. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | candidate |
| Return a year, net | +11.09% | +11.49% |
| Sharpe ratio, net | +0.578 | +0.596 |
| Maximum drawdown | -42.5% | -42.5% |
| Costs, of capital | 41.6% | 6.1% |
| Deflated Sharpe ratio | 0.827 | 0.967 |

The verdict changes from `rejected` to `candidate`.
